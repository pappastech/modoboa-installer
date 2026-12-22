"""Local caching, validating DNS resolver for the mail services.

DNS blocklists (Spamhaus and others) refuse or throttle queries that come
from big shared resolvers, and a busy mail server sends many lookups. Unbound
answers them itself, from the root servers. It is only used after it has
passed its own tests.
"""

import os
import shutil

from .. import utils

from . import base

MARKER = "# modoboa-installer: use the local Unbound resolver"


def nameservers(text):
    """Return the nameserver addresses of a resolv.conf."""
    result = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] == "nameserver":
            result.append(parts[1])
    return result


def build_resolv_conf(current, fallbacks):
    """Return a resolv.conf that asks Unbound first, then the old resolvers."""
    keep = [line for line in current.splitlines()
            if line.split()[:1] in (["domain"], ["search"], ["options"])]
    servers = ["127.0.0.1"]
    for addr in fallbacks:
        if addr not in servers:
            servers.append(addr)
    return "\n".join(keep + ["nameserver " + a for a in servers]) + "\n"


def dhclient_lines(fallbacks):
    """Lines that keep DHCP from rewriting resolv.conf without Unbound."""
    servers = ", ".join(["127.0.0.1"] + list(fallbacks))
    return "\n{}\nsupersede domain-name-servers {};\n".format(MARKER, servers)


class Unbound(base.Installer):
    """Install Unbound and use it as the system resolver."""

    appname = "unbound"
    packages = ["unbound", "dnsutils"]
    config_files = ["modoboa.conf=/etc/unbound/unbound.conf.d/modoboa.conf"]
    resolv_conf = "/etc/resolv.conf"
    dhclient_conf = "/etc/dhcp/dhclient.conf"
    postfix_resolv_conf = "/var/spool/postfix/etc/resolv.conf"

    def _dig(self, args):
        code, output = utils.exec_cmd("dig +time=5 +tries=2 " + args)
        return code, output.decode(errors="replace")

    def _internet_dns_reachable(self):
        """Unbound needs UDP and TCP 53 to the root servers."""
        for extra in ("", "+tcp "):
            code, output = self._dig(
                "{}+noall +comments @198.41.0.4 . NS".format(extra))
            if "status: NOERROR" not in output:
                return False
        return True

    def _unbound_answers(self):
        """The new resolver must resolve and validate DNSSEC."""
        _code, output = self._dig("@127.0.0.1 gmail.com MX +short")
        if not output.strip():
            return False
        _code, output = self._dig(
            "@127.0.0.1 cloudflare.com A +dnssec +noall +comments")
        return " ad" in output

    def _port_53_taken(self):
        """Something other than Unbound listening on port 53 on loopback."""
        _code, output = utils.exec_cmd("ss -lntup")
        for line in output.decode(errors="replace").splitlines():
            if ("127.0.0.1:53 " in line or "0.0.0.0:53 " in line) and \
                    "unbound" not in line:
                return True
        return False

    def post_run(self):
        """Start Unbound, test it, then make it the system resolver."""
        if self._port_53_taken():
            utils.printcolor(
                "Something other than Unbound listens on port 53; the system "
                "resolver was not changed.", utils.YELLOW)
            return
        utils.exec_cmd("systemctl restart unbound")
        if not self._internet_dns_reachable():
            utils.printcolor(
                "The root DNS servers are not reachable over UDP and TCP "
                "port 53 (firewall?). Unbound is installed but not used.",
                utils.YELLOW)
            return
        if not self._unbound_answers():
            utils.printcolor(
                "Unbound failed its tests. It is installed but not used.",
                utils.YELLOW)
            return
        self.use_as_system_resolver()

    def use_as_system_resolver(self):
        """Point resolv.conf (and DHCP) at Unbound, keeping the old resolvers."""
        if os.path.islink(self.resolv_conf):
            utils.printcolor(
                "{} is managed by another service (systemd-resolved or "
                "NetworkManager); point it at 127.0.0.1 there. Unbound is "
                "installed but not used.".format(self.resolv_conf),
                utils.YELLOW)
            return
        with open(self.resolv_conf) as fp:
            current = fp.read()
        configured = self.config.get(self.appname, "fallback_dns").split()
        old = [a for a in nameservers(current)
               if a not in ("127.0.0.1", "::1")]
        fallbacks = (configured or old)[:2]
        if os.path.exists(self.dhclient_conf):
            with open(self.dhclient_conf) as fp:
                dhclient = fp.read()
            if MARKER in dhclient:
                pass
            elif "domain-name-servers" in dhclient and any(
                    line.split()[:1] in (["supersede"], ["prepend"]) and
                    "domain-name-servers" in line
                    for line in dhclient.splitlines()):
                utils.printcolor(
                    "{} already sets domain-name-servers; edit it by hand to "
                    "put 127.0.0.1 first.".format(self.dhclient_conf),
                    utils.YELLOW)
            else:
                shutil.copy2(self.dhclient_conf, self.dhclient_conf + ".orig")
                with open(self.dhclient_conf, "a") as fp:
                    fp.write(dhclient_lines(fallbacks))
        shutil.copy2(self.resolv_conf, self.resolv_conf + ".orig")
        with open(self.resolv_conf, "w") as fp:
            fp.write(build_resolv_conf(current, fallbacks))
        os.chmod(self.resolv_conf, 0o644)
        # Postfix's chrooted programs read their own copy of resolv.conf. It is
        # refreshed when Postfix starts, which happens later in the install
        # (or never, on a machine where Postfix already runs): do it here.
        if os.path.isdir(os.path.dirname(self.postfix_resolv_conf)):
            shutil.copyfile(self.resolv_conf, self.postfix_resolv_conf)
            os.chmod(self.postfix_resolv_conf, 0o644)
        if _running("postfix"):
            utils.exec_cmd("postfix reload")
        if _running("amavis"):
            # Amavis/SpamAssassin read resolv.conf when they start
            utils.exec_cmd("systemctl restart amavis")
        utils.success("Unbound is the system resolver (original resolv.conf "
                      "kept as {}.orig)".format(self.resolv_conf))


def _running(service):
    code, _output = utils.exec_cmd("systemctl is-active --quiet " + service)
    return code == 0

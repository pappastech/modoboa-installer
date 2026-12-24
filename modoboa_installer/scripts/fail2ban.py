"""fail2ban related functions."""

from . import base


class Fail2ban(base.Installer):
    """Fail2ban installer."""

    appname = "fail2ban"
    packages = ["fail2ban"]
    config_files = [
        "jail.d/modoboa.conf",
        "filter.d/modoboa-auth.conf",
    ]
    mail_config_files = [
        "jail.d/mail-auth.conf",
        "jail.d/mail-auth-slow.conf",
        "jail.d/mail-auth-pop3.conf",
        "filter.d/dovecot-pop3.conf",
        "fail2ban.d/mail-dbpurge.conf",
    ]

    def get_config_files(self):
        """Add the mail login jails unless they are switched off."""
        files = list(self.config_files)
        if self.config.getboolean("fail2ban", "mail_jails", fallback=False):
            files += self.mail_config_files
        return files

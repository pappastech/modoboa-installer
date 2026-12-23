"""Scheduled backups (databases, configuration, mail, calendars) with reports to Modoboa."""

import os
import shutil

from .. import utils

from . import base

CONFIG_DIR_OPTIONS = [
    "postfix", "dovecot", "amavis", "spamassassin", "opendkim", "nginx", "uwsgi",
]
EXTRA_CONFIG_PATHS = [
    "/etc/opendkim.conf", "/etc/opendkim.hosts", "/etc/rspamd", "/etc/radicale",
    "/var/lib/amavis/.razor", "/var/lib/amavis/.pyzor",
    "/etc/letsencrypt", "/etc/supervisor/conf.d", "/etc/cron.d",
    "/etc/postwhite.conf", "/etc/fail2ban", "/etc/fstab", "/etc/hosts",
    "/etc/mailname", "/etc/mail-backup.conf", "/etc/bayes-train.conf",
    "/usr/local/sbin/mail-backup", "/usr/local/sbin/bayes-train",
]


class Mailbackup(base.Installer):
    """Install the mail-backup script, its configuration and its cron job."""

    appname = "mailbackup"
    no_daemon = True
    config_files = [
        "crontab=/etc/cron.d/mail-backup",
        "mail-backup.conf=/etc/mail-backup.conf",
    ]

    def _enabled(self, section):
        return (self.config.has_option(section, "enabled") and
                self.config.getboolean(section, "enabled"))

    def backup_root(self):
        """Where this server's backups go."""
        root = self.config.get(self.appname, "backup_root")
        if root:
            return root
        hostname = self.config.get("general", "hostname").split(".")[0]
        return os.path.join(self.config.get(self.appname, "backup_mount"), hostname)

    def databases(self):
        """Databases to dump."""
        names = ["mysql", self.config.get("modoboa", "dbname")]
        for section in ("amavis", "spamassassin"):
            if self._enabled(section):
                names.append(self.config.get(section, "dbname"))
        return names

    def config_paths(self):
        """Configuration paths that exist on this server."""
        paths = []
        for section in CONFIG_DIR_OPTIONS:
            for option in ("config_dir", "keys_storage_dir"):
                if self.config.has_option(section, option):
                    paths.append(self.config.get(section, option))
        for option in ("tls_cert_file_path", "tls_key_file_path"):
            if self.config.has_option("certificate", option):
                paths.append(self.config.get("certificate", option))
        paths.append(os.path.join(
            self.config.get("modoboa", "instance_path"), "instance", "settings.py"))
        paths += EXTRA_CONFIG_PATHS
        found = []
        for path in paths:
            if path and os.path.exists(path) and path not in found:
                found.append(path)
        return found

    def get_template_context(self):
        """Values for the templates."""
        context = super().get_template_context()
        context.update({
            "cron_error_recipient": self.config.get("modoboa", "cron_error_recipient"),
            "backup_root_dir": self.backup_root(),
            "backup_databases": " ".join(self.databases()),
            "backup_config_paths": " ".join(self.config_paths()),
            "mail_source": self.config.get("dovecot", "home_dir"),
            "radicale_backup_enabled": "yes" if self._enabled("radicale") else "no",
            "radicale_source": os.path.join(
                self.config.get("radicale", "home_dir", fallback="/srv/radicale"),
                "collections"),
            "report_cmd": "runuser -u {} -- {}/bin/python {}/manage.py backup_import".format(
                self.config.get("modoboa", "user"),
                self.config.get("modoboa", "venv_path"),
                self.config.get("modoboa", "instance_path")),
        })
        return context

    def pre_run(self):
        """Backups need MariaDB/MySQL (mariadb-dump over the local socket)."""
        if self.dbengine != "mysql":
            raise utils.FatalError(
                "mailbackup supports the mysql/mariadb database engine only; "
                "disable it ([mailbackup] enabled = false)")

    def post_run(self):
        """Install the script."""
        target = "/usr/local/sbin/mail-backup"
        shutil.copyfile(self.get_file_path("mail-backup"), target)
        shutil.chown(target, "root", "root")
        os.chmod(target, 0o750)
        os.chmod("/etc/mail-backup.conf", 0o600)
        os.makedirs("/var/lib/mail-backup", exist_ok=True)
        mount = self.config.get(self.appname, "backup_mount")
        if not os.path.ismount(mount):
            utils.printcolor(
                "{} is not a mounted filesystem: mail-backup will refuse to run "
                "until the backup storage is mounted there.".format(mount),
                utils.YELLOW)
        if not self.config.get("modoboa", "package_url", fallback=""):
            utils.printcolor(
                "Backup reports can only be shown by the pappastech Modoboa build "
                "([modoboa] package_url); until then they wait in /var/lib/mail-backup/pending.",
                utils.YELLOW)

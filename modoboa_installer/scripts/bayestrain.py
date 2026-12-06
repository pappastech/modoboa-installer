"""Nightly Bayes training from messages users moved or rescued, with reports to Modoboa."""

import os
import shutil

from .. import utils

from . import base


class Bayestrain(base.Installer):
    """Install the bayes-train script, its configuration and its cron job."""

    appname = "bayestrain"
    no_daemon = True
    config_files = [
        "crontab=/etc/cron.d/bayes-train",
        "logrotate=/etc/logrotate.d/bayes-train",
        "bayes-train.conf=/etc/bayes-train.conf",
    ]

    def get_template_context(self):
        """Values for the templates."""
        context = super().get_template_context()
        trusted = self.config.get(self.appname, "trusted_domains") or self.config.get(
            "general", "domain")
        context.update({
            "cron_error_recipient": self.config.get("modoboa", "cron_error_recipient"),
            "trusted_domains": trusted,
            "mail_root": self.config.get("dovecot", "home_dir"),
            "sa_dbname": self.config.get("spamassassin", "dbname"),
            "report_cmd": "runuser -u {} -- {}/bin/python {}/manage.py bayes_import".format(
                self.config.get("modoboa", "user"),
                self.config.get("modoboa", "venv_path"),
                self.config.get("modoboa", "instance_path")),
        })
        return context

    def pre_run(self):
        """Training needs Amavis with SpamAssassin's SQL Bayes database."""
        for section in ("amavis", "spamassassin"):
            if not (self.config.has_option(section, "enabled") and
                    self.config.getboolean(section, "enabled")):
                raise utils.FatalError(
                    "bayestrain needs {} enabled; disable it "
                    "([bayestrain] enabled = false)".format(section))

    def post_run(self):
        """Install the script."""
        target = "/usr/local/sbin/bayes-train"
        shutil.copyfile(self.get_file_path("bayes-train"), target)
        shutil.chown(target, "root", "root")
        os.chmod(target, 0o750)
        os.chmod("/etc/bayes-train.conf", 0o640)
        for path in ("/var/lib/bayes-train", "/var/lib/bayes-train/reports",
                     "/var/lib/bayes-train/pending"):
            os.makedirs(path, mode=0o700, exist_ok=True)
        log = "/var/log/bayes-train.log"
        open(log, "a").close()
        os.chmod(log, 0o640)
        if self.config.get(self.appname, "learn") != "yes":
            utils.printcolor(
                "bayes-train starts in dry-run mode: set LEARN=yes in "
                "/etc/bayes-train.conf once its reports look right.", utils.YELLOW)

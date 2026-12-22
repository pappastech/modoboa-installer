"""Daily check for successful password guessing on the mail services."""

import os
import shutil

from .. import utils

from . import base


class Loginwatch(base.Installer):
    """Install the login-watch script, its configuration and its cron job."""

    appname = "loginwatch"
    no_daemon = True
    config_files = [
        "crontab=/etc/cron.d/login-watch",
        "login-watch.conf=/etc/login-watch.conf",
    ]

    def get_template_context(self):
        """Values for the templates."""
        context = super().get_template_context()
        context["cron_error_recipient"] = self.config.get(
            "modoboa", "cron_error_recipient")
        return context

    def post_run(self):
        """Install the script."""
        target = "/usr/local/sbin/login-watch"
        shutil.copyfile(self.get_file_path("login-watch"), target)
        shutil.chown(target, "root", "root")
        os.chmod(target, 0o750)
        os.chmod("/etc/login-watch.conf", 0o644)
        os.makedirs("/var/lib/login-watch", mode=0o700, exist_ok=True)
        utils.printcolor(
            "login-watch mails {} only when an address that failed password "
            "logins repeatedly then logs in. Run it by hand: "
            "/usr/local/sbin/login-watch --report".format(
                self.config.get("modoboa", "cron_error_recipient")),
            utils.YELLOW)

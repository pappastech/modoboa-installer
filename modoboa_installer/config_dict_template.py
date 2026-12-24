import random
import string
import uuid

from .constants import DEFAULT_BACKUP_DIRECTORY


def make_password(length=16):
    """Create a random password."""
    return "".join(
        random.SystemRandom().choice(
            string.ascii_letters + string.digits) for _ in range(length))


def make_client_secret():
    return str(uuid.uuid4())


# Validators should return a tuple bool, error message
def is_email(user_input):
    """Return True in input is a valid email"""
    return "@" in user_input, "Please enter a valid email"


ConfigDictTemplate = [
    {
        "name": "general",
        "values": [
            {
                "option": "hostname",
                "default": "mail.%(domain)s",
            },
            {
                # Servers with IPv6 turned off: listen on IPv4 only (Postfix,
                # Dovecot, nginx, OpenDKIM) instead of failing on ::1 / [::].
                "option": "ipv4_only",
                "default": "false",
            },
        ]
    },
    {
        "name": "antispam",
        "values": [
            {
                "option": "enabled",
                "default": "true",
                "customizable": True,
                "values": ["true", "false"],
                "question": "Do you want to setup an antispam utility?"
            },
            {
                "option": "type",
                "default": "amavis",
                "customizable": True,
                "question": "Please select your antispam utility",
                "values": ["rspamd", "amavis"],
                "if": ["antispam.enabled=true"]
            }
        ]
    },
    {
        "name": "certificate",
        "values": [
            {
                "option": "type",
                "default": "self-signed",
                "customizable": True,
                "question": "Please choose your certificate type",
                "values": ["self-signed", "letsencrypt", "manual"],
                "non_interactive_values": ["manual"],
            },
            {
                "option": "tls_cert_file_path",
                "default": ""
            },
            {
                "option": "tls_key_file_path",
                "default": ""
            }
        ],
    },
    {
        "name": "letsencrypt",
        "if": ["certificate.type=letsencrypt"],
        "values": [
            {
                "option": "email",
                "default": "admin@example.com",
                "question": (
                    "Please enter the mail you wish to use for "
                    "letsencrypt"),
                "customizable": True,
                "validators": [is_email]
            }
        ]
    },
    {
        "name": "database",
        "values": [
            {
                "option": "engine",
                "default": "postgres",
                "customizable": True,
                "question": "Please choose your database engine",
                "values": ["postgres", "mysql"],
            },
            {
                "option": "host",
                "default": "127.0.0.1",
            },
            {
                "option": "install",
                "default": "true",
            }
        ]
    },
    {
        "name": "postgres",
        "if": ["database.engine=postgres"],
        "values": [
            {
                "option": "user",
                "default": "postgres",
            },
            {
                "option": "password",
                "default": "",
                "customizable": True,
                "question": "Please enter postgres password",
            },
        ]
    },
    {
        "name": "mysql",
        "if": ["database.engine=mysql"],
        "values": [
            {
                "option": "user",
                "default": "root",
            },
            {
                "option": "password",
                "default": make_password,
                "customizable": True,
                "question": "Please enter mysql root password"
            },
            {
                "option": "charset",
                "default": "utf8",
            },
            {
                "option": "collation",
                "default": "utf8_general_ci",
            }
        ]
    },
    {
        "name": "fail2ban",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "config_dir",
                "default": "/etc/fail2ban"
            },
            {
                "option": "max_retry",
                "default": "5"
            },
            {
                "option": "ban_time",
                "default": "3600"
            },
            {
                "option": "find_time",
                "default": "600"
            },
            {
                # Jails for mail logins (IMAP/POP3/SMTP AUTH): 5 failures in
                # 10 minutes, and a slow one for password guessing spread over
                # days. Existing installations must ask for them: they would
                # replace jail files that were tuned by hand.
                "option": "mail_jails",
                "default": "true",
                "upgrade_default": "false",
            },
            {
                # Never banned by the mail jails: loopback, your own networks
                # and the servers that relay through this one.
                "option": "ignoreip",
                "default": "127.0.0.1/8 ::1",
            },
        ]
    },
    {
        "name": "redis",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "host",
                "default": "127.0.0.1",
            },
            {
                "option": "port",
                "default": "6379",
            },
            {
                "option": "password",
                "default": "",
            },
        ]
    },
    {
        "name": "modoboa",
        "values": [
            {
                "option": "user",
                "default": "modoboa",
            },
            {
                "option": "home_dir",
                "default": "/srv/modoboa",
            },
            {
                "option": "venv_path",
                "default": "%(home_dir)s/env",
            },
            {
                "option": "instance_path",
                "default": "%(home_dir)s/instance",
            },
            {
                "option": "timezone",
                "default": "Europe/Paris",
            },
            {
                "option": "dbname",
                "default": "modoboa",
            },
            {
                "option": "dbuser",
                "default": "modoboa",
            },
            {
                "option": "dbpassword",
                "default": make_password,
                "customizable": True,
                "question": "Please enter Modoboa db password",
            },
            {
                "option": "cron_error_recipient",
                "default": "root",
                "customizable": True,
                "question":
                    "Please enter a mail recipient for cron error reports"
            },
            {
                # Nightly: disable accounts without a login for the inactive
                # account threshold and email the list to the Audit alerts
                # recipients. Existing installations must ask for it.
                "option": "inactive_accounts_job",
                "default": "true",
                "upgrade_default": "false",
            },
            {
                "option": "extensions",
                "default": ""
            },
            {
                "option": "devmode",
                "default": "false",
            },
            {
                # "fork": the latest release of package_repo (this fork's build,
                # with the Backups and Bayes training pages); "pypi": stock
                # Modoboa. An explicit --version always installs from PyPI.
                "option": "package_source",
                "default": "fork",
                "upgrade_default": "pypi",
            },
            {
                "option": "package_repo",
                "default": "pappastech/modoboa",
            },
            {
                # To pin one wheel instead: its URL and checksum (both required).
                "option": "package_url",
                "default": "",
            },
            {
                "option": "package_sha256",
                "default": "",
            },
        ]
    },
    {
        "name": "rspamd",
        "if": ["antispam.enabled=true", "antispam.type=rspamd"],
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true", "antispam.type=rspamd"],
            },
            {
                "option": "user",
                "default": "_rspamd",
            },
            {
                "option": "password",
                "default": make_password,
                "customizable": True,
                "question": "Please enter Rspamd interface password",
            },
            {
                "option": "dnsbl",
                "default": "true",
            },
            {
                "option": "dkim_keys_storage_dir",
                "default": "/var/lib/dkim"
            },
            {
                "option": "key_map_path",
                "default": "/var/lib/dkim/keys.path.map"
            },
            {
                "option": "selector_map_path",
                "default": "/var/lib/dkim/selectors.path.map"
            },
            {
                "option": "greylisting",
                "default": "true"
            },
            {
                "option": "whitelist_auth",
                "default": "true"
            },
            {
                "option": "whitelist_auth_weigth",
                "default": "-5"
            },
            {
                "option": "learn_from_imap",
                "default": "true"
            }
        ],
    },
    {
        "name": "amavis",
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true", "antispam.type=amavis"],
            },
            {
                "option": "user",
                "default": "amavis",
            },
            {
                "option": "max_servers",
                "default": "2",
            },
            {
                "option": "dbname",
                "default": "amavis",
            },
            {
                "option": "dbuser",
                "default": "amavis",
            },
            {
                "option": "dbpassword",
                "default": make_password,
            },
            {
                # Keep a copy of every scanned message in the Amavis SQL store,
                # for the Mail review page. Existing installations must ask
                # for it: it stores the content of all incoming mail.
                "option": "keep_mail_copies",
                "default": "true",
                "upgrade_default": "false",
            },
        ],
    },
    {
        "name": "clamav",
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true"],
            },
            {
                "option": "user",
                "default": "clamav",
            },
        ]
    },
    {
        "name": "dovecot",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "config_dir",
                "default": "/etc/dovecot",
            },
            {
                "option": "user",
                "default": "dovecot",
            },
            {
                "option": "home_dir",
                "default": "/srv/vmail",
            },
            {
                "option": "mailboxes_owner",
                "default": "vmail",
            },
            {
                "option": "extra_protocols",
                "default": "",
            },
            {
                "option": "per_user_pop3",
                "default": "true",
                "upgrade_default": "false",
            },
            {
                "option": "postmaster_address",
                "default": "postmaster@%(domain)s",
            },
            {
                "option": "radicale_auth_socket_path",
                "default": "/var/run/dovecot/auth-radicale",
            },
            {
                "option": "move_spam_to_junk",
                "default": "true",
            },
            {
                "option": "oauth2_client_secret",
                "default": make_client_secret
            },
            {
                # Shared folders (IMAP ACL). It switches the IMAP hierarchy
                # separator to '/', which breaks existing Sieve filters:
                # existing installations must migrate first.
                "option": "enable_sharing",
                "default": "true",
                "upgrade_default": "false",
            },
        ]
    },
    {
        "name": "nginx",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "config_dir",
                "default": "/etc/nginx",
            },
        ],
    },
    {
        "name": "razor",
        "values": [
            {
                "option": "enabled",
                # SpamAssassin's local.cf loads the Razor2 plugin, so Razor has
                # to be installed whenever SpamAssassin is (i.e. with Amavis).
                "default": ["antispam.enabled=true", "antispam.type=amavis"],
            },
            {
                "option": "config_dir",
                "default": "/etc/razor",
            },
        ]
    },
    {
        "name": "postfix",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "config_dir",
                "default": "/etc/postfix",
            },
            {
                "option": "message_size_limit",
                "default": "11534336",
            },
            {
                "option": "dhe_group",
                "default": "4096"
            }
        ]
    },
    {
        "name": "postwhite",
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true", "antispam.type=amavis"],
            },
            {
                "option": "config_dir",
                "default": "/etc",
            },
        ]
    },
    {
        "name": "spamassassin",
        "if": ["antispam.enabled=true", "antispam.type=amavis"],
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true", "antispam.type=amavis"],
            },
            {
                "option": "config_dir",
                "default": "/etc/mail/spamassassin",
            },
            {
                "option": "dbname",
                "default": "spamassassin",
            },
            {
                "option": "dbuser",
                "default": "spamassassin",
            },
            {
                "option": "dbpassword",
                "default": make_password,
                "customizable": True,
                "question": "Please enter spamassassin db password"
            },
        ]
    },
    {
        "name": "uwsgi",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "config_dir",
                "default": "/etc/uwsgi",
            },
            {
                "option": "nb_processes",
                "default": "4",
            },
            {
                "option": "nb_introspection_processes",
                "default": "2",
            },
        ]
    },
    {
        "name": "radicale",
        "values": [
            {
                "option": "enabled",
                "default": "true",
            },
            {
                "option": "user",
                "default": "radicale",
            },
            {
                "option": "config_dir",
                "default": "/etc/radicale",
            },
            {
                "option": "home_dir",
                "default": "/srv/radicale",
            },
            {
                "option": "venv_path",
                "default": "%(home_dir)s/env",
            },
            {
                "option": "oauth2_client_secret",
                "default": make_client_secret
            },
        ]
    },
    {
        "name": "opendkim",
        "if": ["antispam.enabled=true", "antispam.type=amavis"],
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true", "antispam.type=amavis"],
            },
            {
                "option": "user",
                "default": "opendkim",
            },
            {
                "option": "config_dir",
                "default": "/etc",
            },
            {
                "option": "port",
                "default": "12345"
            },
            {
                "option": "keys_storage_dir",
                "default": "/var/lib/dkim"
            },
            {
                "option": "dbuser",
                "default": "opendkim",
            },
            {
                "option": "dbpassword",
                "default": make_password,
                "customizable": True,
                "question": "Please enter OpenDKIM db password"
            },

        ]
    },
    {
        "name": "backup",
        "values": [
            {
                "option": "default_path",
                "default": DEFAULT_BACKUP_DIRECTORY
            }
        ]
    },
    {
        "name": "mailbackup",
        "if": ["database.engine=mysql"],
        "values": [
            {
                # The backup script dumps with mariadb-dump (MySQL/MariaDB only).
                "option": "enabled",
                "default": ["database.engine=mysql"],
                # Existing installations get no new cron job unless they ask for it.
                "upgrade_default": "false",
            },
            {
                # Must be a mounted filesystem when the backup runs.
                "option": "backup_mount",
                "default": "/srv/backup",
            },
            {
                # Empty: <backup_mount>/<short hostname>
                "option": "backup_root",
                "default": "",
            },
            {"option": "keep_days", "default": "60"},
            {"option": "db_every_days", "default": "1"},
            {"option": "config_every_days", "default": "7"},
            {"option": "mail_every_days", "default": "7"},
            # Calendars and contacts are small and change daily
            {"option": "radicale_every_days", "default": "1"},
        ]
    },
    {
        "name": "unbound",
        "values": [
            {
                # Changes the system's DNS settings, so existing installations
                # must ask for it.
                "option": "enabled",
                "default": "true",
                "upgrade_default": "false",
            },
            {
                # Asked when Unbound does not answer. Empty: the resolvers the
                # machine used before.
                "option": "fallback_dns",
                "default": "",
            },
        ]
    },
    {
        "name": "loginwatch",
        "values": [
            {
                # Reads the mail log; silent unless it finds something.
                "option": "enabled",
                "default": "true",
                "upgrade_default": "false",
            },
            {
                # Never reported: your own networks (CIDR, space separated).
                "option": "trusted_networks",
                "default": "127.0.0.0/8 ::1/128 10.0.0.0/8 172.16.0.0/12 192.168.0.0/16",
            },
            {"option": "hour", "default": "6"},
            {"option": "minute", "default": "20"},
        ]
    },
    {
        "name": "bayestrain",
        "if": ["antispam.enabled=true", "antispam.type=amavis"],
        "values": [
            {
                "option": "enabled",
                "default": ["antispam.enabled=true", "antispam.type=amavis"],
                "upgrade_default": "false",
            },
            {
                # "yes" turns learning on; the default only counts and reports.
                "option": "learn",
                "default": "no",
            },
            {"option": "min_age", "default": "1d"},
            {"option": "max_size", "default": "500000"},
            {"option": "max_per_user", "default": "200"},
            {"option": "max_total", "default": "1000"},
        ]
    },
]

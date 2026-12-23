# /etc/mail-backup.conf  (sourced by /usr/local/sbin/mail-backup; root only)

# Storage mount point (the script refuses to run if this is not a mounted filesystem)
BACKUP_MOUNT=%{backup_mount}
# Where this server's backups go
BACKUP_ROOT=%{backup_root_dir}

# Delete copies older than this many days (only after a successful run of that category)
KEEP_DAYS=%{keep_days}

# --- databases (dumped as root over the local socket; no password stored) ---
DB_ENABLED=yes
DB_EVERY_DAYS=%{db_every_days}
DATABASES="%{backup_databases}"

# --- configuration, DKIM keys, TLS keys (the backup copy contains private keys) ---
CONFIG_ENABLED=yes
CONFIG_EVERY_DAYS=%{config_every_days}
CONFIG_PATHS="%{backup_config_paths}"

# --- mail: one tar.gz per domain (each top-level folder of MAIL_SOURCE) ---
MAIL_ENABLED=yes
MAIL_EVERY_DAYS=%{mail_every_days}
MAIL_SOURCE=%{mail_source}

# --- calendars and contacts (Radicale): one tar.gz of its storage folder ---
RADICALE_ENABLED=%{radicale_backup_enabled}
RADICALE_EVERY_DAYS=%{radicale_every_days}
RADICALE_SOURCE=%{radicale_source}

# Reports for Monitoring > Backups in the Modoboa interface
REPORT_ENABLED=yes
REPORT_CMD="%{report_cmd}"

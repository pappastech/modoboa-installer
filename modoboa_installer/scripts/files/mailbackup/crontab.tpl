# Daily run; each category (db/config/mail) decides itself whether it is due (see /etc/mail-backup.conf).
# Failures are printed to stderr and mailed to MAILTO.
MAILTO=%{cron_error_recipient}
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
30 3 * * * root /usr/local/sbin/mail-backup

# Nightly Bayes training batch (the backups run at 03:30). Mode (dry or learning) is LEARN= in /etc/bayes-train.conf.
MAILTO=%{cron_error_recipient}
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
30 4 * * * root /usr/local/sbin/bayes-train >/dev/null || echo "bayes-train failed (exit $?), see /var/log/bayes-train.log" >&2

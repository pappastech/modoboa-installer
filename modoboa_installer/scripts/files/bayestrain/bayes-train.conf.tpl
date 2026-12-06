# /etc/bayes-train.conf  -  settings for /usr/local/sbin/bayes-train (nightly Bayes training batch)
# Learning stays OFF until LEARN=yes. In dry mode the script only counts candidates and writes a report.
LEARN=%{learn}

# The domains and mailboxes used as training sources are set in the Modoboa web interface
# (Monitoring > Bayes training); this command reads them. Nothing is learned until some are added.
SOURCES_CMD="%{sources_cmd}"
MAIL_ROOT=%{mail_root}                 # layout: <MAIL_ROOT>/<domain>/<user>

# A message must have sat in its folder at least this long (doveadm savedbefore syntax) before it is used.
MIN_AGE=%{min_age}
# Largest message used, in bytes.
MAX_SIZE=%{max_size}
# Caps per night: per user per class (spam / ham), and in total per class.
MAX_PER_USER=%{max_per_user}
MAX_TOTAL=%{max_total}

# Spam = in this folder, but NOT flagged by Amavis (X-Spam-Flag: NO).
SPAM_FOLDER=Junk
# Ham = in any other folder than these, but flagged by Amavis (X-Spam-Flag: YES). Comma separated.
HAM_EXCLUDE=Junk,Trash,Drafts,Sent

# SpamAssassin side: the system user that owns the Bayes profile and the database that holds it.
SA_USER=amavis
SA_DB=%{sa_dbname}

STATE=/var/lib/bayes-train
LOG=/var/log/bayes-train.log

# Each run is reported to Modoboa (Monitoring > Bayes training). Reports that cannot be delivered wait in
# $STATE/pending and are retried at the next run. Report files in $STATE/reports are kept this many days.
REPORT_CMD="%{report_cmd}"
KEEP_REPORT_DAYS=90

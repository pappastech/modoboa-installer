# Disable accounts with no web or mail login for the configured threshold
# (Settings > General > Inactive account threshold) and email the list to the
# recipients of Settings > Audit alerts. Accounts are disabled, never deleted;
# incoming mail is still delivered. The command stops before changing anything
# while no Audit alerts recipient is set, and the error is mailed to MAILTO.
MAILTO=%{cron_error_recipient}
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
40 3 * * * %{user} %{venv_path}/bin/python %{instance_path}/manage.py clean_inactive_accounts --silent --notify

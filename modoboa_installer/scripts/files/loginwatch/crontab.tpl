# Daily check for successful password guessing (silent unless it finds something). Output is mailed to MAILTO.
MAILTO=%{cron_error_recipient}
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
%{minute} %{hour} * * * root /usr/local/sbin/login-watch

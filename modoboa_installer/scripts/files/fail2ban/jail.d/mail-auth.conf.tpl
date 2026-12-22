# Mail login protection: IMAP/POP3, SMTP AUTH. 5 failures in 10 minutes = 1 hour ban.
[DEFAULT]
ignoreip = %{ignoreip}
# Repeat offenders are banned for longer each time (bantime x2, up to a week)
bantime.increment = true
bantime.factor = 2
bantime.maxtime = 1w

[dovecot]
enabled = true
filter = dovecot
backend = auto
logpath = /var/log/mail.log
maxretry = 5
findtime = 10m
bantime = 1h

[postfix-sasl]
enabled = true
backend = auto
logpath = /var/log/mail.log
maxretry = 5
findtime = 10m
bantime = 1h

# Mail login protection: IMAP/POP3, SMTP AUTH. 5 failures in 10 minutes = 1 hour ban.
# Bans close the mail ports only, never the web interface: a user who cannot log in with their mail
# program needs the webmail/admin pages to change their password or settings.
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
port = smtp,465,submission,imap,imaps,pop3,pop3s,sieve
logpath = /var/log/mail.log
maxretry = 5
findtime = 10m
bantime = 1h

[postfix-sasl]
enabled = true
backend = auto
port = smtp,465,submission,imap,imaps,pop3,pop3s,sieve
logpath = /var/log/mail.log
maxretry = 5
findtime = 10m
bantime = 1h

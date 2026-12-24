# POP3 gets its own jail so that its bans only close the POP3 ports.
# (IMAP/SMTP bans are in mail-auth.conf; ignoreip and the escalating ban times come from there.)
# The IMAP jail stops counting POP3 lines, otherwise a refused POP3 login could ban an address from IMAP too.
[dovecot]
ignoreregex = pop3-login:

[dovecot-pop3]
enabled = true
filter = dovecot-pop3
port = pop3,pop3s
backend = auto
logpath = /var/log/mail.log
maxretry = 5
findtime = 10m
bantime = 1h

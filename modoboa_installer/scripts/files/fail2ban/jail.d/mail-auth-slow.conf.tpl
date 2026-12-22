# Slow SMTP password guessing: 3 failures in 7 days = 1 day ban, doubling on repeat (up to 1 week).
# Botnets try each address only a few times, so the 10-minute jail never triggers on them.
# ignoreip and the escalating ban times come from mail-auth.conf.
[postfix-sasl-slow]
enabled = true
filter = postfix[mode=auth]
port = smtp,465,submission,imap,imaps,pop3,pop3s
backend = auto
logpath = /var/log/mail.log
maxretry = 3
findtime = 7d
bantime = 1d

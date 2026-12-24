# Failed POP3 logins only (the stock "dovecot" filter counts IMAP and POP3 together).
# Used by the dovecot-pop3 jail, which bans on the POP3 ports only, so a customer whose
# mail program is set to POP3 without it being enabled for them cannot lock themselves
# out of IMAP and SMTP. Everything else is inherited from the stock filter.
[INCLUDES]
before = dovecot.conf

[Definition]
prefregex = ^%%(__prefix_line)spop3-login: (?:Info: )?<F-CONTENT>.+</F-CONTENT>$

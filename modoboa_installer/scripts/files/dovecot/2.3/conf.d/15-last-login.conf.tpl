# Last IMAP/POP3 login of each account, recorded in Modoboa's core_maillogin
# table (Modoboa >= 2.14.1). Must load before 20-imap.conf, which extends
# mail_plugins.
dict {
  last_login = %{db_driver}:/etc/dovecot/dovecot-dict-sql.conf.ext
}

# Not for LMTP or doveadm: deliveries are not logins
protocol imap {
  mail_plugins = $mail_plugins last_login
}
protocol pop3 {
  mail_plugins = $mail_plugins last_login
}

plugin {
  last_login_dict = proxy::last_login
  last_login_key = last-login/%%s/%%r/%%u
}

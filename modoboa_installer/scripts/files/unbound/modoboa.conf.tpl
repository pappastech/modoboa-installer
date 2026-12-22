# Local recursive resolver for the mail services (DNSBL, SPF, DKIM, MX and PTR lookups).
server:
    interface: 127.0.0.1
    access-control: 127.0.0.0/8 allow
    do-ip6: no
    do-udp: yes
    do-tcp: yes
    num-threads: 2
    msg-cache-size: 32m
    rrset-cache-size: 64m
    prefetch: yes
    hide-identity: yes
    hide-version: yes
    qname-minimisation: yes

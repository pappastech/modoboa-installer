use strict;

# Keep a copy of every message Amavis scans (clean, spammy, spam ...) in the SQL store that the
# Modoboa "Mail review" page reads. Retention: Settings > Mail review settings
# ("Maximum age of delivered mail"). The class (C/Y/S...) is recorded by Amavis itself; the
# archive does not depend on it.
$archive_quarantine_method = 'sql:';

# Mail our own users send (submission on 587 is proxied to port 10026 = ORIGINATING): no copies.
$policy_bank{'ORIGINATING'}{archive_quarantine_method} = '';

1;  # ensure a defined return

**modoboa-installer**
=====================

|workflow| |codecov|

An installer which deploys a complete mail server based on Modoboa.

.. warning::

   This tool is still in beta, it has been tested on:

   * Debian 12 and upper
   * Ubuntu Noble Numbat (24.04) and upper

.. warning::

   ``/tmp`` partition must be mounted without the ``noexec`` option.

.. note::

   The server (physical or virtual) running Modoboa needs at least 2GB
   of RAM in order to compile the required dependencies during the
   installation process. Passwords should not contain any special characters
   as they may cause the installation to fail. It's important to set a FQDN
   before, otherwise the installation will break.

Usage::

  $ git clone https://github.com/modoboa/modoboa-installer
  $ cd modoboa-installer
  $ sudo python3 run.py <your domain>


If ``python3`` is not installed on your system, please install it.

A configuration file will be automatically generated the first time
you run the installer, please don't copy the
``installer.cfg.template`` file manually.

The following components are installed by the installer:

* Database server (PostgreSQL or MySQL)
* Nginx and uWSGI
* Postfix
* Dovecot
* Amavis (with SpamAssassin and ClamAV) or Rspamd
* OpenDKIM
* Radicale (CalDAV and CardDAV server)

If you want to customize configuration before running the installer,
run the following command::

  $ ./run.py --stop-after-configfile-check <your domain>

An interactive mode is also available::

  $ ./run.py --interactive <your domain>

Make your modifications and run the installer as usual.

By default, the latest Modoboa version is installed but you can select
a previous one using the ``--version`` option::

  $ sudo ./run.py --version=X.X.X <your domain>

.. note::

   Use an exact version number, ``--version=2.11.0`` for example.

You can also install beta releases using the ``--beta`` flag::

  $ sudo ./run.py --beta <your domain>

If you want more information about the installation process, add the
``--debug`` option to your command line.

Upgrade mode
============

An experimental upgrade mode is available.

.. note::

   You must keep the original configuration file, ie the one used for
   the installation. Otherwise, you won't be able to use this mode.

You can activate it as follows::

  $ sudo ./run.py --upgrade <your domain>

It will automatically install latest versions of modoboa and its plugins.

.. note::

   Folder sharing (``enable_sharing`` option of the ``[dovecot]``
   section, Modoboa >= 2.12) changes the IMAP hierarchy separator
   from ``.`` to ``/``, which breaks existing Sieve filters. It is
   therefore disabled when an existing configuration file is
   updated. Migrate your installation as described in the Modoboa
   upgrade notes before enabling it.

Backup mode
===========

An experimental backup mode is available.

.. warning::

   You must keep the original configuration file, i.e. the one used for
   the installation. Otherwise, you will need to recreate it manually with the right information!

You can start the process as follows::

  $ sudo ./run.py --backup <your domain>

Then follow the step on the console.

There is also a non-interactive mode::

  $ sudo ./run.py --silent-backup <your domain>

You can also add a path, else it will be saved in ./modoboa_backup/Backup_M_Y_d_H_M::

  $ sudo ./run.py --silent-backup --backup-path "/My_Backup_Path" <your domain>

if you want to disable mail backup::

  $ sudo ./run.py --backup --no-mail <your domain>

This can be useful for larger instance

1. Silent mode

Command::

  $ sudo ./run.py --silent-backup <your domain>

This mode will run silently. When executed, it will create
/modoboa_backup/ and each time you execute it, it will create a new
backup directory with current date and time.

You can supply a custom path if needed::

  $ sudo ./run.py --silent-backup --backup-path /path/of/backup/directory <your domain>

If you want to disable emails backup, disable dovecot in the
configuration file (set enabled to False).

This can be useful for larger instance.

Restore mode
============

An experimental restore mode is available.

You can start the process as follows::

  $ sudo ./run.py --restore /path/to/backup/directory/ <your domain>

Then wait for the process to finish.

Change the generated hostname
=============================

By default, the installer will setup your email server using the
following hostname: ``mail.<your domain>``. If you want a different
value, generate the configuration file like this::

  $ ./run.py --stop-after-configfile-check <your domain>

Then edit ``installer.cfg`` and look for the following section::

  [general]
  hostname = mail.%(domain)s

Replace ``mail`` by the value you want to use and save your
modifications.

Finally, run the installer without the
``--stop-after-configfile-check`` option.

Certificate
===========

Self-signed
-----------

It is the default type of certificate the installer will generate, it
is however not recommended for production use.

Letsencrypt
-----------

.. warning::

  Please note that by using this option, you agree to the `ToS
  <https://community.letsencrypt.org/tos>`_ of
  letsencrypt and that your IP will be logged (see ToS).
  Please also note this option requires the hostname you're using to be
  valid (ie. it can be resolved with a DNS query) and to match the
  server you're installing Modoboa on.

If you want to generate a valid certificate using `Let's Encrypt
<https://letsencrypt.org/>`_, edit the ``installer.cfg`` file and
modify the following settings::

  [certificate]
  generate = true
  type = letsencrypt
  tls_cert_file_path =
  tls_key_file_path =

  [letsencrypt]
  email = admin@example.com

Change the ``email`` setting to a valid value since it will be used
for account recovery.

Manual
------

.. warning::

  It is not possible to configure manual certs interactively, so
  you'll have to do it in 2 steps. Please run ``run.py`` with
  `--stop-after-configfile-check` first, configure your file as
  desired and apply the configuration as written bellow. Then run
  ``run.py`` again but without `--stop-after-configfile-check` or
  `--interactive`.

If you want to use already generated certs, simply edit the
``installer.cfg`` file and modify the following settings::

    [certificate]
    generate = true
    type = manual
    tls_cert_file_path = *path to tls fullchain file*
    tls_key_file_path = *path to tls key file*

External Redis server
=====================

By default, the installer installs and starts a local Redis server. If
you already have a Redis server (on another machine for example), edit
the ``installer.cfg`` file before running the installation::

    [redis]
    enabled = false
    host = redis.example.com
    port = 6379
    password = *optional password*

With ``enabled = false``, the installer will not install Redis and will
use this server for Modoboa (including its RQ workers) and Rspamd. If
your password contains a ``%`` character, write it as ``%%`` in the file.

.. note::

   This requires Modoboa 2.11.1 or later. Use the default ``latest``
   version.

Antispam
========

You have 3 options regarding antispam : disabled, Amavis, Rspamd

Amavis
------

Amavis

Rspamd
------

Rspamd


pappastech build: backups and Bayes training
============================================

This fork installs a Modoboa build with two read-only pages for super
administrators, **Monitoring > Backups** and **Monitoring > Bayes training**,
and two scheduled helpers that report to them. Settings below go in
``installer.cfg``, which is generated on the first run.

Modoboa package
---------------

By default (``package_source = fork`` in ``[modoboa]``) a fresh install
downloads the latest release of ``package_repo`` (``pappastech/modoboa``): a
ready-to-install package file (a Python "wheel") built by that repository's
``Release wheel`` workflow whenever a tag ``ptmail-<version>`` is pushed. Its
checksum is read from the release and verified before anything is installed.
The upstream release it is built on (``2.13.1`` for ``2.13.1.post4``) decides
the dependency constraints and the compatible extensions.

* If the repository has no usable release yet, the stock PyPI package is
  installed and a warning says the two pages are missing.
* ``--version X`` installs that PyPI release, and ``package_source = pypi``
  always does. Existing installations that update keep ``pypi`` until you
  change it.
* To pin one wheel, set ``package_url`` and ``package_sha256`` (both required;
  the file name must be ``modoboa-<version>-py3-none-any.whl``).

IPv6
----

Set ``ipv4_only = true`` in ``[general]`` on a server with IPv6 turned off:
Postfix, Dovecot, nginx and OpenDKIM then use IPv4 only. The policy daemon
always listens on ``127.0.0.1``, the address Postfix uses.

Backups (``[mailbackup]``)
--------------------------

Installs ``/usr/local/sbin/mail-backup`` with ``/etc/mail-backup.conf`` and
a daily cron job (03:30): database dumps every day, then configuration and a
mail archive per domain every 7 days, kept 60 days. The backup storage must
be a mounted filesystem (``backup_mount``, ``/srv/backup`` by default); the
script refuses to run otherwise. MySQL/MariaDB only.

Bayes training (``[bayestrain]``)
---------------------------------

Installs ``/usr/local/sbin/bayes-train`` with ``/etc/bayes-train.conf`` and a
nightly cron job (04:30). Spam that Amavis missed and the user moved to
Junk, and mail Amavis flagged that the user rescued, train SpamAssassin's
Bayes database. It starts in dry-run mode (``learn = no``): it only counts
and reports. Set ``LEARN=yes`` in ``/etc/bayes-train.conf`` when the reports
look right. The domains and mailboxes it learns from are chosen in
**Monitoring > Bayes training** (a domain covers all of its mailboxes);
nothing is learned until some are added. Amavis only.

Both components are off when an existing installation is updated, and
can be turned on with ``enabled = true``.

.. |workflow| image:: https://github.com/modoboa/modoboa-installer/workflows/Modoboa%20installer/badge.svg
.. |codecov| image:: https://codecov.io/gh/modoboa/modoboa-installer/graph/badge.svg?token=Fo2o1GdHZq
   :target: https://codecov.io/gh/modoboa/modoboa-installer

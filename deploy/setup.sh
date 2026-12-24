#!/usr/bin/env bash
# deploy/setup.sh: writes .env and odoo.conf for docker-compose.yml with fresh random passwords.
# Run once, from any folder. It never overwrites files that already exist.
set -euo pipefail
cd "$(dirname "$0")"
rand() { head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24; }
if [ -e .env ]; then
  echo "setup: .env already exists, left as it is"
else
  umask 077
  printf 'DB_PASSWORD=%s\nODOO_BIND=127.0.0.1\nODOO_PORT=8069\n' "$(rand)" > .env
  echo "setup: wrote .env (database password)"
fi
if [ -e odoo.conf ]; then
  echo "setup: odoo.conf already exists, left as it is"
else
  MASTER="$(rand)"
  sed "s|^admin_passwd = .*|admin_passwd = $MASTER|" odoo.conf.example > odoo.conf
  chmod 644 odoo.conf   # the container's odoo user must read it
  echo "setup: wrote odoo.conf"
  echo "setup: Odoo master password (database manager): $MASTER"
  echo "setup: keep it somewhere safe; it is also in odoo.conf"
fi

#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"

docker compose run --rm odoo odoo shell \
  -c /etc/odoo/odoo.conf \
  -d "${DB_NAME}"

#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"

echo "Starting database service..."
docker compose up -d db

echo "Initializing Odoo database: ${DB_NAME}"
docker compose run --rm odoo odoo \
  -c /etc/odoo/odoo.conf \
  -d "${DB_NAME}" \
  -i base \
  --without-demo=False \
  --stop-after-init

echo "Database initialization complete: ${DB_NAME}"

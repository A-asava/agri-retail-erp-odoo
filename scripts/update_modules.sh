#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"
MODULES="${1:-agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup}"

echo "Updating modules in database: ${DB_NAME}"
echo "Modules: ${MODULES}"

docker compose run --rm odoo odoo \
  -c /etc/odoo/odoo.conf \
  -d "${DB_NAME}" \
  -u "${MODULES}" \
  --stop-after-init

echo "Module update complete."

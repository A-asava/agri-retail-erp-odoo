#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"

printf '%s\n' "Checking Cybrosys Python dependencies inside the Odoo image..."
docker compose run --rm odoo python3 - <<'PY'
import importlib

modules = ["openpyxl", "ofxparse", "qifparse"]
for module_name in modules:
    module = importlib.import_module(module_name)
    version = getattr(module, "__version__", "version-not-exposed")
    print(f"{module_name}: {version}")
PY

printf '%s\n' "Checking Odoo module registry in database: ${DB_NAME}"
docker compose exec -T db psql -U "${POSTGRES_USER:-odoo}" -d "${DB_NAME}" -c "
select name, state, latest_version
from ir_module_module
where name in (
  'account',
  'account_check_printing',
  'base_account_budget',
  'base_accounting_kit',
  'agri_accounting_engine',
  'agri_accounting_posting',
  'agri_accounting_native_move',
  'agri_accounting_model_setup'
)
order by name;
"

printf '%s\n' "Checking that no first-party agri module depends directly on base_accounting_kit..."
if grep -Rni "base_accounting_kit" addons/agri_*/*manifest*.py; then
  printf '%s\n' "Unexpected first-party dependency on base_accounting_kit found."
  exit 1
fi

printf '%s\n' "Cybrosys runtime boundary check complete."

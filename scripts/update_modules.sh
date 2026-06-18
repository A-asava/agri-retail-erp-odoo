#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"
DEFAULT_CUSTOM_MODULES="agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup"
CYBROSYS_RUNTIME_MODULES="account_check_printing,base_account_budget,base_accounting_kit"
REQUESTED_MODULES="${1:-${DEFAULT_CUSTOM_MODULES}}"

contains_module() {
  local list="$1"
  local needle="$2"
  IFS=',' read -ra items <<< "${list}"
  for item in "${items[@]}"; do
    item="$(echo "${item}" | xargs)"
    if [ "${item}" = "${needle}" ]; then
      return 0
    fi
  done
  return 1
}

append_unique_modules() {
  local base="$1"
  local extra="$2"
  local result="${base}"
  IFS=',' read -ra extras <<< "${extra}"
  for module in "${extras[@]}"; do
    module="$(echo "${module}" | xargs)"
    if [ -z "${module}" ]; then
      continue
    fi
    if ! contains_module "${result}" "${module}"; then
      result="${result},${module}"
    fi
  done
  echo "${result}"
}

MODULES="${REQUESTED_MODULES}"
if contains_module "${REQUESTED_MODULES}" "agri_accounting_engine" \
  || contains_module "${REQUESTED_MODULES}" "agri_accounting_posting" \
  || contains_module "${REQUESTED_MODULES}" "agri_accounting_native_move" \
  || contains_module "${REQUESTED_MODULES}" "agri_accounting_model_setup"; then
  MODULES="$(append_unique_modules "${CYBROSYS_RUNTIME_MODULES}" "${REQUESTED_MODULES}")"
fi

echo "Updating modules in database: ${DB_NAME}"
echo "Requested modules: ${REQUESTED_MODULES}"
echo "Update modules: ${MODULES}"

docker compose run --rm odoo odoo \
  -c /etc/odoo/odoo.conf \
  -d "${DB_NAME}" \
  -u "${MODULES}" \
  --stop-after-init

echo "Module update complete."

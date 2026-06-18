#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"
REQUESTED_MODULES="${1:-agri_core}"
CYBROSYS_RUNTIME_MODULES="account_check_printing,base_account_budget,base_accounting_kit"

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

UPDATE_MODULES="${REQUESTED_MODULES}"
if contains_module "${REQUESTED_MODULES}" "agri_accounting_engine" \
  || contains_module "${REQUESTED_MODULES}" "agri_accounting_posting" \
  || contains_module "${REQUESTED_MODULES}" "agri_accounting_native_move" \
  || contains_module "${REQUESTED_MODULES}" "agri_accounting_model_setup"; then
  UPDATE_MODULES="$(append_unique_modules "${CYBROSYS_RUNTIME_MODULES}" "${REQUESTED_MODULES}")"
fi

SAFE_MODULES="$(echo "${REQUESTED_MODULES}" | tr ',' '_' | tr -cd '[:alnum:]_')"
LOG_DIR="logs"
mkdir -p "${LOG_DIR}"

TEST_TAGS=""
IFS=',' read -ra MODULE_ARRAY <<< "${REQUESTED_MODULES}"
for module in "${MODULE_ARRAY[@]}"; do
  module="$(echo "${module}" | xargs)"
  if [ -z "${module}" ]; then
    continue
  fi

  if [ -z "${TEST_TAGS}" ]; then
    TEST_TAGS="/${module}"
  else
    TEST_TAGS="${TEST_TAGS},/${module}"
  fi
done

LOG_FILE="${LOG_DIR}/test_${SAFE_MODULES}_$(date +%Y%m%d_%H%M%S).log"

echo "Running Odoo tests."
echo "Database: ${DB_NAME}"
echo "Requested test modules: ${REQUESTED_MODULES}"
echo "Update modules: ${UPDATE_MODULES}"
echo "Test tags: ${TEST_TAGS}"
echo "Log file: ${LOG_FILE}"

docker compose run --rm odoo odoo \
  -c /etc/odoo/odoo.conf \
  -d "${DB_NAME}" \
  -u "${UPDATE_MODULES}" \
  --test-enable \
  --test-tags "${TEST_TAGS}" \
  --stop-after-init \
  --workers=0 \
  --log-level=test 2>&1 | tee "${LOG_FILE}"

echo "Test run complete."

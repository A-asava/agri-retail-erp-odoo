#!/usr/bin/env bash
set -euo pipefail

DB_NAME="${ODOO_DB_NAME:-agri_retail_erp}"
MODULES="${1:-agri_core}"

SAFE_MODULES="$(echo "${MODULES}" | tr ',' '_' | tr -cd '[:alnum:]_')"
LOG_DIR="logs"
mkdir -p "${LOG_DIR}"

TEST_TAGS=""
IFS=',' read -ra MODULE_ARRAY <<< "${MODULES}"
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
echo "Modules: ${MODULES}"
echo "Test tags: ${TEST_TAGS}"
echo "Log file: ${LOG_FILE}"

docker compose run --rm odoo odoo \
  -c /etc/odoo/odoo.conf \
  -d "${DB_NAME}" \
  -u "${MODULES}" \
  --test-enable \
  --test-tags "${TEST_TAGS}" \
  --stop-after-init \
  --workers=0 \
  --log-level=test 2>&1 | tee "${LOG_FILE}"

echo "Test run complete."

#!/usr/bin/env bash
set -euo pipefail

required=(
  "docker-compose.yml"
  "config/odoo.conf"
  "addons/agri_core/__manifest__.py"
  "addons/agri_inventory/__manifest__.py"
  "addons/agri_sales/__manifest__.py"
  "addons/agri_payments/__manifest__.py"
  "addons/agri_pos/__manifest__.py"
  "addons/agri_reports/__manifest__.py"
  "addons/agri_workspaces/__manifest__.py"
  "addons/agri_accounting/__manifest__.py"
  "addons/agri_demo_access/__manifest__.py"
  "addons/agri_accounting_engine/__manifest__.py"
  "addons/agri_accounting_posting/__manifest__.py"
  "addons/agri_accounting_native_move/__manifest__.py"
  "addons/agri_accounting_model_setup/__manifest__.py"
  "docs/01_source_implementation_plan.md"
  "docs/02_testing_strategy.md"
  "docs/24_production_readiness_operating_model.md"
  "scripts/update_modules.sh"
  "scripts/test_modules.sh"
  "scripts/check_cybrosys_runtime.sh"
  "vendor_addons/cybrosys/base_account_budget/__manifest__.py"
  "vendor_addons/cybrosys/base_accounting_kit/__manifest__.py"
)

for item in "${required[@]}"; do
  if [ ! -e "$item" ]; then
    echo "Missing: $item"
    exit 1
  fi
  echo "OK: $item"
done

if [ -d "addons/vendor" ]; then
  echo "Invalid: addons/vendor must not exist. Third-party Cybrosys addons belong under vendor_addons/cybrosys to avoid Odoo Sass vendor/rfs path conflicts."
  exit 1
fi

if grep -R "addons/vendor\|/mnt/extra-addons/vendor" docker-compose.yml config addons >/dev/null 2>&1; then
  echo "Invalid: old active Cybrosys vendor path reference found in runtime config or addons. Use vendor_addons/cybrosys and /mnt/vendor-addons/cybrosys."
  exit 1
fi

if ! grep -q "/mnt/vendor-addons/cybrosys" config/odoo.conf; then
  echo "Missing: /mnt/vendor-addons/cybrosys in config/odoo.conf"
  exit 1
fi

if ! grep -q "./vendor_addons/cybrosys:/mnt/vendor-addons/cybrosys" docker-compose.yml; then
  echo "Missing: vendor_addons Cybrosys mount in docker-compose.yml"
  exit 1
fi

echo "Scaffold check passed."

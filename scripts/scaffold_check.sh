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
)

for item in "${required[@]}"; do
  if [ ! -e "$item" ]; then
    echo "Missing: $item"
    exit 1
  fi
  echo "OK: $item"
done

echo "Scaffold check passed."

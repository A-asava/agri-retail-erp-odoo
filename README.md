# Agri Retail ERP for Odoo

A production-grade Odoo 18 custom addon suite for rural agricultural retail operations.

The project is designed around field realities common in smallholder farmer service models: farmer registration, rural shop/duka operations, field-agent assisted sales, product and input catalogues, stock movement, purchase requests, POS sales, mobile money references, cash/credit order handling, payment reconciliation, pickup/delivery tracking, and management reporting.

This repository intentionally contains **custom modules and implementation documentation only**. It does not vendor the full Odoo Community source tree. Development runs against the official `odoo:18.0` Docker image and mounts the custom addon suite into `/mnt/extra-addons`.

## Why this project exists

This project is a serious portfolio and implementation artifact. It is not a toy mini-project. The code is structured to show the ability to work inside Odoo's module architecture while designing an adaptable ERP layer for real operations.

## Architecture at a glance

```text
agri-retail-erp-odoo/
  addons/
    agri_core/        # Farmer, duka, field-agent, region, farmer-group foundation
    agri_inventory/   # Duka stock policy, inventory control, stock observation models
    agri_sales/       # Sale order extensions for farmer orders and rural retail channels
    agri_payments/    # Mobile money references, credit ledger, repayment tracking
    agri_pos/         # POS configuration extensions and farmer-linked POS sales
    agri_reports/     # Operational reports, menu consolidation, dashboard actions
  config/
    odoo.conf
  docs/
    00_project_charter.md
    01_source_implementation_plan.md
    02_testing_strategy.md
    03_domain_model.md
    04_debugging_runbook.md
    05_one_acre_alignment.md
    06_security_and_access_control.md
    07_demo_script.md
    08_definition_of_done.md
  scripts/
    init_db.sh
    update_modules.sh
    test_modules.sh
    shell.sh
    scaffold_check.sh
```

## Local setup

From your normal projects directory:

```bash
cd /Users/macbookpro2019/projects
unzip ~/Downloads/agri_retail_erp_odoo_scaffold.zip
cd agri-retail-erp-odoo
cp .env.example .env
docker compose pull
docker compose up -d db
./scripts/init_db.sh
docker compose up -d odoo
```

Open Odoo at:

```text
http://localhost:8069
```

Default development database name:

```text
agri_retail_erp
```

## Install or update custom modules

```bash
./scripts/update_modules.sh
```

## Run module tests

```bash
./scripts/test_modules.sh
```

## Source policy

Do not copy Odoo Community core into this repository. Use the Docker image for the runtime and keep this repository focused on custom code, tests, documentation, and deployment decisions. If source diving is needed, clone Odoo separately outside this repo, for example:

```bash
cd /Users/macbookpro2019/projects
mkdir -p external-src
cd external-src
git clone --depth 1 --branch 18.0 https://github.com/odoo/odoo.git odoo-18-source
```

Keep `external-src/` out of Git for this project.

## Current milestone

Milestone 0 creates the repository skeleton, documentation, Docker runtime, module boundaries, initial manifests, security files, model shells, and test strategy. The next milestone is implementation of `agri_core` with real installable models and transaction tests.

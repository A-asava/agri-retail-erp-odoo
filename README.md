# Agri Retail ERP for Odoo

A production-style Odoo 18 ERP extension for rural agricultural retail operations.

This project demonstrates how Odoo can be extended into a domain-specific platform for farmer registration, duka operations, farm input catalog management, stock monitoring, credit sales, mobile money reconciliation, POS readiness, and operational reporting.

## Project purpose

The goal is to model a realistic rural retail workflow where farmers buy agricultural inputs through local dukas and field teams. The system connects operational records across the full chain:

Core -> Inventory -> Product Catalog -> Sales -> Payments and Credit -> Payment Gateway Foundation -> POS -> Reports -> Workspaces -> Accounting Engine Evaluation -> Posting Readiness -> Native account.move Posting

The implementation is designed as a portfolio-grade engineering project, with modular Odoo addons, business constraints, demo data, automated tests, end-to-end acceptance coverage, CI validation, and persona-specific workspace navigation.

## Technology stack

* Odoo 18.0
* Python
* PostgreSQL 15
* Docker Compose
* XML views and actions
* QWeb / OWL-ready frontend assets
* Odoo ORM
* Odoo test framework
* Modular addon architecture
* GitHub Actions CI

## Custom addons

### agri_core

Foundation module for rural operations.

Covers:

* regions
* dukas
* field agents
* farmer groups
* farmers
* farmer status and credit status
* region and duka alignment rules

### agri_inventory

Inventory and farm input module.

Covers:

* input categories
* input products
* duka stock policies
* stock observations
* low-stock, stockout, normal, and excess stock states
* reorder suggestions
* safe agri input product linkage strategy
* visible Odoo product sync status and sync guidance

### agri_sales

Sales workflow extension.

Covers:

* farmer-linked sales orders
* duka-linked sales orders
* cash, mobile money, credit, and mixed modes
* agri input sales lines
* inventory-aware confirmation checks
* fulfillment state tracking

### agri_payments

Mobile money and credit ledger module.

Covers:

* mobile payment references
* payment provider configuration
* gateway callback/event staging
* idempotency keys for provider events
* payment confirmation
* payment reconciliation
* credit ledger entries
* repayment tracking
* sale order payment status


### agri_accounting

Accounting foundation module.

Covers:

* accounting readiness configuration
* credit receivable and revenue account mapping placeholders
* cash, M-Pesa, Airtel Money, and credit journal mapping placeholders
* accounting bridge events for sale orders
* accounting bridge events for reconciled mobile payments
* idempotency protection for repeated bridge-event creation
* finance review queues before formal posting

### agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup

Accounting engine evaluation and adapter-readiness module.

Covers:

* accounting engine candidate registry
* Odoo Enterprise, OCA, Cybrosys, and native account.move evaluation paths
* licensing, security, install, reporting, upgrade, and posting-workflow checks
* adapter profiles that keep formal posting disabled until adoption criteria pass
* safe bridge-only default profile
* finance review workflow before selecting an accounting engine
* posting-rule and posting-plan readiness before formal account.move creation


### agri_accounting_posting

Native accounting posting-readiness module.

Covers:

* posting-rule registry for sale, mobile-payment, and credit accounting events
* debit account, credit account, and journal mapping readiness
* provider-aware posting rules for M-Pesa, Airtel Money, bank, and other payments
* idempotent posting-plan generation from accounting bridge events
* dry-run account.move value generation without creating statutory entries yet
* finance review queues for blocked and ready posting plans
* formal posting guardrails before future account.move creation


### agri_accounting_native_move

Selected native accounting-engine posting module.

Covers:

* Native account.move Bridge selected as the controlled accounting engine for the main baseline
* Cybrosys installed in the local validation runtime as the Community accounting UI/reporting layer; native account.move remains the agri posting engine; OCA retained as a future evaluation candidate
* guarded account.move creation from approved posting plans
* partner-aware debit and credit line preparation
* idempotent posting behavior once a move exists
* links from posting plan and accounting bridge event to the created account move
* finance review menus for ready and posted native plans

### agri_pos

POS readiness and frontend-context module.

Covers:

* duka-aware POS configuration
* farmer-aware POS orders
* POS input product mapping
* inventory availability checks for POS input lines
* credit and mobile-money validation rules
* frontend contract helpers for agri POS order context
* structured cash, mobile money, credit, and mixed payment mode metadata
* order-context summary and readiness-warning helpers
* backend serialization helpers aligned with POS order ingestion
* QWeb / OWL-ready agri POS context badge, order panel, warning, and payment hint templates
* responsive SCSS styling for the agri POS operator experience


### agri_workspaces

Persona workspace module for role-specific navigation.

Covers:

* workspace persona registry
* Field Agent Workspace
* Duka Manager Workspace
* Inventory Officer Workspace
* Finance Workspace
* Reporting Workspace
* Workspace Administration
* scoped actions based on the logged-in user where applicable
* focused exception queues such as stockouts, reorder signals, payments to reconcile, and open credit balances

### agri_reports

Operational reporting module.

Covers:

* operational snapshots
* workspace personas
* farmer, duka, stock, sales, POS, payment, and credit metrics
* stock health and credit health summaries
* attention-required indicators
* drill-down actions to source records
* demo operational snapshots
* end-to-end acceptance test

## Business workflow

A typical flow is:

1. Configure operating region and duka.
2. Register field agent and farmer.
3. Maintain farm input catalog.
4. Configure duka stock policy.
5. Record stock observation.
6. Create farmer sale order.
7. Confirm sale only when stock and farmer rules pass.
8. Create credit ledger if the sale is on credit.
9. Confirm and reconcile mobile money payment.
10. Review operational snapshot and drill down to source records.

## Demo data

The project includes demo data for:

* Kenya Western Operations
* Kakamega Territory
* Bungoma Territory
* Kakamega Demo Duka
* Bungoma Demo Duka
* field agents
* farmer groups
* demo farmers
* input categories
* input products
* stock policies
* stock observations
* operational snapshots
* workspace personas

See:

```
docs/07_demo_script.md
```

## Validation

Update all custom modules and accounting runtime dependencies:

```
./scripts/update_modules.sh
```

Check the Cybrosys runtime boundary after module update:

```
./scripts/check_cybrosys_runtime.sh
```

Run one module test suite:

```
./scripts/test_modules.sh agri_reports
```

Run the full custom suite:

```
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

Expected result: all validation commands return exit code 0.

## Continuous integration

GitHub Actions validates the project in four layers:

1. Scaffold check.
2. Python syntax compilation.
3. Docker-backed Odoo image build and module update.
4. Cybrosys runtime-boundary check and full custom test suite.

The CI Odoo job starts PostgreSQL, initializes an Odoo database, updates the custom modules, checks the Cybrosys runtime boundary, and runs:

```
./scripts/check_cybrosys_runtime.sh
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

This means CI validates behavior, runtime dependencies, accounting-boundary assumptions, and not only file structure or Python syntax.

CI also uploads Odoo logs as artifacts when the workflow runs, making failed module updates or test failures easier to inspect.

## Current validated baseline

The current validated mainline includes:

* core operations foundation
* inventory hardening
* agri input product catalog
* safe and visible Odoo product synchronization status
* inventory-aware sales workflow
* mobile payments and credit ledger integration
* POS backend/product/inventory/payment awareness
* POS frontend contract assets replacing placeholder static files
* operational reports and drill-downs
* persona-specific workspace navigation
* end-to-end acceptance testing
* demo script and reporting demo data
* portfolio-ready README and case study documentation
* production readiness roadmap documentation

## Engineering highlights

* Domain-driven Odoo model design.
* Cross-module business rule enforcement.
* PostgreSQL-backed Odoo ORM workflows.
* Modular security and menu structure.
* Persona-specific Odoo workspace actions for field, duka, inventory, finance, reporting, and administration users.
* Test-driven hardening by milestone.
* End-to-end acceptance test covering the full business flow.
* Docker-backed GitHub Actions workflow for real Odoo module tests.
* Mobile-money gateway-event staging with provider configuration and idempotency safeguards.
* Accounting readiness profiles and bridge events for invoice/payment posting preparation.
* Accounting engine evaluation layer for Odoo Enterprise, OCA, Cybrosys, and native account.move adoption decisions.
* Controlled product synchronization strategy to avoid unsafe product-template writes.
* Product sync readiness is surfaced directly in the input product model and UI.
* POS placeholder assets replaced with frontend contract helpers and QWeb / OWL-ready template structure.
* Practical demo data and UI walkthrough.

## Portfolio relevance

This project demonstrates skills relevant to production ERP and field operations software:

* Python/Odoo backend engineering
* PostgreSQL data modeling
* business workflow design
* automated testing
* CI-backed module validation
* ERP customization
* debugging and module upgrade discipline
* rural retail and field operations domain modeling
* operational reporting and dashboard design
* QWeb / OWL-ready frontend integration structure

## Repository structure

```
addons/
  agri_core/
  agri_inventory/
  agri_sales/
  agri_payments/
  agri_pos/
  agri_reports/
  agri_workspaces/
  agri_accounting/
  agri_demo_access/
  agri_accounting_engine/
  agri_accounting_posting/
  agri_accounting_native_move/
  agri_accounting_model_setup/

vendor_addons/
  cybrosys/
    base_account_budget/
    base_accounting_kit/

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
  09_portfolio_case_study_template.md
  10_production_readiness_gap_analysis.md
  11_user_roles_and_persona_views.md
  12_mobile_money_integration_plan.md
  13_accounting_integration_plan.md
  14_odoo_frontend_owl_pos_plan.md
  15_milestone_10_implementation_plan.md
  16_demo_access_and_login_matrix.md
  17_accounting_engine_evaluation.md
  18_native_accounting_posting_readiness.md
  19_selected_native_account_move_engine.md
  20_accounting_model_setup.md
  21_pos_frontend_professionalization.md
  22_reviewer_remediation_accounting_truth.md
  23_cybrosys_runtime_evidence_register.md
  24_production_readiness_operating_model.md
  25_cybrosys_vendor_asset_path_fix.md

scripts/
  update_modules.sh
  test_modules.sh
  check_cybrosys_runtime.sh
  init_db.sh
  scaffold_check.sh
```

## Status

The project is in production-readiness hardening. Milestone 10J installs Cybrosys Full Accounting Kit as the Community accounting UI/reporting layer while preserving the native account.move bridge as the controlled posting engine for agri operational events.

Cybrosys third-party modules are isolated under `vendor_addons/cybrosys` and mounted at `/mnt/vendor-addons/cybrosys`. They are intentionally kept outside `/mnt/extra-addons/vendor` so Odoo's backend Sass compiler does not confuse Bootstrap's internal `vendor/rfs` import with a project vendor folder.

The current documentation baseline includes three explicit governance and remediation documents:

* `docs/23_cybrosys_runtime_evidence_register.md` for accounting-tool evidence and forbidden overclaims.
* `docs/24_production_readiness_operating_model.md` for R0-R5 release levels, production gates, and go/no-go criteria.
* `docs/25_cybrosys_vendor_asset_path_fix.md` for the Cybrosys vendor path isolation fix that prevents Odoo/Bootstrap Sass `vendor/rfs` resolution conflicts.



## Demo access and login matrix

Milestone 10E adds `agri_demo_access`, a demo access foundation for local role-based demo readiness.

The module registers demo user profiles for administrator, operations, duka manager, field agent, inventory, finance, POS cashier, and reporting personas. It deliberately avoids automatic XML-created `res.users` records. Instead, an administrator can review the profile matrix and use a controlled Create or Update Demo User action to prepare local demo accounts.

This design keeps the project honest: it proves the role and login plan while avoiding fragile production-style identity assumptions or partner/accounting schema side effects.

Full validation now includes:

    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup


## Accounting engine evaluation

Milestone 10F adds `agri_accounting_engine`, an explicit accounting-engine decision layer. Milestone 10J records the next step in that decision trail: Cybrosys is installed as the Community accounting UI/reporting layer, while native account.move remains the guarded agri posting engine. Finance users can still compare future candidates such as OCA or Enterprise Accounting without changing the core operational posting path.

The safe default remains bridge events only. Formal `account.move` posting is still guarded until chart-of-accounts, journals, taxes, invoice policy, and the selected accounting engine pass tests.

Full validation now includes:

    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup

### Milestone 10I: Accounting Model Setup

The accounting baseline now includes `agri_accounting_model_setup`, a setup layer that binds the selected native `account.move` engine to concrete Odoo accounting records. It maps farmer receivables, agri revenue, M-Pesa clearing, Airtel clearing, cash clearing, credit-control accounts, and the corresponding journals into the bridge configuration and posting rules.

This is the final bridge-hardening step before POS frontend professionalization. Formal posting remains guarded by default.

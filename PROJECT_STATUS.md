# Project Status

## Current phase

Post-v0.19.3 production-readiness documentation alignment after Cybrosys evidence hardening.

## Current decision

The project separates accounting-tool availability from posting authority. Cybrosys Full Accounting Kit is now vendored, attributed, and installed in the local validation runtime as the Community accounting UI/reporting layer. Native account.move remains the selected posting engine for first-party agri accounting events. OCA accounting modules remain future candidates for separate evaluation.

## Reason

The safest professional sequence is to keep agri posting deterministic through native Odoo account moves while allowing vetted accounting tooling to improve the Community Edition accounting UI/reporting experience. Cybrosys is available in the runtime, but agri posting remains controlled by posting rules, posting plans, adapter guardrails, and Odoo's own account.move validation.

## Current coding target

1. Keep Cybrosys documented as locally installed accounting UI/reporting support, not as the agri posting adapter.
2. Keep native `account.move` as the selected controlled posting path for first-party agri accounting events.
3. Keep production-readiness claims tied to evidence in `docs/23_cybrosys_runtime_evidence_register.md` and `docs/24_production_readiness_operating_model.md`.
4. Confirm hosted CI is green for the current main branch.
5. Move next toward R4 pilot-candidate work: record-rule tests, backup/restore drill, deployment runbook, monitoring, and live payment-provider sandbox hardening.

## Milestone 11D - Production Readiness Operating Model

Status: Complete on local main after validation.

Scope:

* Added `docs/24_production_readiness_operating_model.md` as the project-level production-readiness control document.
* Linked the production-readiness model from README documentation listings.
* Kept production-readiness wording explicitly bounded: the system is locally validated and demo/portfolio-ready, not production-deployed.
* Defined R0-R5 readiness levels, evidence requirements, accounting production policy, security and compliance policy, data readiness policy, operational readiness requirements, and go/no-go checklists.
* Added the production-readiness document to scaffold validation.

Validation evidence:

* `bash scripts/scaffold_check.sh` returned `0`.
* `python3 -m compileall addons/agri_accounting_engine addons/agri_pos` returned `0`.
* `./scripts/update_modules.sh` returned `0`.
* `./scripts/check_cybrosys_runtime.sh` returned `0`.
* Focused `agri_accounting_engine,agri_pos` test run returned `0`.
* Wider custom suite returned `0`.

Boundary:

* This milestone improves governance and release-readiness discipline.
* It does not declare the system production-deployed.
* R4/R5 work remains open until security, backup/restore, monitoring, deployment, payment-provider, and accounting-report validation evidence exists.

## Checkpoint 1 - Bootstrap Baseline Complete

Date: 2026-06-16

Status: Complete

Environment:

* Project path: /Users/macbookpro2019/projects/agri-retail-erp-odoo
* Odoo version: 18.0 Docker image
* PostgreSQL version: 15 Docker image
* Database: agri_retail_erp
* Odoo URL: http://localhost:8069
* PostgreSQL host port: 6434
* Odoo host port: 8069

Validation:

* Scaffold check passed.
* Docker images pulled successfully.
* PostgreSQL container is healthy.
* Odoo container is running.
* Database initialization completed.
* Custom module update completed.
* Test harness restricted to custom addon test tags.
* Individual module tests passed:

  * agri_core
  * agri_inventory
  * agri_sales
  * agri_payments
  * agri_pos
  * agri_reports
* Combined custom suite passed:

  * agri_core, agri_inventory, agri_sales, agri_payments, agri_pos, agri_reports

Known non-blocking warning:

* Odoo logs show: "Warn: Can't find .pfb for face 'Courier'".
* This is recorded for later PDF/reporting hardening and is not blocking module installation or test execution.

Git:

* Initial baseline commit created after passing tests.

## Milestone 1C - Agri Core Security and Demo Data

Status: Complete

Scope:

* Added Agri Retail ERP security category and role hierarchy.
* Expanded agri_core access control for regions, dukas, field agents, farmer groups, and farmers.
* Replaced placeholder demo records with Kenya-oriented rural retail demo data:

  * Western operations zone
  * Kakamega and Bungoma territories
  * Dukas
  * Field agents
  * Farmer groups
  * Farmers
* Avoided direct res.partner demo creation because this Odoo database has accounting-related partner constraints that require additional fields during partner creation.
* Partner linkage remains available through application actions and can be hardened later with controlled ORM methods.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_core returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Notes:

* The recurring Courier PFB warning remains non-blocking.

## Milestone 2A - Agri Inventory Domain Logic and Tests

Status: Complete

Scope:

* Hardened duka stock policy domain logic.
* Added validation for negative quantities.
* Added validation for max quantity below min quantity.
* Added validation for reorder quantity above max quantity.
* Added stock observation state computation:

  * stockout
  * low
  * normal
  * excess
* Added reorder suggestion logic for low-stock and stockout observations.
* Added latest observation tracking on stock policy.
* Expanded agri_inventory tests.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 9f85edd Harden agri inventory domain logic and tests

## Milestone 2B - Agri Inventory Views and Filters

Status: Complete

Scope:

* Professionalized stock policy list, form, and search views.
* Professionalized stock observation list, form, and search views.
* Added search filters for active/archived policies.
* Added stock observation filters for:

  * stockout
  * low stock
  * normal
  * excess
* Added grouping by region, duka, product, state, source, and observed user.
* Exposed policy thresholds, latest observation metrics, reorder suggestions, and variance fields.
* Avoided placeholder stat buttons or unimplemented actions.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 882a189 Professionalize agri inventory views and filters

## Milestone 2C - Agri Inventory Security and Demo Data

Status: Complete

Scope:

* Expanded agri_inventory access control for:

  * Agri User
  * Agri Field Agent
  * Agri Duka Manager
  * Agri Operations Manager
  * Agri Administrator
* Added inventory demo records:

  * Stock policies for Kakamega and Bungoma demo dukas
  * Low-stock observation
  * Normal-stock observation
  * Stockout observation
  * Excess-stock observation
* Used an existing consumable product fixture instead of creating product records directly in XML.
* Avoided fragile product creation because this Odoo database has accounting/product schema constraints.
* Prepared inventory for future product catalog hardening.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: a5e15d9 Polish agri inventory security and demo data

## Milestone 3A - Farm Input Product Catalog Foundation

Status: Complete

Scope:

* Added agri input category model.
* Added agri input product model.
* Added catalog views for input categories and input products.
* Added catalog access control.
* Added catalog demo records for seeds, fertilizers, and crop protection.
* Added catalog tests for code normalization, package size validation, price validation, product count, and optional Odoo product linkage.
* Kept Odoo product linkage optional to avoid fragile product/accounting schema constraints during early catalog hardening.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 6daf289 Add agri input product catalog foundation

## Milestone 3B - Connect Agri Input Catalog to Inventory Workflows

Status: Complete

Scope:

* Connected stock policies to agri input products.
* Connected stock observations to agri input products.
* Kept Odoo product linkage optional for compatibility.
* Added business product display fields for inventory screens.
* Updated inventory demo data to use real agri input catalog items instead of the temporary POS Tips product.
* Preserved backward compatibility with existing product.product-based policies and observations.
* Fixed Odoo constraint trigger behavior by including duka_id in product-reference constraints.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: Connect agri input catalog to inventory workflows

## Milestone 3C - Safe Odoo Product Sync for Agri Input Catalog

Status: Complete

Scope:

* Added controlled Odoo product synchronization for agri input products.
* Added logic to link an existing Odoo product by default_code when available.
* Added schema-safety checks before creating new product.product records.
* Prevented PostgreSQL NOT NULL crashes caused by product_template columns that exist in the database but are not loaded as ORM fields.
* Added clean ValidationError handling when Odoo product creation is unsafe.
* Added tests for existing-product linking, guarded product creation, and idempotent sync behavior.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 64aae4e Add safe Odoo product sync for agri input catalog

## Milestone 4A - Agri Sales Order Header Workflow

Status: Complete

Scope:

* Hardened agri sale order header fields.
* Added agri region, farmer status, and farmer credit status visibility.
* Added farmer/duka/field-agent operational alignment validation.
* Added credit-sale validation for farmer credit status.
* Added fulfillment lifecycle transitions:

  * Awaiting Stock
  * Ready for Pickup
  * Collected
  * Delivery Planned
  * Delivered
  * Cancelled
* Added active duka and blocked farmer progression checks.
* Added agri sales search filters and menu action.
* Expanded agri sales tests.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_sales returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 946a20b Harden agri sales order header workflow

## Milestone 4B - Agri Input Catalog to Sales Order Lines

Status: Complete

Scope:

* Connected agri input products to sale order lines.
* Added agri input product, category, input type, and Odoo-product-link visibility on sale order lines.
* Auto-filled sale order line product, name, UoM, and unit price from the agri input catalog.
* Added confirmation checks for unlinked and non-saleable agri input products.
* Fixed sale.order.line creation by applying agri input defaults before Odoo writes required sale-line fields.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_sales returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 057b0f5 Connect agri input catalog to sales order lines

## Milestone 4C - Inventory-Aware Agri Sales Confirmation

Status: Complete

Scope:

* Added stock-policy requirement before confirming agri input sales.
* Added latest stock-observation requirement before confirming agri input sales.
* Blocked confirmation when duka stock is missing, stocked out, or below ordered quantity.
* Allowed confirmation when latest observed stock is sufficient.
* Connected visible sale order workflow to real duka inventory control.
* Added tests for no policy, no observation, stockout, insufficient stock, and enough stock.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_sales returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: a6c67fd Add inventory-aware agri sales confirmation checks

## Milestone 5A - Payments and Credit Ledger Workflow Hardening

Status: Complete

Scope:

* Hardened mobile payment reference tracking.
* Added payment lifecycle states: draft, confirmed, reconciled, rejected.
* Added confirmation, reconciliation, rejection, and reset actions.
* Added farmer and sale-order alignment checks.
* Normalized payment references.
* Hardened credit ledger debit, credit, balance, and state behavior.
* Added mobile-payment linkage to credit ledger.
* Added credit ledger state transitions for open, partially paid, paid, overdue, and written off.
* Professionalized payment and credit ledger views with headers, statusbars, filters, and grouped search.
* Expanded payment and credit tests.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_payments returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: f5d3050 Harden agri payments and credit ledger workflow

## Milestone 5B - Sales, Mobile Payments, and Credit Ledger Integration

Status: Complete

Scope:

* Added agri payment and credit summary fields to sale orders.
* Added sale-order links to mobile payments and credit ledger entries.
* Auto-created credit debit ledger entries for credit and mixed agri sale orders on confirmation.
* Auto-created credit ledger repayment entries from reconciled mobile payments.
* Updated sale-order agri mobile reference when payments are confirmed or reconciled.
* Added sale-order payment status tracking: no amount, unpaid, partially paid, paid, and credit open.
* Added sale-order payment view extension.
* Added tests for credit sale ledger creation, cash-sale exclusion, reconciled-payment ledger credits, and payment-status tracking.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_payments returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: Connect agri sales to payments and credit ledger

## Milestone 6A - POS Backend Context Hardening

Status: Complete

Scope:

* Added duka-aware POS configuration.
* Added region and duka status visibility on POS configuration.
* Added controls for farmer context, mobile reference support, and active-duka requirement.
* Added farmer and duka fields to POS orders.
* Added POS order mode and mobile reference tracking.
* Added POS farmer/duka region alignment validation.
* Added mobile-money reference validation and normalization.
* Added credit-mode validation for farmer linkage and credit-blocked farmers.
* Expanded POS tests for configuration, duka status, farmer alignment, mobile reference, and credit rules.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_pos returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 498a882 Harden agri POS backend context

## Milestone 6B - POS Product Catalog Integration

Status: Complete

Scope:

* Added POS order-line linkage to the agri input product catalog.
* Added automatic mapping from linked Odoo products to agri input products on POS lines.
* Added agri input product defaults for POS lines, including linked Odoo product and recommended retail price.
* Added POS order agri input summary fields: input line count, input item quantity, and input total amount.
* Added backend validation to prevent mismatched POS product and agri input product references.
* Added validation requiring POS orders with agri input lines to be linked to a duka.
* Updated POS order form with agri input summary fields.
* Expanded POS tests for config, order context, order-line catalog mapping, defaults, and mismatch validation.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_pos returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: e7e2167 Connect agri input catalog to POS order lines

## Milestone 6C - POS Inventory and Payment Awareness

Status: Complete

Scope:

* Added POS inventory checks for agri input product lines.
* Required POS agri input lines to have linked dukas.
* Required stock policy and latest stock observation before POS agri input sale.
* Blocked POS sale when observed stock is zero or insufficient.
* Added POS payment-mode awareness for cash, mobile money, credit, and mixed orders.
* Required mobile reference for mobile-money and mixed POS orders.
* Required farmer linkage for credit and mixed POS orders.
* Blocked credit POS purchases for credit-blocked farmers.
* Added POS order payment-mode helper flags.
* Expanded POS tests for stock policy, stock observation, insufficient stock, available stock, mobile-reference rules, and credit rules.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_pos returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 07df8b8 Add POS inventory and payment awareness

## Milestone 7A - Operational Snapshot Reporting

Status: Complete

Scope:

* Added `agri.operational.snapshot` reporting model.
* Added daily operational snapshot filters by report date, region, and duka.
* Added core metrics for farmers and dukas.
* Added inventory metrics for input products, stock policies, stock observations, stockouts, and reorder signals.
* Added sales order and POS sales amount metrics.
* Added POS agri input line, quantity, and amount metrics.
* Added mobile payment metrics, including reconciled payment totals.
* Added credit ledger metrics for debit, paid, and balance totals.
* Added operational snapshot list, form, and search views.
* Added Reports menu entry for Operational Snapshots.
* Added access control for operations managers and agri admins.
* Expanded report tests for model registration, action availability, core counts, and refresh behavior.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_reports returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: e249a9a Add agri operational snapshot reporting

## Milestone 7B - Operational Report Drilldowns

Status: Complete

Scope:

* Added drill-down actions from operational snapshots to underlying records.
* Added farmer and duka drill-downs.
* Added stock policy, stock observation, stockout, and reorder signal drill-downs.
* Added sales order and POS order drill-downs.
* Added POS agri input line drill-downs.
* Added mobile payment and reconciled mobile payment drill-downs.
* Added credit ledger drill-downs.
* Updated operational snapshot form with action buttons.
* Expanded report tests for window action structure and filtered drill-down domains.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_reports returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 2856439 Add agri operational report drilldowns

## Milestone 7C - Operational Reporting UX Polish

Status: Complete

Scope:

* Added report prepared-by tracking.
* Added human-readable snapshot scope summary.
* Added stock health status, credit health status, attention-required flag, and total commercial amount.
* Added duka/region alignment safeguard for scoped snapshots.
* Added onchange behavior to keep report scope consistent.
* Added duplicate-for-today action for recurring daily operational review.
* Improved operational snapshot list with health/status columns and visual decorations.
* Improved snapshot form header and summary fields.
* Added Today, Scoped by Region, Scoped by Duka, and Prepared By search/grouping options.
* Expanded tests for scope validation, scope summary, duplicate action, and scoped health defaults.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_reports returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: f6232d9 Polish agri operational reporting UX

## Milestone 8A - End-to-End Acceptance Test

Status: Complete

Scope:

* Added a cross-module end-to-end acceptance test under `agri_reports`.
* Validated the complete rural retail workflow from region, duka, farmer, input product, stock policy, and stock observation through credit sale confirmation.
* Verified credit ledger creation from confirmed credit sales.
* Verified mobile payment confirmation and reconciliation.
* Verified credit balance clearance after reconciled payment.
* Verified POS agri input inventory availability against duka stock.
* Verified operational snapshot metrics for farmers, dukas, stock, sales, payments, credit balance, and health status.
* Registered the new acceptance test in the reports test suite.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_reports returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: bb48e18 Add agri end-to-end acceptance test

## Milestone 8B - Demo Data and Demo Script Polish

Status: Complete

Scope:

* Added reporting demo data for Kakamega and Bungoma operational snapshots.
* Registered `agri_reports/data/agri_reports_demo.xml` in the reports manifest.
* Added tests confirming the reporting demo snapshot records exist and are linked to the expected demo dukas.
* Replaced the demo script with a stronger live walkthrough covering core, inventory, sales, payments, POS readiness, reporting, and acceptance testing.
* Documented current demo limitation around avoiding risky product-template XML fixtures.

Validation:

* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_reports returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 20b358c Add agri reports demo data and demo script

## Milestone 8C - Portfolio Packaging and README Polish

Status: Complete

Scope:

* Replaced the project README with a portfolio-ready overview.
* Documented project purpose, technology stack, custom addons, business workflow, demo data, validation commands, engineering highlights, and repository structure.
* Replaced the portfolio case-study template with a structured case study covering problem, solution, architecture, milestones, testing strategy, demo narrative, and technical defense notes.
* Preserved the existing validated technical baseline while improving presentation readiness.

Validation:

* Documentation-only change. No business logic changed.
* ./scripts/update_modules.sh returned 0.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.

Git:

* Commit: 72f4037 Polish agri ERP portfolio packaging

## Milestone 9A - External Review Remediation

Status: Complete

Scope:

* Strengthened GitHub Actions CI to run a real Docker-backed Odoo module update and full custom test suite.
* Replaced POS placeholder static assets with frontend contract helpers and a QWeb/OWL-ready context badge template.
* Added POS tests confirming agri POS frontend assets are real and define the agri order context contract.
* Surfaced agri input product synchronization status directly on the agri input product model.
* Exposed Odoo product sync status and sync messages in the input product UI.
* Added a safe Sync Odoo Product action button to the input product form.
* Added tests for product sync readiness, schema-blocked state, existing-product linking, and linked status.
* Updated README and testing strategy documentation to reflect real CI behavior.

Validation:

* python3 -m compileall addons returned 0.
* python3 -m compileall addons/agri_pos returned 0.
* ./scripts/test_modules.sh agri_pos returned 0.
* python3 -m compileall addons/agri_inventory returned 0.
* ./scripts/test_modules.sh agri_inventory returned 0.
* ./scripts/update_modules.sh returned 0 after correcting the input product view.
* ./scripts/update_modules.sh returned 0 after final validation.
* ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports returned 0.
* docs/02_testing_strategy.md was restored after an incomplete paste and now documents CI and acceptance testing.

Git:

* Pending commit after final validation.

## Milestone 10A - Production Readiness Roadmap Documentation

Status: Complete

Scope:
- Added production-readiness gap analysis.
- Added user roles and persona views plan.
- Added mobile money integration plan.
- Added accounting integration plan.
- Added Odoo frontend/OWL/POS plan.
- Added Milestone 10 implementation plan.
- Updated README and project status documentation.

Validation:
- python3 -m compileall addons returned 0.

Git:
- Commit: 7a3251e Document production readiness roadmap

## Milestone 10B - Persona Workspaces, Role Groups, and Scoped Actions

Status: Complete

Scope:
- Added new `agri_workspaces` addon.
- Added `agri.workspace.persona` model for the workspace persona registry.
- Registered eight personas:
  - Agri Administrator
  - Operations Manager
  - Duka Manager
  - Field Agent
  - Inventory Officer
  - Finance Officer
  - POS Cashier
  - Reporting User
- Added new operational groups:
  - Agri Inventory Officer
  - Agri Finance Officer
  - Agri POS Cashier
  - Agri Reporting User
- Added Field Agent Workspace.
- Added Duka Manager Workspace.
- Added Inventory Officer Workspace.
- Added Finance Workspace.
- Added Reporting Workspace.
- Added Workspace Administration.
- Added scoped actions using the logged-in user where applicable.
- Added focused operational queues for stockouts, reorder signals, payments to reconcile, and open credit balances.
- Added tests for personas, groups, actions, and scoped domains.
- Updated scripts and CI module lists to include `agri_workspaces`.
- Updated README and Milestone 10 documentation.

Design Decision:
- Real demo login users remain intentionally deferred.
- Reason: this Odoo database previously exposed accounting-related `res.partner` schema constraints. Since `res.users` creation can create or require partner records, demo login users should be created only after partner/accounting schema review.
- Milestone 10B therefore implements role groups, persona registry, workspaces, action domains, and tests without introducing fragile login-user XML data.

Validation:
- bash scripts/scaffold_check.sh returned 0.
- python3 -m compileall addons returned 0.
- ./scripts/update_modules.sh returned 0.
- ./scripts/test_modules.sh agri_workspaces returned 0.
- ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces returned 0.

Git:
- Commit: bde0c98 Add persona workspaces and role navigation
- Merge commit: fb93337 Merge persona workspaces milestone



## Milestone 10C - Mobile Money Provider and Gateway-Event Foundation

Status: Complete

Scope:
- Added `agri.payment.provider.config` for M-Pesa, Airtel Money, bank, and other provider configurations.
- Added provider environment tracking for sandbox and production.
- Added provider readiness state and readiness message computation.
- Added provider fields for merchant identifier, callback URLs, and secret references.
- Added `agri.payment.gateway.event` for staged gateway callbacks/imported provider events.
- Added gateway event fields for external reference, transaction identifiers, phone, amount, farmer, sale order, raw payload, processing state, and idempotency key.
- Extended `agri.mobile.payment` with provider configuration, gateway event, source, and idempotency metadata.
- Added gateway event processing that creates confirmed mobile payments when a farmer is linked.
- Added gateway event matching so existing mobile payments are reused instead of duplicated.
- Added sandbox provider demo records for M-Pesa and Airtel Money.
- Added provider configuration and gateway event menus under Payments and Credit.
- Added tests for provider readiness, missing configuration, gateway payment creation, farmer requirement, existing-payment matching, and reference/phone normalization.
- Updated README, mobile-money plan, and Milestone 10 implementation plan.

Design Decision:
- Live M-Pesa Daraja and Airtel Money API calls remain intentionally deferred.
- Reason: production API calls require credentials, public callback URLs, controller routing, provider approval, secret storage, retry handling, and reconciliation monitoring.
- This milestone adds the safe internal integration foundation first, so future HTTP adapters can plug into tested provider/event/payment models.

Validation:
- python3 -m compileall addons returned 0.
- ./scripts/update_modules.sh returned 0.
- ./scripts/test_modules.sh agri_payments returned 0.
- ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces returned 0.

Git:
- Commit: 265eae6 Add mobile money provider gateway foundation
- Merge commit: b4b5104 Merge mobile money gateway foundation milestone

## Milestone 10D - Accounting Integration Foundation

Status: Ready for local validation

Scope:
- Added new `agri_accounting` addon.
- Added `agri.accounting.config` for company-level accounting readiness profiles.
- Added fields for credit receivable, agri revenue, cash, M-Pesa, Airtel Money, and credit journal mapping.
- Added computed readiness state and readiness message so incomplete accounting setup is visible before posting.
- Added `agri.accounting.event` as a safe bridge event model between operational records and future formal Odoo accounting entries.
- Added sale-order accounting bridge event creation for invoice-candidate tracking.
- Added reconciled mobile-payment accounting bridge event creation for payment-reconciliation tracking.
- Added idempotency keys to prevent duplicate bridge events from repeated actions.
- Added accounting configuration and bridge-event menus under the Agri Retail ERP menu.
- Added demo accounting readiness profile without fragile chart-of-accounts assumptions.
- Added tests for configuration readiness, demo config availability, sale-order bridge event idempotency, reconciled-payment bridge events, and draft-payment blocking.
- Updated scripts and CI module lists to include `agri_accounting`.
- Updated README and accounting/milestone documentation.

Design Decision:
- Formal `account.move` posting remains intentionally deferred.
- Reason: production accounting requires confirmed chart-of-accounts mapping, tax policy, journal setup, invoicing policy, and review of OCA accounting modules before writing posted journal entries.
- This milestone creates safe accounting bridge events first, so sale/payment effects are visible and testable without prematurely creating statutory accounting records.

Validation Required After Applying Drop-In Zip:
- bash scripts/scaffold_check.sh
- python3 -m compileall addons
- ./scripts/update_modules.sh
- ./scripts/test_modules.sh agri_accounting
- ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access

Git:
- Pending local validation and commit.


## Milestone 10E - Demo Access and Login Matrix Foundation

Status: Ready for local validation after applying the drop-in package.

Scope:
- Added new `agri_demo_access` addon.
- Added `agri.demo.user.profile` model for demo login profiles.
- Registered nine demo profiles:
  - Agri Administrator
  - Western Operations Manager
  - Kakamega Duka Manager
  - Bungoma Duka Manager
  - Kakamega Field Agent
  - Inventory Officer
  - Finance Officer
  - Kakamega POS Cashier
  - Reporting User
- Added controlled Create or Update Demo User action.
- Added optional operational scope linkage for regions, dukas, and field agents.
- Added partner-default safety handling for accounting-related partner fields.
- Added Workspace Administration menu for Demo User Profiles.
- Updated Agri Administrator implied groups so the admin role covers the broader functional profile.
- Added tests for demo profiles, group mapping, admin group inheritance, and local user provisioning.
- Updated README, user-role documentation, testing strategy, and Milestone 10 plan.

Design Decision:
- Demo users are not automatically created as XML `res.users` records.
- Reason: Odoo users can create or link partners, and this project has already encountered accounting-related partner schema constraints.
- The safer approach is a profile registry plus an administrator-triggered ORM action.

Validation required:
- bash scripts/scaffold_check.sh
- python3 -m compileall addons
- ./scripts/update_modules.sh
- ./scripts/test_modules.sh agri_demo_access
- ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access


## Milestone 10F - Accounting Engine Evaluation and Adapter Readiness

Status: Ready for local validation after applying the drop-in package.

Scope:
- Added new `agri_accounting_engine` addon.
- Added `agri.accounting.engine.candidate` for accounting engine options.
- Registered four candidate paths:
  - Odoo Enterprise Accounting
  - OCA Accounting Modules
  - Cybrosys Full Accounting Kit
  - Native account.move Bridge
- Added `agri.accounting.engine.evaluation` for install, licensing, security, reporting, upgrade, and posting workflow checks.
- Added adoption guardrails so a failed or unchecked engine cannot be adopted.
- Added `agri.accounting.adapter.profile` to keep the safe bridge-only default until an engine is adopted.
- Added a shortlisted Cybrosys evaluation record without making Cybrosys a hard dependency.
- Added menus under Accounting Foundation > Engine Evaluation.
- Added tests for candidate records, Cybrosys shortlist status, adoption guardrails, and bridge-only adapter safety.
- Updated scripts and CI module lists to include `agri_accounting_engine`.
- Updated README and accounting documentation.

Design Decision:
- Cybrosys Full Accounting Kit is now installed as an external accounting UI/reporting layer, not as the agri posting adapter.
- Reason: a third-party accounting module must pass install, licensing, security, reporting, upgrade, and workflow tests before it becomes the accounting engine.
- The bridge-event architecture remains stable regardless of the final accounting engine.

Validation required:
- bash scripts/scaffold_check.sh
- python3 -m compileall addons
- ./scripts/update_modules.sh
- ./scripts/test_modules.sh agri_accounting_engine
- ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine

## Milestone 10G - Native Accounting Posting Readiness

Status: Ready for local validation after applying the drop-in package.

Scope:
- Added new `agri_accounting_posting` addon.
- Added `agri.accounting.posting.rule` for event-specific accounting mappings.
- Added provider-aware posting rules for M-Pesa, Airtel Money, bank, and other payment events.
- Added target journal, debit account, and credit account readiness checks.
- Added `agri.accounting.posting.plan` as an idempotent dry-run plan generated from accounting bridge events.
- Extended `agri.accounting.event` with posting-plan counts, posting-plan state, and Prepare Posting Plan action.
- Added default mapping-required rules without assuming a chart of accounts.
- Added menus under Accounting Foundation > Posting Readiness.
- Added tests for demo rules, blocked plan creation, idempotent plan creation, rule safety, and auto-post guardrails.
- Updated scripts and CI module lists to include `agri_accounting_posting`.
- Updated README and accounting documentation.

Design Decision:
- This milestone still does not create or post `account.move` records.
- Reason: formal accounting posting must only happen after chart-of-accounts, journals, taxes, selected engine, and approval workflow are configured.
- The posting-plan layer makes the future move values visible and testable without prematurely affecting statutory ledgers.

Validation required:
- bash scripts/scaffold_check.sh
- python3 -m compileall addons
- ./scripts/update_modules.sh
- ./scripts/test_modules.sh agri_accounting_posting
- ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting
## Milestone 10H - Selected Native account.move Accounting Engine

Status: In Progress

Scope:

* Add `agri_accounting_native_move`.
* Select Native account.move Bridge as the baseline accounting engine.
* Keep Cybrosys Full Accounting Kit and OCA accounting modules as sandbox candidates only.
* Add guarded posting from approved posting plans to real `account.move` records.
* Link generated account moves back to posting plans and accounting bridge events.
* Add tests for guarded default behavior, blocked posting, successful posting, and idempotency.

Validation target:

* `bash scripts/scaffold_check.sh`
* `python3 -m compileall addons`
* `./scripts/update_modules.sh`
* `./scripts/test_modules.sh agri_accounting_native_move`
* `./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup`


## Milestone 10I: Accounting Model Setup and Bridge Verification

Status: Implementation package prepared.

Milestone 10I adds the `agri_accounting_model_setup` module. It binds the selected native accounting engine to actual Odoo accounting models and provides controlled setup actions for demo accounts, journals, bridge configuration synchronization, and posting-rule mapping.

Validation target:

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons
./scripts/update_modules.sh
./scripts/test_modules.sh agri_accounting_model_setup
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

## Milestone 11A - POS Frontend Professionalization

Status: Drop-in prepared

Scope:

* Professionalized the agri POS frontend contract helpers.
* Added structured order-mode metadata for cash, mobile money, credit, and mixed payments.
* Added helper functions for order-context summary, warning generation, context completion, and backend serialization.
* Expanded QWeb / OWL-ready templates for context badge, order summary panel, readiness warnings, and payment-mode hints.
* Added dedicated POS SCSS styling for context badges, summary panels, warnings, and responsive layout.
* Kept backend accounting, mobile money gateway, credit ledger, and native account.move posting behavior unchanged.

Validation target:

* bash scripts/scaffold_check.sh
* python3 -m compileall addons/agri_pos
* ./scripts/update_modules.sh
* ./scripts/test_modules.sh agri_pos
* combined custom suite


## Milestone 10J - Cybrosys Runtime Availability Evidence

Status: Complete

Scope:
- Vendored Cybrosys `base_account_budget` and `base_accounting_kit` under `vendor_addons/cybrosys`.
- Preserved Cybrosys attribution and LGPL-3 licensing in the vendored modules.
- Added a local Odoo Docker image extension with `qifparse==0.5`.
- Updated the Odoo addon path to include `vendor_addons/cybrosys`.
- Installed `account_check_printing`, `base_account_budget`, and `base_accounting_kit` in the local validation database.
- Kept first-party agri posting on the guarded native `account.move` bridge.
- Did not add a first-party agri dependency on `base_accounting_kit`.

Validation evidence:
- `docker compose build odoo` completed successfully.
- `qifparse 0.5` was verified inside the Odoo container.
- The Cybrosys install command completed with exit code `0`.
- `ir_module_module` showed `base_account_budget` and `base_accounting_kit` installed.
- Focused accounting bridge tests returned `0`.
- Wider custom suite returned `0`.

Git evidence:
- Runtime registration commit: `533f0e2 Register Cybrosys accounting engine`
- Merge commit: `11b9fb1 Merge Cybrosys accounting engine milestone`

Boundary:
- Cybrosys is available as the Community accounting UI/reporting layer.
- Cybrosys is not the agri posting adapter.
- The selected agri posting path remains the native `account.move` / `account.move.line` bridge.
- Security review, reporting-depth checks, upgrade validation, and direct Cybrosys-specific workflow integration remain separate future validation areas.

## Post-v0.19.4 Fix - Cybrosys Vendor Addon Asset Path Isolation

Status: Locally validated

Scope:
- Moved Cybrosys modules from `addons/vendor/cybrosys` to `vendor_addons/cybrosys`.
- Updated `config/odoo.conf` to use `/mnt/vendor-addons/cybrosys`.
- Updated `docker-compose.yml` to mount `./vendor_addons/cybrosys:/mnt/vendor-addons/cybrosys`.
- Preserved Cybrosys runtime availability and accounting boundary semantics.
- Removed the `/mnt/extra-addons/vendor` path that caused Odoo/Bootstrap Sass import resolution to look for `/mnt/extra-addons/vendor/rfs`.
- Added `docs/25_cybrosys_vendor_asset_path_fix.md` to record the root cause, fix, and validation rule.

Validation evidence from local run:
- Odoo service recreated with `agri-retail-erp-odoo:18.0-local`.
- Generated backend CSS asset no longer contains `css error`, `vendor/rfs`, or `File to import`.
- `./scripts/update_modules.sh` returned `0`.
- `./scripts/check_cybrosys_runtime.sh` returned `0`.
- `bash scripts/scaffold_check.sh` returned `0`.
- `python3 -m compileall addons/agri_accounting_engine addons/agri_pos` returned `0`.
- `./scripts/test_modules.sh agri_accounting_engine,agri_pos` returned `0`.

Boundary:
- This is a vendor-path and documentation alignment fix, not a change to first-party agri posting behavior.
- Cybrosys remains available as a Community accounting UI/reporting layer.
- Native `account.move` remains the selected agri posting authority.
- Security, reporting-depth, direct workflow integration, and upgrade checks remain future production-readiness gates.


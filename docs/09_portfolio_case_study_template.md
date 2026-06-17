# Portfolio Case Study: Agri Retail ERP for Odoo

## Project summary

Agri Retail ERP is a custom Odoo 18 extension for rural agricultural retail operations. It models how farmers, field agents, dukas, inventory teams, finance users, and operations managers interact in a distributed agri-input retail network.

The project was built as a production-style ERP engineering portfolio project with modular Odoo addons, PostgreSQL-backed workflows, XML views, business constraints, automated tests, demo data, and end-to-end acceptance validation.

## Problem

Rural retail operations often involve disconnected processes:

- farmer registration happens separately from sales;
- duka stock visibility is delayed or manual;
- credit sales need repayment tracking;
- mobile money references need reconciliation;
- POS and sales workflows need farmer and duka context;
- managers need operational visibility across stock, payments, credit, and sales.

The project addresses this by connecting these workflows inside Odoo.

## Solution

The system extends Odoo with six domain modules:

- agri_core: regions, dukas, field agents, farmer groups, farmers
- agri_inventory: input catalog, stock policies, stock observations
- agri_sales: farmer-linked sales orders and inventory-aware confirmation
- agri_payments: mobile money and credit ledger workflows
- agri_pos: farmer/duka-aware POS readiness
- agri_reports: operational snapshots, drill-downs, demo data, and acceptance testing

## Architecture

The architecture follows a modular Odoo addon structure:

    addons/agri_core
    addons/agri_inventory
    addons/agri_sales
    addons/agri_payments
    addons/agri_pos
    addons/agri_reports

Each module owns its business logic, views, security rules, and tests. Cross-module integration is introduced progressively through milestone branches and validated after every change.

## Key engineering decisions

### 1. Modular domain boundaries

The system keeps core identity and operational geography separate from inventory, sales, payments, POS, and reporting. This keeps the implementation maintainable and allows each module to evolve independently.

### 2. Business-rule enforcement in the backend

Critical workflow rules are enforced in Odoo models, not only in the UI. Examples include:

- farmer and duka region alignment
- active duka requirement
- farmer credit eligibility
- mobile money reference validation
- stock availability before sales confirmation
- credit ledger consistency
- payment reconciliation effects

### 3. Test-driven hardening

Each milestone added or improved tests before being merged. The final acceptance test validates the full workflow from core setup through reporting.

### 4. Safe product synchronization

The project avoids unsafe direct XML creation of Odoo product-template records in the local schema because installed modules can introduce required fields. The safer approach is controlled ORM synchronization and linking to existing Odoo products.

## End-to-end workflow

The tested workflow is:

1. Create region.
2. Create duka.
3. Register farmer.
4. Create agri input product.
5. Create stock policy.
6. Record stock observation.
7. Create farmer credit sale.
8. Confirm sale with inventory checks.
9. Create credit ledger.
10. Confirm mobile money payment.
11. Reconcile payment.
12. Clear credit balance.
13. Verify POS input inventory availability.
14. Create operational snapshot.
15. Verify report metrics and health status.

## Testing strategy

The project includes targeted module tests and a combined custom suite.

Run all custom tests:

    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access

Run reporting and acceptance tests:

    ./scripts/test_modules.sh agri_reports

Update modules:

    ./scripts/update_modules.sh

Expected result: commands return exit code 0.

## Milestone summary

### Milestone 1: Core hardening

Implemented and tested region, duka, field-agent, farmer-group, and farmer foundations.

### Milestone 2: Inventory hardening

Added duka stock policies, observations, stock states, and reorder logic.

### Milestone 3: Product catalog

Added agri input categories/products and connected them to inventory.

### Milestone 4: Sales

Connected agri inputs to sale order lines and enforced stock-aware confirmation.

### Milestone 5: Payments and credit

Added mobile payments, credit ledger, and sale-order payment status integration.

### Milestone 6: POS

Added duka/farmer POS context, input product mapping, and inventory/payment awareness.

### Milestone 7: Reports

Added operational snapshots, drill-downs, health indicators, and reporting demo data.

### Milestone 8: Demo and acceptance readiness

Added end-to-end acceptance testing, demo data, demo script, README polish, and portfolio packaging.

## Demo narrative

A farmer in Kakamega is registered under a field agent and preferred duka. The duka stocks farm inputs such as hybrid maize seed. Operations define a stock policy and record physical stock observations. The farmer buys inputs on credit. The sale creates a credit ledger entry. A mobile money payment is confirmed and reconciled, clearing the farmer's credit balance. Operations review a snapshot showing farmer, stock, sales, payment, and credit health metrics.

## What this demonstrates

This project demonstrates:

- Odoo module development
- Python backend engineering
- PostgreSQL-backed ERP workflows
- XML view/action/menu customization
- business process modeling
- test-driven development
- end-to-end acceptance testing
- reporting and operational dashboards
- domain-driven design for field operations

## Interview talking points

Use this project to discuss:

- how to decompose ERP workflows into Odoo modules;
- how Odoo ORM constraints protect business correctness;
- how stock observations can support rural inventory decisions;
- how credit and mobile money workflows can be linked;
- how acceptance tests reduce regression risk;
- how to handle real-world schema constraints safely;
- how to build software for field operations where usability and data quality matter.

## Final validation checklist

Before presenting:

    git status --short
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access

Expected result:

- clean git working tree
- module update returns 0
- combined custom suite returns 0


## Accounting foundation talking point

The accounting work is intentionally staged. The project does not immediately create posted journal entries because formal accounting needs chart-of-accounts and journal configuration. Instead, Milestone 10D adds accounting bridge events, linking sale orders and reconciled mobile payments to finance-review records with idempotency protection. This shows production-style caution: operational records are connected to accounting workflows without unsafe or premature statutory postings.


## Milestone 10E portfolio note - demo access readiness

The project now includes a formal demo login matrix through `agri_demo_access`. This helps reviewers see who uses the system and how each role maps to a workspace. It also demonstrates disciplined engineering: demo users are not blindly seeded with XML. They are prepared through a controlled ORM action because Odoo users depend on partner records and partner/accounting constraints can vary by database.

## Milestone 10F portfolio note - Accounting engine selection discipline

The project now includes an accounting engine evaluation layer instead of blindly depending on one accounting kit.

This is important because formal accounting affects invoices, receivables, journals, mobile-money reconciliation, taxes, reporting, auditability, and upgrade safety.

The implementation demonstrates that Cybrosys Full Accounting Kit is treated as a serious candidate, but not adopted without install, licensing, security, reporting, upgrade, and workflow validation. The same evaluation path also supports Odoo Enterprise Accounting, OCA accounting modules, and a native account.move bridge.

Interview framing:

> I did not simply install a third-party accounting kit and call accounting done. I built a tested accounting bridge and then added an accounting-engine evaluation layer. That lets us compare Cybrosys, OCA, Enterprise Accounting, or native account.move posting objectively before turning bridge events into formal accounting entries.

## Accounting posting-readiness portfolio note

Milestone 10G demonstrates disciplined accounting design. Instead of posting journal entries prematurely, the project creates a posting-rule and posting-plan layer that exposes journals, debit accounts, credit accounts, providers, amounts, and dry-run move values. This allows reviewers to see that formal posting has been designed carefully while protecting the system from unapproved statutory ledger changes.

## Accounting Engine Selection Portfolio Note

Native account.move Bridge selection demonstrates that the project does not blindly install third-party accounting kits. The system evaluates Cybrosys, OCA, Enterprise Accounting, and native account.move, then selects the native account.move path for the main baseline because it is controlled, testable, and already compatible with the Odoo accounting dependency.

This is a strong interview point: external kits remain candidates, while the core agri workflow now has a validated bridge from operational events to real Odoo accounting moves.

## Milestone 10I Portfolio Note

The accounting bridge was finalized with a native model setup layer. This demonstrates that the selected native `account.move` engine is not floating above the ERP. It is bound to real Odoo accounting models and can map agri sales/mobile-money events to concrete journals and accounts while keeping formal posting guarded.

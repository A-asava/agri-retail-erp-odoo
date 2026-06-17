# Demo Script

## Demo objective

Show a complete rural retail ERP flow for an agricultural field operation:

1. Register operating regions and dukas.
2. Register field agents, farmer groups, and farmers.
3. Maintain a farm input catalog.
4. Configure duka-level stock policies.
5. Capture physical stock observations.
6. Review low-stock and stockout signals.
7. Create and validate farmer sales / credit workflows.
8. Reconcile mobile money payments.
9. Review operational snapshots and drill down to source records.
10. Explain how the end-to-end acceptance test proves the full workflow.

## Demo story

A farmer in Kakamega is registered under a local field agent and preferred duka. The duka carries farm inputs such as hybrid maize seed and fertilizer. Operations teams track minimum stock thresholds and physical stock counts. If a farmer buys inputs on credit, the sale creates a credit ledger entry. When the farmer pays through mobile money, the payment is confirmed and reconciled, clearing the credit balance. Operations managers then review a daily snapshot showing farmer coverage, stock health, sales, payments, and credit exposure.

## Demo roles

- Agri Administrator: configures regions, dukas, catalog, and access.
- Field Agent: supports farmer onboarding and farmer-linked orders.
- Duka Manager: records stock observations and supports pickup/POS activity.
- Finance Officer: confirms and reconciles mobile payments.
- Operations Manager: reviews snapshots, stock pressure, and payment/credit health.

## Demo data already available

### Core

- Kenya Western Operations
- Kakamega Territory
- Bungoma Territory
- Kakamega Demo Duka
- Bungoma Demo Duka
- Grace Achieng, Kakamega field agent
- Peter Wekesa, Bungoma field agent
- Mary Atieno, Kakamega demo farmer
- John Barasa, Bungoma demo farmer

### Inventory

- Seeds
- Fertilizers
- Crop Protection
- Hybrid Maize Seed 2kg
- DAP Fertilizer 50kg
- CAN Fertilizer 50kg
- Kakamega stock policy and stock observations
- Bungoma stock policy and stock observations

### Reporting

- Kakamega Daily Operations Snapshot
- Bungoma Daily Operations Snapshot

## Live UI walkthrough

### 1. Open the app

Open Agri Retail ERP from the Odoo app menu.

Expected result: the main navigation shows Core, Inventory, Sales, Payments and Credit, POS, and Reports.

### 2. Review the operating structure

Open:

- Core -> Regions
- Core -> Dukas
- Core -> Field Agents
- Core -> Farmers

Expected result: Kakamega and Bungoma operating structures are visible, with active dukas and farmers assigned to the correct regions.

### 3. Review farm input catalog

Open:

- Inventory -> Input Categories
- Inventory -> Input Products

Expected result: Seeds, Fertilizers, and Crop Protection are visible. Demo input products include Hybrid Maize Seed 2kg, DAP Fertilizer 50kg, and CAN Fertilizer 50kg.

### 4. Review duka stock controls

Open:

- Inventory -> Stock Policies
- Inventory -> Stock Observations

Expected result:

- Kakamega has a maize seed policy and stock observations.
- Bungoma has fertilizer observations, including stockout and excess scenarios.
- Low stock and stockout states are visible for operational decision-making.

### 5. Review operational reporting

Open:

- Reports -> Operational Snapshots

Open the Kakamega and Bungoma demo snapshots.

Expected result:

- The snapshot shows scope, region, duka, stock health, credit health, and attention status.
- Drill-down buttons open the underlying farmers, dukas, policies, observations, stockouts, reorder signals, sales orders, POS orders, mobile payments, and credit ledger entries.

### 6. Demonstrate the tested end-to-end workflow

Explain that the full workflow is protected by an automated acceptance test:

    ./scripts/test_modules.sh agri_reports

The acceptance test validates:

- region creation
- duka creation
- farmer registration
- input product creation
- stock policy setup
- stock observation
- credit sale confirmation
- credit ledger creation
- mobile payment confirmation
- payment reconciliation
- POS inventory availability check
- operational snapshot metric verification

This proves the business workflow is not only visible in the UI but also protected against regression.

## Technical talking points

- Odoo ORM models are modular and domain-driven.
- Constraints enforce region alignment, farmer status, credit status, stock availability, and payment consistency.
- Inventory checks use latest duka stock observations before sale confirmation.
- Credit ledger entries are created from confirmed credit sales.
- Reconciled mobile payments create credit entries and clear outstanding balances.
- Operational snapshots aggregate activity across core, inventory, sales, POS, payments, and credit.
- The custom test harness validates individual modules and the combined custom suite.

## Current demo limitation

The demo catalog intentionally avoids creating new Odoo product-template fixtures directly in XML because some local Odoo accounting/product schemas can contain required fields from installed modules. The safe production approach is to link agri input products to existing Odoo products through controlled ORM logic or a schema-safe product synchronization path.

## Validation commands

Run these before demo:

    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces

Expected result: both commands return exit code 0.

## Closing statement

This project demonstrates a production-style Odoo ERP extension for rural agricultural retail operations. It covers farmer registration, duka management, field-agent alignment, input catalog management, inventory monitoring, sales validation, credit and mobile money workflows, POS readiness, reporting, and automated end-to-end acceptance testing.

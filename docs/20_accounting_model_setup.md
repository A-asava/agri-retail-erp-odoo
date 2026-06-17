# Accounting Model Setup and Bridge Verification

## Purpose

This document records the final accounting-bridge setup pass before POS frontend professionalization. The goal is to prove that the selected native `account.move` engine is backed by real Odoo accounting models and that agri bridge events can resolve to concrete journals and accounts.

## Why this milestone exists

Earlier accounting milestones created:

1. Accounting bridge events.
2. Accounting engine evaluation.
3. Posting rules and dry-run posting plans.
4. A selected native `account.move` posting adapter.

That was not enough by itself. A serious accounting bridge also needs a clear mapping from agri business events to actual Odoo accounting records. Milestone 10I adds that missing setup layer.

## Native Odoo accounting models bound

The bridge now explicitly depends on these native accounting models:

- `account.account`
- `account.journal`
- `account.move`
- `account.move.line`
- `account.tax`
- `res.partner`
- `sale.order`

The agri-specific bridge remains connected to:

- `agri.accounting.event`
- `agri.accounting.posting.rule`
- `agri.accounting.posting.plan`
- `agri.accounting.config`
- `agri.accounting.adapter.profile`

## Setup model

The new model is:

```text
agri.accounting.model.binding
```

It captures the accounting model setup for one company.

Main mappings:

- Farmer receivable account
- Agri revenue account
- M-Pesa clearing account
- Airtel Money clearing account
- Cash clearing account
- Credit control account
- Sale journal
- Cash journal
- M-Pesa journal
- Airtel Money journal
- Credit journal
- Optional output tax placeholder
- Native adapter profile
- Agri accounting bridge configuration

## Key actions

### Create Demo Accounting Models

Creates or reuses a portfolio-safe set of demo `account.account` and `account.journal` records. The operation is idempotent, so repeated runs reuse existing demo records instead of duplicating the setup.

### Sync Bridge Configuration

Updates `agri.accounting.config` with the mapped receivable, revenue, cash, M-Pesa, Airtel, and credit journals/accounts.

### Apply Posting Rules

Applies mapped accounts and journals to default posting rules:

- Sale invoice candidate: debit farmer receivable, credit agri revenue.
- M-Pesa reconciliation: debit M-Pesa clearing, credit farmer receivable.
- Airtel Money reconciliation: debit Airtel clearing, credit farmer receivable.
- Credit receivable signal: debit farmer receivable, credit credit-control account.

Automatic formal posting remains disabled on these rules by default.

## Guardrails

Milestone 10I does not automatically post accounting entries. It prepares the bridge so that posting is possible only after finance review enables the native posting guardrails.

Current state:

```text
Native models available -> accounts/journals mapped -> bridge config synced -> posting rules mapped -> dry-run plans ready -> formal posting guarded
```

## Validation expectations

The milestone is considered complete when these pass:

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons
./scripts/update_modules.sh
./scripts/test_modules.sh agri_accounting_model_setup
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

## Interview-ready explanation

The accounting bridge is not just a theoretical adapter. It now binds the agri workflow to concrete Odoo accounting models: accounts, journals, move lines, partners, and sale orders. We deliberately kept automatic posting guarded, but proved that bridge events can generate ready posting plans against real accounting records. This gives us a professional accounting foundation before moving to POS frontend work.

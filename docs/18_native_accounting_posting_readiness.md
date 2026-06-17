# Native Accounting Posting Readiness

## Purpose

This document explains Milestone 10G: the safe posting-readiness layer between agri accounting bridge events and future formal Odoo `account.move` posting.

The project now has operational sales, mobile-money reconciliation, credit ledgers, accounting bridge events, and an accounting-engine evaluation layer. The next step is not to immediately post journal entries. The next professional step is to define the exact posting rules, debit/credit mappings, journals, idempotency controls, and dry-run output that will make future posting safe.

## Why this exists

Accounting is high-risk. Wrong postings can damage financial statements. For that reason, this milestone creates posting plans, not posted moves.

The system can now answer these questions before posting:

- Which event is being posted?
- Which journal should receive it?
- Which account is debited?
- Which account is credited?
- Which payment provider is involved?
- Is the amount positive?
- Has a posting plan already been generated for this event?
- What would the future `account.move` payload look like?

## Implemented module

`agri_accounting_posting`

## Main models

### `agri.accounting.posting.rule`

Defines reusable mapping rules for accounting event types.

A rule stores:

- company
- event type
- provider filter
- adapter profile
- target journal
- debit account
- credit account
- debit line label
- credit line label
- readiness state
- auto-post guard flag

The rule is considered ready for dry run only when journal, debit account, credit account, and adapter profile are selected.

### `agri.accounting.posting.plan`

Represents a dry-run posting plan generated from one accounting bridge event.

A plan stores:

- accounting event
- selected posting rule
- event type
- source sale order
- source mobile payment
- amount
- currency
- journal
- debit account
- credit account
- idempotency key
- processing state
- dry-run move values
- future account move link

A plan may be blocked, draft, ready for posting, posted, or cancelled.

## Accounting event extension

`agri.accounting.event` now has:

- posting plan count
- posting plan state
- posting plan list
- Prepare Posting Plan action

The action is idempotent. Running it multiple times for the same accounting event updates the same plan instead of creating duplicates.

## Default posting rules

The module installs default mapping-required rules:

- Sale Invoice Candidate - Mapping Required
- M-Pesa Reconciliation - Mapping Required
- Airtel Money Reconciliation - Mapping Required
- Credit Receivable Signal - Mapping Required

These records intentionally do not select accounts or journals. They make the required mappings visible without assuming a chart of accounts.

## What this milestone does not do

This milestone does not:

- post `account.move` records
- create invoices
- select a final accounting engine
- install Cybrosys
- install OCA accounting modules
- configure taxes
- configure fiscal positions
- automate statutory ledgers

## Why no actual posting yet

Formal posting should only happen after:

- chart of accounts is confirmed
- sales journal and payment journals exist
- receivable and revenue accounts are selected
- tax policy is decided
- accounting engine is adopted
- finance users approve the mapping
- tests cover duplicate prevention and rollback scenarios

## Interview defense

If asked why the system still does not post journal entries, say:

> I deliberately separated accounting bridge events from posting plans and formal accounting moves. This prevents premature statutory postings while still showing the exact mapping, journal, debit, credit, amount, and idempotency logic needed for production posting. The next step is to connect approved posting plans to `account.move` after the accounting engine and chart-of-accounts setup are validated.

## Validation commands

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons
./scripts/update_modules.sh
./scripts/test_modules.sh agri_accounting_posting
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting
```

## Handoff to Milestone 10H

Milestone 10H completes the bridge by selecting the Native account.move Bridge as the main baseline engine and adding guarded real account.move creation from approved posting plans. The dry-run values created in this milestone become the reviewable blueprint for the real move posted in the next layer.

## Native Model Binding Completion

Milestone 10I adds the accounting model binding step that must happen before wider frontend work. It ensures that the native accounting bridge is connected to concrete Odoo accounting records rather than abstract planning fields only.

The new binding profile can create a portfolio-safe demo chart subset, sync the agri accounting bridge configuration, and apply the mapped accounts/journals to the posting rules. This validates that bridge events can flow into posting plans using real `account.account` and `account.journal` records while formal posting remains controlled by the native move guardrails.

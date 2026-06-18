# Accounting Integration Plan

## Purpose

This document defines the path from the current operational finance workflow to formal Odoo accounting integration.

The project currently has strong operational finance behavior: mobile payment records, payment states, reconciliation, sale-order payment status, credit ledger debits, repayments, balances, and overdue tracking. That is not the same as full statutory accounting.

The next accounting milestone should connect these operational records to formal Odoo accounting records in a controlled, testable way.

## Current state

Implemented operational finance capabilities:

- Sale orders can be cash, mobile money, credit, or mixed.
- Mobile payment references can be recorded.
- Payments can be confirmed, reconciled, rejected, and reset.
- Credit ledger debit entries can be created from credit sales.
- Credit repayment entries can be created from reconciled mobile payments.
- Sale-order payment status can be computed.
- Credit balances and states can be tracked.

Existing accounting dependency:

- The sales and payment modules already depend on Odoo accounting where required.

## Current gap

The system does not yet fully post to accounting.

Missing capabilities:

- Customer invoice creation from agri sales.
- Journal entries for mobile money payments.
- Receivable move lines tied to credit ledger entries.
- Bank/mobile-money journal reconciliation.
- Tax and fiscal position behavior.
- Chart-of-accounts policy.
- Financial reporting based on formal account moves.

## Accounting design principle

Operational ledger and accounting ledger should be connected but not confused.

Operational ledger answers:

- Which farmer owes money?
- Which sale created the debt?
- Which mobile payment reduced the balance?
- Which duka or region is affected?
- Which records need operational follow-up?

Accounting ledger answers:

- Which receivable account was debited?
- Which revenue account was credited?
- Which payment journal received money?
- Which taxes apply?
- Which journal entries are posted?
- Which fiscal reports can be produced?

The project should preserve the operational credit ledger while linking it to formal accounting records.

## Proposed accounting objects

### Standard Odoo objects to use

- `account.move`
- `account.move.line`
- `account.journal`
- `account.account`
- `account.payment`
- `res.partner`
- `sale.order`

### Proposed custom links

Add fields where needed:

- Credit ledger entry to account move.
- Credit ledger repayment to payment move.
- Mobile payment to account payment or account move.
- Agri sale order to generated invoice/account move.

## Journal strategy

Proposed journals:

- Cash Sales Journal.
- M-Pesa Receipts Journal.
- Airtel Money Receipts Journal.
- Credit Receivables Journal.
- Adjustment/Write-off Journal.

These may be standard Odoo journals configured through data or setup instructions.

## Account strategy

Proposed account categories:

- Agri Input Sales Revenue.
- Farmer Receivables.
- Mobile Money Clearing.
- Cash on Hand.
- Discounts/Subsidies if needed.
- Write-offs or bad debt if needed.

Exact chart-of-accounts behavior should depend on the accounting localization installed in the target database.

## OCA accounting modules strategy

OCA accounting addons should be integrated carefully, not blindly.

Reason:

- OCA modules are useful, but each module has dependencies and version compatibility requirements.
- Pulling many addons at once can destabilize a validated custom ERP baseline.
- The correct strategy is to install the smallest useful accounting support layer first.

Candidate OCA areas to evaluate:

- Account financial tools.
- Account invoicing extensions.
- Financial reporting tools.
- Partner/accounting usability helpers.
- Reconciliation helpers.

Rules for OCA integration:

1. Clone OCA repositories outside the custom addon source tree or add them as a controlled external addons path.
2. Pin branch/version to Odoo 18.0 where available.
3. Install one module at a time.
4. Run module update after each addition.
5. Run the combined custom suite after each addition.
6. Add tests proving custom agri workflows still work.
7. Document every external dependency.

## Proposed implementation phases

### Phase 13A: Accounting policy document

Deliverables:

- Decide invoice-first vs journal-entry-first strategy.
- Decide whether cash/mobile/credit sales create invoices.
- Decide how credit ledger maps to receivables.
- Decide how taxes are treated in demo phase.

### Phase 13B: Accounting configuration foundation

Deliverables:

- Journals for cash, M-Pesa, Airtel, credit receivable.
- Required accounts or documented account mapping.
- Configuration views or setup documentation.
- Demo-safe accounting fixtures where possible.

### Phase 13C: Sale-to-invoice/account-move integration

Deliverables:

- Create invoice/account move from agri sale order.
- Link sale order to generated accounting record.
- Prevent duplicate invoice/account move generation.
- Add tests for cash, mobile, credit, and mixed sales.

### Phase 13D: Mobile payment accounting integration

Deliverables:

- Convert reconciled mobile payment into account payment or journal entry.
- Link payment record to accounting record.
- Prevent duplicate posting.
- Add tests for confirmed vs reconciled vs rejected states.

### Phase 13E: Credit ledger receivable integration

Deliverables:

- Link credit debit entries to receivable move lines.
- Link repayments to receivable reduction.
- Keep operational balance and accounting balance explainable.
- Add tests for full, partial, overdue, and written-off credit.

### Phase 13F: OCA accounting evaluation

Deliverables:

- Add external addons path for selected OCA repos.
- Install minimal required modules.
- Validate compatibility.
- Document selected modules and reason for inclusion.

## Accounting tests required

Minimum test set:

- Credit sale creates one receivable accounting record.
- Cash sale does not create credit receivable.
- Mobile payment only posts after reconciliation.
- Rejected payment does not post accounting records.
- Duplicate posting is blocked.
- Credit repayment reduces receivable balance.
- Mixed sale splits paid and credit portions correctly.
- Accounting record links back to sale/payment/credit ledger.
- Combined custom suite passes after accounting integration.

## Demo limitation statement

Until this milestone is complete, the correct statement is:

The project has operational finance and credit-ledger logic, but formal accounting posting is a planned productionization milestone. Current records track business payment state and credit exposure. The next accounting phase will connect those records to Odoo account moves, journals, receivables, and selected OCA accounting tools where appropriate.

## Definition of done

Accounting integration is complete when:

- Agri sales can generate accounting records.
- Reconciled mobile payments can post to payment journals.
- Credit ledger entries are linked to receivables.
- Duplicate accounting posting is prevented.
- Tests prove all supported payment modes.
- Reports can distinguish operational balance and accounting balance.
- Documentation explains the accounting workflow clearly.


## Milestone 10D implementation update - Accounting bridge foundation

Milestone 10D introduces an internal accounting foundation without prematurely creating posted journal entries.

Implemented components:

- `agri.accounting.config` for company-level accounting readiness profiles.
- `agri.accounting.event` for bridge events between operational records and formal accounting.
- Sale-order bridge events for invoice-candidate tracking.
- Reconciled mobile-payment bridge events for payment-reconciliation tracking.
- Idempotency keys to prevent duplicate bridge events.
- A demo accounting readiness profile that does not assume a chart of accounts is already configured.
- Tests for config readiness, demo config availability, sale bridge events, payment bridge events, and draft-payment blocking.

Current accounting status:

- Operational finance is already represented through sale orders, mobile payments, and credit ledger entries.
- Milestone 10D now adds a controlled bridge layer toward formal accounting.
- Actual `account.move` posting remains deferred until chart-of-accounts, journals, tax treatment, and posting rules are explicitly configured.

Next accounting milestone:

- Add accounting configuration wizard or setup checklist.
- Map real journals and accounts.
- Decide whether to use native Odoo invoices, OCA accounting addons, or a controlled account-move generation workflow.
- Add tests for invoice/account-move creation after accounting mapping is complete.

## Milestone 10F update - Accounting engine evaluation

The accounting integration path now includes an explicit engine-evaluation layer.

The following engines are candidates:

- Odoo Enterprise Accounting.
- OCA accounting modules.
- Cybrosys Full Accounting Kit.
- Native `account.move` bridge.

The project will not make an external module responsible for agri posting until it passes install, licensing, security, posting workflow, reporting, and upgrade checks. Cybrosys has passed local runtime installation and is available as the Community accounting UI/reporting layer; it is not the agri posting adapter, and deeper reporting/security/upgrade validation remains future work.

The safe default remains bridge events only. Formal posting is guarded by adapter profiles and future tests.

Validation commands:

    bash scripts/scaffold_check.sh
    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_accounting_engine
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine

## Milestone 10G update - Native posting readiness

The project now includes a native accounting posting-readiness layer through `agri_accounting_posting`.

This layer adds posting rules and posting plans but does not create `account.move` records yet. It is designed to make the future posting step controlled, reviewable, and testable.

Key additions:

- Event-specific posting rules.
- Provider-aware mobile-money posting rules.
- Debit account, credit account, and journal mapping checks.
- Idempotent posting plans generated from accounting bridge events.
- Dry-run move-value generation for future `account.move` creation.
- Blocked-state visibility when mappings are incomplete.

Formal posting remains deferred until chart-of-accounts, taxes, journals, adapter profile, and accounting-engine adoption are approved.

## Selected Engine Decision - Native account.move Bridge

The main baseline now uses Native account.move Bridge as the selected agri posting engine. Cybrosys Full Accounting Kit is installed in the local validation runtime as the Community accounting UI/reporting layer, while OCA accounting modules remain future candidates for isolated evaluation.

The bridge sequence is:

```text
agri.accounting.event -> agri.accounting.posting.plan -> account.move
```

Formal posting is guarded. A plan must be ready, mapped, linked to the selected native adapter, and explicitly enabled through the posting rule before an account move can be created.

Cybrosys is now a vendored and installed accounting UI/reporting dependency. It should still not be treated as the agri posting adapter unless a future milestone proves direct workflow compatibility and adds targeted tests.

## Milestone 10I: Native Accounting Model Setup

Milestone 10I closes the gap between the selected native `account.move` engine and the actual Odoo accounting models it depends on. The bridge now has a dedicated setup layer for binding the agri workflow to native Odoo accounting records before the project moves to POS frontend work.

The setup layer uses the native `account` module models directly:

- `account.account` for farmer receivables, agri revenue, mobile-money clearing, cash clearing, and credit-control accounts.
- `account.journal` for sale, cash, M-Pesa, Airtel Money, and credit posting journals.
- `account.move` and `account.move.line` for formal native posting.
- `account.tax` as an explicit future tax mapping placeholder.
- `res.partner` and `sale.order` as partner/order sources for accounting references.

The bridge is still guarded. Milestone 10I maps models and rules, syncs bridge configuration, and proves dry-run posting readiness. It does not turn on automatic formal posting by default.

# Milestone 10H - Selected Native account.move Accounting Engine

## Decision

The selected posting engine for first-party agri accounting events is the **Native account.move Bridge**.

This decision means agri bridge events and posting plans create formal journal entries through Odoo's native `account.move` and `account.move.line` models when guardrails pass.

## Update after Milestone 10J

Cybrosys Full Accounting Kit was later vendored, attributed, and installed in the local validation runtime as the Community accounting UI/reporting layer. That does not replace the selected agri posting engine.

Current boundary:

- Cybrosys provides locally installed Community accounting screens, report menus, budget support, assets, bank-statement import, and related accounting tools; report-by-report production validation remains future work.
- The agri posting adapter remains `agri_accounting_native_move`.
- First-party posting still flows through posting rules, posting plans, native account.move preparation, and Odoo's own `move.action_post()` validation.
- Direct Cybrosys-specific posting behavior is not used by the agri workflow.

OCA accounting modules remain future candidates for separate evaluation.

## Why Native account.move remains the correct posting engine

The project already depends on Odoo's native `account` module through the agri accounting layer. That gives the system access to Odoo's core accounting objects without tying agri posting correctness to one third-party addon.

This remains the safest posting path because it allows the project to:

- keep the agri business workflow independent from any one third-party accounting kit;
- convert validated posting plans into real accounting moves;
- preserve clear idempotency from bridge event to posting plan to account move;
- use Cybrosys for accounting UI/reporting without delegating agri posting logic to it;
- demonstrate professional accounting architecture without pretending that statutory accounting automation is complete.

## What this milestone implements

This milestone adds the `agri_accounting_native_move` addon.

It provides:

- selected Native account.move engine evaluation data;
- a guarded formal account.move adapter profile;
- native account.move posting action on approved posting plans;
- safety checks for adapter state, selected engine, posting rule, journal, debit account, credit account, company alignment, positive amount, and duplicate moves;
- partner-aware accounting line creation where sale order or farmer partner context exists;
- automatic linking from posting plan to account.move;
- automatic linking from accounting bridge event to account.move;
- tests proving guarded default behavior, blocked posting, successful posting, and idempotency.

## What this milestone deliberately does not do

This milestone does not:

- make Cybrosys the agri posting adapter;
- install OCA accounting/reporting addons;
- create tax-specific invoice flows;
- enable automatic posting globally;
- bypass finance review;
- replace future statutory accounting review.

## Operational flow

The final bridge flow is now:

```text
Sale order / reconciled mobile payment
        -> agri.accounting.event
        -> agri.accounting.posting.plan
        -> selected native account.move posting adapter
        -> account.move
```

## Guardrails

A posting plan can only create a native account.move when all of the following are true:

1. The plan is in `ready_for_posting` state.
2. The plan has no existing account move.
3. The posting rule has complete debit, credit, and journal mapping.
4. The posting rule has `allow_auto_post` enabled.
5. The rule points to an adapter profile.
6. The adapter profile uses the `native_account_move` candidate.
7. The adapter profile is in `formal_account_move` mode.
8. The adapter profile state is `posting_ready`.
9. The target journal belongs to the plan company.
10. Debit and credit accounts are different.
11. The amount is greater than zero.

## Public technical explanation

The accounting architecture separates accounting-tool availability from posting authority. Cybrosys is installed in the local validation runtime as the Community accounting UI/reporting layer, but agri operational events still post through a guarded native `account.move` bridge. This keeps the core sales, mobile money, credit, and POS workflows deterministic while preserving access to richer accounting screens and reports.

## Validation commands

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons
./scripts/update_modules.sh
./scripts/test_modules.sh agri_accounting_native_move
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move
```

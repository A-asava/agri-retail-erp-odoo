# Milestone 10H - Selected Native account.move Accounting Engine

## Decision

The selected accounting engine for the current production-style portfolio baseline is the **Native account.move Bridge**.

Cybrosys Full Accounting Kit remains a valid candidate for future sandbox evaluation, and OCA accounting modules remain a strong community candidate, but neither should be installed into the main baseline until licensing, dependency, upgrade, security, and workflow tests pass in isolation.

## Why Native account.move is the correct next engine

The current project already depends on Odoo's native `account` module through the agri accounting layer. That gives the system access to Odoo's core accounting objects without adding an external accounting kit as a hard dependency.

This is the safest next step because it allows the project to:

- keep the agri business workflow independent from any one third-party accounting kit;
- convert validated posting plans into real accounting moves;
- preserve clear idempotency from bridge event to posting plan to account move;
- keep Cybrosys and OCA evaluation separate from production baseline stability;
- demonstrate professional accounting architecture without pretending that chart-of-accounts and statutory reporting are already complete.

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

- install Cybrosys Full Accounting Kit;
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

## Interview explanation

Use this answer:

> We evaluated Cybrosys, OCA, Enterprise Accounting, and a native account.move bridge. For the main baseline, I selected the native account.move bridge because it lets us convert our validated accounting events and posting plans into actual Odoo accounting moves without locking the project to an external kit too early. Cybrosys remains shortlisted for sandbox evaluation, but the production-style baseline now uses the native Odoo accounting engine with strict guardrails.

## Validation commands

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons
./scripts/update_modules.sh
./scripts/test_modules.sh agri_accounting_native_move
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move
```

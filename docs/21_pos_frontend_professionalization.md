# Milestone 11A - POS Frontend Professionalization

## Status

Planned implementation drop-in.

## Purpose

Milestone 11A professionalizes the Agri Retail POS frontend contract without changing the accounting bridge. The accounting baseline now has two separate layers: Cybrosys Full Accounting Kit is installed in the local validation runtime as the Community accounting UI/reporting layer, while agri operational posting remains guarded through the native account.move bridge. POS frontend work should now focus on the operator experience at the duka counter.

## Scope

This milestone improves the `agri_pos` frontend layer by adding a clearer OWL/QWeb-ready contract for:

* farmer context
* duka context
* agri input order summary
* cash, mobile money, credit, and mixed payment modes
* mobile money reference readiness
* credit readiness warnings
* input-line quantity and amount summary
* responsive POS-facing styling

## Updated frontend contract

The frontend JavaScript asset now exposes:

* `AGRI_POS_ORDER_FIELDS`
* `AGRI_POS_ORDER_MODES`
* `AGRI_POS_DEFAULT_CONTEXT`
* `normalizeAgriMobileReference()`
* `normalizeAgriOrderMode()`
* `getAgriOrderModeLabel()`
* `getAgriOrderModePolicy()`
* `buildAgriOrderContext()`
* `buildAgriOrderContextFromOrder()`
* `buildAgriOrderSummary()`
* `getAgriOrderWarnings()`
* `isAgriOrderContextComplete()`
* `serializeAgriOrderForBackend()`

These helpers keep the frontend payload aligned with the existing backend `_order_fields()` contract on `pos.order`.

## Updated templates

The frontend XML asset now defines:

* `agri_pos.FarmerOrderContextBadge`
* `agri_pos.OrderContextPanel`
* `agri_pos.OrderReadinessWarnings`
* `agri_pos.PaymentModeSelectorHint`

The templates are intentionally modular so they can be wired into actual POS screens incrementally without disturbing existing backend validation.

## Updated styling

A dedicated `agri_pos/static/src/scss/agri_pos_frontend.scss` asset adds responsive POS-facing presentation for:

* context badges
* summary panels
* readiness warnings
* payment-mode hints
* mobile/tablet layout behavior

## Non-goals

This milestone does not change:

* accounting rules
* account.move posting
* mobile money gateway provider behavior
* credit ledger logic
* inventory stock policy logic
* sale order confirmation logic

## Validation target

Expected validation after applying the drop-in:

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons/agri_pos
./scripts/update_modules.sh
./scripts/test_modules.sh agri_pos
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

## Definition of done

Milestone 11A is complete when:

1. `agri_pos` assets include JS, XML, and SCSS frontend contract files.
2. POS order context helper functions are tested by asset-contract tests.
3. Backend POS tests continue to pass.
4. Combined custom suite remains green.
5. No accounting or posting behavior is changed.

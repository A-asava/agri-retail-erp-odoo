# Accounting Engine Evaluation and Adapter Readiness

## Purpose

This document explains how the project evaluates formal accounting engines without weakening the already-tested agri retail workflow.

The system has operational sales, mobile payment reconciliation, credit ledger behavior, and accounting bridge events. The accounting risk is deciding how those bridge events become formal accounting entries and which external accounting tools should be allowed into the runtime.

The decision is not made by installing the first attractive accounting addon. Each candidate is evaluated through compatibility, licensing, security, workflow behavior, reporting, upgrade safety, and automated test results.

## Current decision after Milestone 10J

The current baseline separates two accounting concerns:

```text
Agri sales / payments / credit workflows
        -> agri_accounting bridge events
        -> agri_accounting_posting rules and plans
        -> agri_accounting_native_move guarded account.move adapter
        -> native Odoo account.move / account.move.line
```

Cybrosys Full Accounting Kit is now vendored, attributed, and installed in the local validation runtime as the Community accounting UI/reporting layer. It is available through `vendor_addons/cybrosys` and supported by the custom Odoo Docker image that installs `openpyxl`, `ofxparse`, and `qifparse`.

Vendor path note: Cybrosys is kept under `vendor_addons/cybrosys` and mounted separately at `/mnt/vendor-addons/cybrosys`. It must not live under `addons/vendor/cybrosys`, because a top-level `vendor` folder inside `/mnt/extra-addons` can interfere with Odoo/Bootstrap Sass imports such as `vendor/rfs` during backend asset compilation.

The agri posting adapter is still the native `account.move` bridge. First-party agri modules do not delegate sales, mobile payment, credit, or POS posting to Cybrosys-specific posting APIs. This keeps operational posting deterministic and testable while allowing the Odoo instance to use the Cybrosys accounting screens and reports.

OCA accounting modules and Odoo Enterprise Accounting remain future options for separate evaluation.

## Candidate engines

### 1. Odoo Enterprise Accounting

Strengths:

- Official Odoo route.
- Strongest fit for standard Odoo accounting workflows when licensing is available.
- Lower long-term integration risk if the client accepts Enterprise licensing.

Risks:

- Requires Enterprise licensing.
- May not be suitable when the project must remain Community Edition.

### 2. OCA accounting modules

Strengths:

- Community-oriented path.
- Can be evaluated module by module.
- Often better aligned with transparent open-source delivery.

Risks:

- Requires careful addon-path management.
- Requires version and dependency review.
- Must not be installed wholesale without testing.

### 3. Cybrosys Full Accounting Kit

Milestone 10J moved Cybrosys from a purely shortlisted candidate to a locally installed external accounting layer, while leaving it outside the agri posting path.

Confirmed role:

- Third-party accounting UI/reporting layer for Odoo Community.
- Vendored under `vendor_addons/cybrosys` with original attribution and LGPL-3 licensing intact.
- Supported by the local Docker image dependencies `openpyxl`, `ofxparse`, and `qifparse==0.5`.
- Installed together with `base_account_budget`, `base_accounting_kit`, and `account_check_printing`.

Boundary:

- Cybrosys is not the agri posting adapter.
- Agri events still flow through `agri.accounting.event`, `agri.accounting.posting.rule`, `agri.accounting.posting.plan`, and the native `account.move` adapter.
- Any future direct Cybrosys-specific integration must be done in a separate tested milestone.

### 4. Native account.move Bridge

Strengths:

- Uses native Odoo accounting models already available through the `account` dependency.
- Highest control over what gets posted and when.
- Good for a minimal portfolio-quality implementation.

Risks:

- Requires careful design of journals, accounts, taxes, reconciliation, and reversals.
- More custom code means more accounting responsibility.

Current role:

- Selected posting engine for first-party agri accounting events.
- Converts approved posting plans into native Odoo `account.move` records only when guardrails pass.
- Keeps formal posting explicit, idempotent, and finance-controlled.

## Evaluation checklist

A candidate cannot become part of the runtime story until these items are reviewed:

1. Installation result.
2. License result.
3. Security result.
4. Posting workflow result.
5. Reporting result.
6. Upgrade result.

A failed item blocks adoption. Unchecked items block adoption. When a candidate is installed for a limited role, the documentation and runtime data must state the role and boundary clearly.

## Adapter profile states

The adapter profile controls how close the system is to formal posting.

### Bridge only

Safe default. Accounting bridge events are created and reviewed, but no formal journal entries are posted.

### Dry run

Mode for simulated posting. Useful for testing generated move lines before posting real accounting entries.

### Formal account.move posting

Guarded mode. Should only be enabled after chart-of-accounts, journals, taxes, invoice policy, and tests pass.

### External engine adapter

Future mode for a third-party or Enterprise/OCA-driven accounting engine. This is deliberately separate from the current native `account.move` posting path.

## Milestone 10J outcome

Milestone 10J completed the Cybrosys runtime check:

- added Cybrosys modules under `vendor_addons/cybrosys`;
- added a reproducible local Odoo Docker image with `openpyxl`, `ofxparse`, and `qifparse==0.5`;
- installed `account_check_printing`, `base_account_budget`, and `base_accounting_kit`;
- confirmed the native accounting models remain available;
- ran the accounting bridge tests and wider custom suite successfully.

The outcome is precise: Cybrosys is part of the accounting runtime as a Community accounting kit, while the agri posting engine remains the native `account.move` bridge.

## Definition of done

This milestone is complete when:

- candidate engines are registered;
- Cybrosys runtime status is documented accurately;
- the native posting path remains explicit;
- adapter profiles preserve formal-posting guardrails;
- tests pass for candidates, adoption guardrails, and adapter state;
- README, PROJECT_STATUS, and milestone documentation are consistent.

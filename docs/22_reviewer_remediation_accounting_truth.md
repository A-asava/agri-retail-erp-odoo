# Reviewer Remediation - Accounting Truth Alignment

## Purpose

This document records the review-driven cleanup after Milestone 11A. The reviewer correctly identified that some documentation used outdated candidate-only wording for Cybrosys, while Milestone 10J had already installed Cybrosys Full Accounting Kit in the local validation runtime.

## Corrected architecture statement

The accurate architecture is:

```text
Cybrosys Full Accounting Kit
        -> installed Community accounting UI/reporting layer
        -> available through vendor_addons/cybrosys
        -> supported by Docker qifparse dependency

Agri accounting bridge
        -> agri.accounting.event
        -> agri.accounting.posting.rule
        -> agri.accounting.posting.plan
        -> agri_accounting_native_move
        -> native Odoo account.move / account.move.line
```

Cybrosys is therefore part of the accounting runtime, but it is not the agri posting adapter.

## What was remediated

The cleanup aligns:

- accounting-engine evaluation data;
- accounting documentation;
- native account.move selection documentation;
- POS frontend professionalization documentation;
- README and project status language;
- portfolio-case-study wording.

It also removes public-facing scripted interview language from committed documentation and replaces it with neutral technical explanation.

## Current status after remediation

- Cybrosys Full Accounting Kit is vendored, attributed, and installed.
- Cybrosys supports the Community accounting UI/reporting layer; deep reporting, security, and upgrade validation remain separate future checks.
- Native account.move remains the formal posting engine for agri events.
- OCA modules remain future candidates for separate evaluation.
- POS frontend work remains scoped to operator experience and does not change accounting posting behavior.

## Validation expectations

Run:

```bash
bash scripts/scaffold_check.sh
python3 -m compileall addons/agri_accounting_engine addons/agri_pos
./scripts/update_modules.sh
./scripts/test_modules.sh agri_accounting_engine,agri_pos
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

The milestone is complete when those commands pass and the branch is merged cleanly into `main`.


## Post-remediation asset path note

A later vendor path isolation fix moved Cybrosys from `addons/vendor/cybrosys` to `vendor_addons/cybrosys` and mounted it at `/mnt/vendor-addons/cybrosys`. This preserves the accounting evidence boundary while avoiding an Odoo backend asset compilation conflict where Bootstrap's `vendor/rfs` Sass import could be resolved against `/mnt/extra-addons/vendor/rfs`.

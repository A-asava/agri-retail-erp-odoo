# Accounting Engine Evaluation and Adapter Readiness

## Purpose

This document explains how the project will choose a formal accounting engine without weakening the already-tested agri retail workflow.

The system now has operational finance, mobile payment reconciliation, credit ledger behavior, and accounting bridge events. The next risk is deciding how those bridge events should become formal accounting entries.

The decision must not be made by simply installing the first attractive accounting addon. It must be evaluated through compatibility, licensing, security, workflow behavior, reporting, upgrade safety, and test results.

## Current decision

The project will keep this architecture:

```text
Agri sales / payments / credit workflows
        -> agri_accounting bridge events
        -> agri_accounting_engine evaluation and adapter profile
        -> selected accounting engine
```

This means Cybrosys Full Accounting Kit, OCA modules, Odoo Enterprise Accounting, and native `account.move` posting are all candidates. None is silently hard-wired into the business workflow before validation.

## Candidate engines

### 1. Odoo Enterprise Accounting

Strengths:

- Official Odoo route.
- Strongest fit for standard Odoo accounting workflows when licensing is available.
- Lower long-term integration risk if the client accepts Enterprise licensing.

Risks:

- Requires Enterprise licensing.
- May not be suitable when the project must remain Community Edition.

Use when:

- Client budget and licensing allow Enterprise.
- Production accounting correctness and support are the priority.

### 2. OCA accounting modules

Strengths:

- Community-oriented path.
- Can be evaluated module by module.
- Often better aligned with transparent open-source delivery.

Risks:

- Requires careful addon-path management.
- Requires version and dependency review.
- Must not be installed wholesale without testing.

Use when:

- The project should stay close to open-source/community practices.
- A curated set of modules provides the required reports or controls.

### 3. Cybrosys Full Accounting Kit

Strengths:

- Potentially attractive for Community Edition accounting coverage.
- May offer faster feature coverage for accounting screens and workflows.

Risks:

- Third-party dependency.
- Must pass licensing review.
- Must pass Odoo 18 compatibility tests in this Docker environment.
- Must be checked for overlap or conflict with existing `sale.order`, payment, credit, and account models.
- Must be tested for upgrade safety.

Use when:

- It installs cleanly in a separate branch.
- Its features match the project needs better than a minimal native bridge.
- Licensing and maintenance risk are acceptable.

### 4. Native account.move Bridge

Strengths:

- Uses native Odoo accounting models already available through the `account` dependency.
- Highest control over what gets posted and when.
- Good for a minimal portfolio-quality implementation.

Risks:

- Requires careful design of journals, accounts, taxes, reconciliation, and reversals.
- More custom code means more accounting responsibility.

Use when:

- We want a minimal, explicit, testable posting adapter.
- The scope is controlled: invoice candidates and reconciled mobile payments first.

## Evaluation checklist

A candidate cannot be adopted until all of these are checked:

1. Installation result.
2. License result.
3. Security result.
4. Posting workflow result.
5. Reporting result.
6. Upgrade result.

A failed item blocks shortlisting or adoption.

Unchecked items block adoption.

Only one engine can be adopted per company.

## Adapter profile states

The adapter profile controls how close the system is to formal posting.

### Bridge only

Safe default. Accounting bridge events are created and reviewed, but no formal journal entries are posted.

### Dry run

Future mode for simulated posting. Useful for testing generated move lines before posting real accounting entries.

### Formal account.move posting

Future mode. Should only be enabled after chart-of-accounts, journals, taxes, invoice policy, and tests pass.

### External engine adapter

Future mode for a third-party or Enterprise/OCA-driven accounting engine.

## Why Cybrosys is not installed automatically

Cybrosys Full Accounting Kit may be useful, especially for a Community Edition accounting path. But adding it blindly would weaken engineering discipline.

The correct approach is:

1. Keep Cybrosys in the candidate registry.
2. Shortlist it for sandbox evaluation.
3. Create a separate branch.
4. Add the external addon path.
5. Install it in the Docker/Odoo environment.
6. Run module update.
7. Run the full custom suite.
8. Test sale, payment, credit, reporting, and security behavior.
9. Review licensing.
10. Adopt it only if the evaluation passes.

This lets us say in an interview:

> Cybrosys is a serious candidate, but I did not hard-wire the project to it. I built an accounting engine evaluation layer so the project can compare Enterprise Accounting, OCA modules, Cybrosys, or a native account.move bridge using objective install, licensing, security, reporting, and workflow tests.

## Next implementation milestone

After this evaluation layer, the next accounting implementation should be one of these:

### Option A: Cybrosys sandbox branch

- Add Cybrosys addon outside the main project baseline.
- Configure external addons path.
- Install in a branch.
- Validate with full suite.
- Record evaluation results.

### Option B: Native account.move dry-run adapter

- Add generated move-line preview records.
- Keep posting disabled.
- Validate debit/credit logic before creating real moves.

### Option C: OCA accounting module evaluation

- Add selected OCA modules in a separate addons path.
- Validate install and reporting workflows.

## Definition of done

This milestone is complete when:

- Candidate engines are registered.
- Cybrosys is shortlisted but not hard-wired.
- Evaluation matrix exists.
- Adapter profile exists.
- Bridge-only mode remains the safe default.
- Tests pass for candidates, adoption guardrails, and adapter state.
- README, PROJECT_STATUS, and Milestone 10 documentation are updated.

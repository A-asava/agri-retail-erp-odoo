# Testing Strategy

## Testing philosophy

Tests are not decoration. They are the execution map for fast logic, debugging, and professional delivery.

Each module must include tests that prove:

* It installs.
* Its core records can be created.
* Its constraints reject invalid data.
* Its business methods behave predictably.
* Its integration with upstream Odoo models does not break basic workflows.

## Odoo test structure

Each addon must include this structure:

```
module_name/
  tests/
    __init__.py
    test_module_core.py
```

The test file must be imported from `tests/__init__.py`, otherwise Odoo will not run it.

## Test layers

### 1. Smoke tests

Purpose: confirm model creation and minimal valid data.

Examples:

* Create region.
* Create duka.
* Create field agent.
* Create farmer.

### 2. Constraint tests

Purpose: confirm bad data is rejected.

Examples:

* Duplicate farmer code rejected.
* Negative payment amount rejected.
* Credit ledger cannot have both debit and credit negative.
* Mobile payment reference must be unique per provider.

### 3. Workflow tests

Purpose: confirm business transitions.

Examples:

* Farmer order moves from draft to confirmed.
* Pickup status changes from awaiting pickup to collected.
* Credit ledger status changes to overdue when due date passes.

### 4. Integration tests

Purpose: confirm custom models work with Odoo standard models.

Examples:

* Sale order can link to farmer and duka.
* POS order can link to farmer.
* Stock policy can link to product and duka.
* Payment record can link to sale order and partner.

### 5. End-to-end acceptance tests

Purpose: confirm that the full business flow works across modules.

The acceptance test covers:

* region creation
* duka creation
* farmer registration
* input product creation
* stock policy setup
* stock observation
* credit sale confirmation
* credit ledger creation
* mobile payment confirmation
* payment reconciliation
* POS inventory availability check
* operational snapshot metric verification

## Local test commands

Update all custom modules:

```
./scripts/update_modules.sh
```

Run one module test suite:

```
./scripts/test_modules.sh agri_reports
```

Run the full custom suite:

```
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access
```

Internally, the test script runs Odoo with:

```
--test-enable --stop-after-init
```

## Continuous integration

GitHub Actions validates the project in three layers:

1. Scaffold check.
2. Python syntax compilation.
3. Docker-backed Odoo module update and full custom test execution.

The Odoo CI job runs the same command used locally:

```
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access
```

The CI workflow also runs:

```
./scripts/init_db.sh
./scripts/update_modules.sh
```

This means CI validates real Odoo module loading and behavior, not only file structure or Python syntax.

Odoo logs are uploaded as CI artifacts so failed module updates or test failures can be inspected after a run.

## Debugging failed tests

1. Run the smallest module first.
2. Check imports.
3. Check manifest data file order.
4. Check access CSV model external IDs.
5. Check constraint exception type.
6. Re-run with `--log-level=test`.
7. Add a targeted test before patching uncertain logic.
8. Inspect the generated log under `logs/`.
9. In CI, download the uploaded Odoo log artifact.

## Test data policy

* Demo data is for UI walkthroughs.
* Test data is for deterministic assertions.
* Never rely on demo data inside tests unless explicitly testing demo data installation.
* Cross-module acceptance tests may create realistic business records, but should still create their own data deterministically.

## Definition of test-complete per module

A module is test-complete when:

* Smoke tests pass.
* At least one negative/constraint test exists.
* At least one business method test exists if the module has business methods.
* Integration points with upstream Odoo models are covered.
* The module can pass in isolation through `./scripts/test_modules.sh <module_name>`.
* The full custom suite can pass after the module is changed.
* The test run is documented in `PROJECT_STATUS.md`.



## Milestone 10E demo access tests

The custom suite now includes `agri_demo_access`. Targeted tests validate the demo login profile registry, group mapping, admin group inheritance, and controlled local user provisioning.

Run:

    ./scripts/test_modules.sh agri_demo_access
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access

## Milestone 10F testing update

Accounting engine selection is now tested through `agri_accounting_engine`.

Targeted validation:

    ./scripts/check_cybrosys_runtime.sh
    ./scripts/test_modules.sh agri_accounting_engine

Full custom suite:

    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine

Required coverage:

- Accounting engine candidate records exist.
- Cybrosys Python dependencies are importable inside the local Odoo image.
- Cybrosys runtime modules are installed in the Odoo module registry.
- Cybrosys is installed in the local validation runtime as a Community accounting UI/reporting layer, but it is not a first-party agri dependency or posting adapter.
- Candidates with failed checks cannot be shortlisted or adopted.
- Candidates with unchecked items cannot be adopted.
- Only evaluated candidates can become adapter candidates for formal posting.
- Bridge-only adapter profile remains the safe default.

## Milestone 10G posting-readiness tests

`agri_accounting_posting` adds tests for the accounting posting-readiness layer:

- demo posting rules are installed but blocked until mapped;
- bridge events can generate posting plans;
- posting-plan creation is idempotent;
- auto-posting cannot be enabled without complete mappings;
- no `account.move` is created by this milestone.

## Milestone 10H Native Move Posting Tests

The `agri_accounting_native_move` addon must be validated on its own and inside the full custom suite.

Required commands:

```bash
./scripts/test_modules.sh agri_accounting_native_move
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

The tests must prove that native posting is guarded by default, blocked when mappings are incomplete, creates a posted `account.move` only when the adapter and rule are ready, and does not create duplicate moves.

## Milestone 10I Accounting Model Setup Tests

Milestone 10I adds `agri_accounting_model_setup` to prove that the accounting bridge is bound to native Odoo accounting models before POS frontend work begins.

Targeted validation:

```bash
./scripts/test_modules.sh agri_accounting_model_setup
```

Full validation:

```bash
./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup
```

The tests verify native model availability, demo account/journal setup, bridge configuration synchronization, posting-rule mapping, dry-run posting readiness, and formal posting guardrails.

# Testing Strategy

## Testing philosophy

Tests are not decoration. They are the execution map for fast logic, debugging, and professional delivery.

Each module must include tests that prove:

- It installs.
- Its core records can be created.
- Its constraints reject invalid data.
- Its business methods behave predictably.
- Its integration with upstream Odoo models does not break basic workflows.

## Odoo test structure

Each addon must include:

```text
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

- Create region.
- Create duka.
- Create field agent.
- Create farmer.

### 2. Constraint tests

Purpose: confirm bad data is rejected.

Examples:

- Duplicate farmer code rejected.
- Negative payment amount rejected.
- Credit ledger cannot have both debit and credit negative.
- Mobile payment reference must be unique per provider.

### 3. Workflow tests

Purpose: confirm business transitions.

Examples:

- Farmer order moves from draft to confirmed.
- Pickup status changes from awaiting pickup to collected.
- Credit ledger status changes to overdue when due date passes.

### 4. Integration tests

Purpose: confirm custom models work with Odoo standard models.

Examples:

- Sale order can link to farmer and duka.
- POS order can link to farmer.
- Stock policy can link to product and duka.
- Payment record can link to sale order and partner.

## Test command

```bash
./scripts/test_modules.sh
```

Internally, this runs Odoo with:

```bash
--test-enable --stop-after-init
```

## Debugging failed tests

1. Run the smallest module first.
2. Check imports.
3. Check manifest data file order.
4. Check access CSV model external IDs.
5. Check constraint exception type.
6. Re-run with `--log-level=test`.
7. Add a targeted test before patching uncertain logic.

## Test data policy

- Demo data is for UI walkthroughs.
- Test data is for deterministic assertions.
- Never rely on demo data inside tests unless explicitly testing demo data installation.

## Definition of test-complete per module

A module is test-complete when:

- Smoke tests pass.
- At least one negative/constraint test exists.
- At least one business method test exists if the module has business methods.
- The test run is documented in `PROJECT_STATUS.md`.

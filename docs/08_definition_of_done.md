# Definition of Done

## Project-level done

The project is not considered complete until:

- Docker setup runs from a clean checkout.
- All custom modules install in dependency order.
- All custom modules update without errors.
- Automated tests pass.
- Demo data loads.
- A reviewer can complete the demo script.
- README is accurate.
- Architecture docs match the actual source.
- Screenshots are captured and stored under `docs/screenshots/`.
- Portfolio case study is written.

## Module-level done

A module is done when:

- It has a valid manifest.
- It has clean imports.
- It has model access rules.
- It has useful views/actions/menus where applicable.
- It has constraints for core business invariants.
- It has tests for creation and negative cases.
- It does not duplicate Odoo standard functionality unnecessarily.
- It has demo data if demo flow needs it.

## Review checklist

- Does this module solve a real domain problem?
- Is it integrated with Odoo standard modules where appropriate?
- Is the naming clear?
- Are dependencies minimal?
- Are tests meaningful?
- Can it be explained in an interview?

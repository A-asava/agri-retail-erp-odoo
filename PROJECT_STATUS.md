# Project Status

## Current phase

Milestone 0: repository scaffold and implementation plan.

## Current decision

We are starting with a custom Odoo addon suite and the official Odoo Docker image. We are not vendoring the whole Odoo Community source tree into the portfolio repository.

## Reason

The project must show professional Odoo module development, not a copied framework tree. Keeping custom addons isolated makes the work reviewable, installable, testable, and suitable for a technical interview or portfolio walk-through.

## Next coding target

1. Make `agri_core` install cleanly.
2. Add transaction tests for farmer, duka, and field-agent constraints.
3. Add demo data.
4. Add views and menus.
5. Confirm install/update cycle through Docker.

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

## Checkpoint 1 - Bootstrap Baseline Complete

Date: 2026-06-16

Status: Complete

Environment:
- Project path: /Users/macbookpro2019/projects/agri-retail-erp-odoo
- Odoo version: 18.0 Docker image
- PostgreSQL version: 15 Docker image
- Database: agri_retail_erp
- Odoo URL: http://localhost:8069
- PostgreSQL host port: 6434
- Odoo host port: 8069

Validation:
- Scaffold check passed.
- Docker images pulled successfully.
- PostgreSQL container is healthy.
- Odoo container is running.
- Database initialization completed.
- Custom module update completed.
- Test harness restricted to custom addon test tags.
- Individual module tests passed:
  - agri_core
  - agri_inventory
  - agri_sales
  - agri_payments
  - agri_pos
  - agri_reports
- Combined custom suite passed:
  - agri_core, agri_inventory, agri_sales, agri_payments, agri_pos, agri_reports

Known non-blocking warning:
- Odoo logs show: "Warn: Can't find .pfb for face 'Courier'".
- This is recorded for later PDF/reporting hardening and is not blocking module installation or test execution.

Git:
- Initial baseline commit created after passing tests.

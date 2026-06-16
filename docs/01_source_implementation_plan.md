# Source Implementation Plan

## Repository strategy

Use the official Odoo Docker image as the runtime and keep only custom addons in this repository.

### Why not pull all Odoo Community modules first?

Pulling the full Odoo source tree into the project at the beginning creates noise. It makes the repository harder to review and hides the custom engineering work. The professional approach is:

1. Run Odoo through Docker.
2. Mount custom addons into `/mnt/extra-addons`.
3. Depend on standard Odoo modules through `__manifest__.py`.
4. Clone Odoo Community source separately only when source diving or debugging internals is necessary.

## Module boundaries

### agri_core

Responsible for business identity and operating geography.

Models:

- `agri.region`
- `agri.farmer.group`
- `agri.duka`
- `agri.field.agent`
- `agri.farmer`

Primary integrations:

- `res.partner`
- `mail.thread`
- `mail.activity.mixin`

### agri_inventory

Responsible for shop inventory posture and stock controls.

Models:

- `agri.stock.policy`
- `agri.duka.stock.observation`

Primary integrations:

- `product.product`
- `stock.location`
- `stock.quant`
- `purchase.order`

### agri_sales

Responsible for farmer sales channels and Odoo Sales extension.

Models/extensions:

- `sale.order` extension with farmer, duka, field-agent, channel, order mode, pickup/delivery status.
- `sale.order.line` extension for subsidized or bundled input metadata.

Primary integrations:

- `sale.order`
- `account.move`
- `stock.picking`

### agri_payments

Responsible for mobile payment references, credit ledger, repayment status, and accounting-ready payment evidence.

Models:

- `agri.mobile.payment`
- `agri.credit.ledger`

Primary integrations:

- `account.payment`
- `account.move`
- `sale.order`
- `res.partner`

### agri_pos

Responsible for POS configuration and farmer-linked POS transactions.

Models/extensions:

- `pos.config` extension with duka relationship.
- `pos.order` extension with farmer and mobile payment reference.

Primary integrations:

- `point_of_sale`
- `pos.order`
- `pos.payment`

### agri_reports

Responsible for menus, reporting actions, pivots, dashboards, and QWeb reports.

Reports:

- Farmer purchase history.
- Duka stock posture.
- Daily collections.
- Overdue credit report.
- Pickup/delivery report.

## Implementation order

1. `agri_core` installable models, access, menus, views, tests.
2. `agri_inventory` stock policy and duka inventory observation.
3. `agri_sales` sale order extension and farmer order workflow.
4. `agri_payments` mobile money reference and credit ledger.
5. `agri_pos` POS linkage to duka and farmer.
6. `agri_reports` operational reporting and QWeb outputs.
7. Demo data and walkthrough script.
8. CI and repeatable test command.

## Coding standards

- Use descriptive model names and field help text.
- Keep business rules in model methods, not in XML.
- Add constraints for unique codes, valid amounts, and valid workflow transitions.
- Use tracked fields only where audit value exists.
- Prefer extending standard Odoo models over duplicating core Sales, Inventory, Accounting, or POS functionality.
- Keep access files aligned with real roles.
- Every non-trivial method must have a corresponding test.

## Definition of source-complete per module

A module is source-complete only when:

- Manifest is valid.
- Dependencies are minimal and justified.
- Models import correctly.
- Security access file exists.
- At least one menu/action/view exists where appropriate.
- Demo data is safe and realistic.
- Tests install and run.
- Module can be installed, updated, and uninstalled without orphaned errors.

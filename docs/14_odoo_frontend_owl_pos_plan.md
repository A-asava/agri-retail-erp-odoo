# Odoo Frontend, OWL, and POS Professionalization Plan

## Purpose

This document defines the frontend hardening path for the Agri Retail ERP project.

The project already has useful Odoo backend UI through XML views, menus, forms, lists, search filters, action windows, statusbars, and reporting drill-downs. Milestone 9A also replaced POS placeholder static assets with frontend contract helpers and a QWeb/OWL-ready context badge template.

The next step is full persona-focused frontend and POS professionalization.

## Current frontend state

### Backend UI already implemented

The project already uses Odoo backend UI patterns:

- Form views.
- List views.
- Search views.
- Filters.
- Group-by options.
- Header buttons.
- Status fields.
- Menus.
- Window actions.
- Reporting drill-downs.

This is real Odoo frontend work, even though it is XML-driven rather than custom JavaScript-heavy OWL work.

### POS frontend state

Current POS frontend assets:

- `agri_pos/static/src/js/agri_pos_frontend.js`
- `agri_pos/static/src/xml/agri_pos_frontend.xml`

Current role:

- Define frontend contract helpers.
- Provide a QWeb/OWL-ready agri POS context badge template.
- Prove assets are real and no longer placeholders.

Current limitation:

- The project does not yet have a full custom cashier POS workflow.
- The frontend does not yet load all required agri context into POS screens.
- Farmer/duka/mobile/credit warnings are not yet a full cashier-facing UX.

## Why frontend work came later

The project intentionally prioritized backend correctness first.

Reason:

- POS frontend is only useful if backend stock, farmer, credit, payment, and duka rules are reliable.
- A polished frontend over unstable business logic creates false confidence.
- Backend tests now provide a stable foundation for stronger frontend work.

Public technical explanation:

The project did not start with heavy OWL customization because the business domain needed to be correct first. Odoo XML views gave the project functional UI coverage while the models, constraints, workflows, reporting, and tests were hardened. The next milestone builds a stronger OWL/POS experience on top of the validated backend.

## Frontend goals

### 1. Role-specific backend workspaces

Target workspaces:

- Field Agent Workspace.
- Duka Manager Workspace.
- Inventory Workspace.
- Finance Workspace.
- POS Cashier Workspace.
- Operations Dashboard.
- Administrator Configuration Workspace.

### 2. POS cashier workflow

Target cashier flow:

1. Open POS session.
2. Confirm duka context.
3. Select farmer or anonymous cash customer.
4. Select agri input products.
5. See stock warning before payment.
6. Select payment mode: cash, mobile, credit, mixed.
7. Capture mobile reference if required.
8. See credit-blocked warning if farmer is blocked.
9. Confirm order only if backend rules pass.
10. Store agri context on POS order and lines.

### 3. Frontend clarity

The POS UI should make these visible:

- Duka name.
- Farmer name.
- Farmer credit status.
- Payment mode.
- Mobile reference.
- Agri input line count.
- Agri input total amount.
- Stock warning.
- Credit warning.

## Proposed OWL/POS components

### Agri POS Context Badge

Purpose:

- Display selected farmer, duka, and payment mode.

Data:

- Farmer display name.
- Duka display name.
- Payment mode.
- Mobile reference.

### Farmer Selector

Purpose:

- Search/select farmer from POS screen.

Behavior:

- Search by farmer code/name/phone where available.
- Display farmer credit status.
- Warn if blocked.

### Duka Context Guard

Purpose:

- Ensure POS orders with agri input lines have a duka.

Behavior:

- Show current duka.
- Block agri input sale if no duka is configured.

### Mobile Reference Capture

Purpose:

- Capture mobile reference for mobile-money and mixed orders.

Behavior:

- Normalize reference.
- Warn if missing.
- Send reference to backend.

### Stock Warning Widget

Purpose:

- Warn cashier when stock is missing, stockout, or insufficient.

Behavior:

- Load latest stock observation where practical.
- Display warning before order validation.
- Backend remains final authority.

### Credit Warning Widget

Purpose:

- Warn cashier when farmer is credit-blocked.

Behavior:

- Display credit status.
- Block credit/mixed mode for blocked farmers.
- Backend remains final authority.

## Technical implementation approach

### Phase 14A: Frontend data contract

Deliverables:

- Define exactly which fields must be loaded in POS.
- Add backend helpers if necessary.
- Add frontend tests for required contract names.

### Phase 14B: POS model loading

Deliverables:

- Load farmer and duka context into POS where needed.
- Load agri input product metadata.
- Load payment mode requirements.

### Phase 14C: Context badge component

Deliverables:

- Render farmer/duka/payment context.
- Add QWeb/OWL template.
- Add JS component registration.

### Phase 14D: Mobile reference input

Deliverables:

- Add input widget.
- Normalize reference.
- Validate required reference for mobile/mixed modes.

### Phase 14E: Stock and credit warnings

Deliverables:

- Display warning states.
- Keep backend validation as source of truth.
- Add tests for backend/frontend contract.

### Phase 14F: Role workspace dashboards

Deliverables:

- Add backend dashboard actions.
- Add role-specific menus.
- Add optional OWL dashboard cards later.

## Testing strategy

Frontend work should be tested at several levels:

- Asset registration tests.
- Static contract tests.
- Backend POS order tests.
- Backend POS line tests.
- Payment-mode validation tests.
- Stock validation tests.
- Manual UI walkthrough documentation.

Because full browser-level Odoo POS testing can be heavy, the immediate test focus should be:

- Backend rule correctness.
- Asset existence.
- Contract naming.
- Data propagation into POS order records.

## Definition of done

This frontend milestone is complete when:

- POS cashier can clearly see duka and farmer context.
- Mobile reference can be captured from the POS workflow.
- Credit and stock warnings are visible before order confirmation.
- Backend validation still protects final correctness.
- Frontend assets are registered in the POS bundle.
- Tests prove the frontend/backend contract.
- Demo script includes a POS cashier walkthrough.

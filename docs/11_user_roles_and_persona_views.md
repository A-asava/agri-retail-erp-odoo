# User Roles and Persona-Specific Views

## Purpose

This document defines the user and view strategy for turning the Agri Retail ERP backend into a role-aware operational system.

The project now has security groups, model access controls, backend views, a workspace persona registry, and persona-specific menus through the `agri_workspaces` addon.

## Important distinction

There are two kinds of users in the project:

1. Business actors.
2. Odoo login users.

Business actors already exist in the domain:

- Farmers.
- Farmer groups.
- Field agents.
- Dukas.
- Regions.
- Sales orders.
- POS orders.
- Finance/payment records.
- Stock observations.

Odoo login users are supported through security groups and scoped workspace actions, but the project still intentionally avoids auto-creating demo login users in XML. Earlier work exposed that this Odoo database can contain accounting-related `res.partner` schema constraints. Because Odoo users create or link partners, demo login users should be added only after the partner/accounting schema is stabilized.

## Implemented in Milestone 10A

Milestone 10A adds the `agri_workspaces` addon.

Implemented deliverables:

- Workspace persona registry model: `agri.workspace.persona`.
- Eight registered personas.
- New operational security groups:
  - Agri Inventory Officer.
  - Agri Finance Officer.
  - Agri POS Cashier.
  - Agri Reporting User.
- Field Agent Workspace.
- Duka Manager Workspace.
- Inventory Officer Workspace.
- Finance Workspace.
- Reporting Workspace.
- Workspace Administration menu.
- Scoped actions using the logged-in user where safe:
  - My Farmers.
  - My Farmer Groups.
  - My Dukas.
  - My Duka Farmers.
  - My Duka Stock Policies.
  - My Duka Stock Observations.
  - My Duka Sales.
  - My Duka POS Orders.
- Exception-focused operational queues:
  - Stockouts.
  - Reorder Signals.
  - Payments to Reconcile.
  - Open Credit Balances.
- Tests confirming personas, groups, actions, and scoped domains are installed.

## Implemented personas

| Persona | Primary group | Workspace coverage |
|---|---|---|
| Agri Administrator | Agri Administrator | Workspace administration and full Agri Retail ERP access |
| Operations Manager | Agri Operations Manager | Reports, drill-downs, and cross-module oversight |
| Duka Manager | Agri Duka Manager | My dukas, farmers, stock, sales, and POS records |
| Field Agent | Agri Field Agent | My farmers, my farmer groups, and stock count entry |
| Inventory Officer | Agri Inventory Officer | Stock policies, observations, stockouts, reorder signals, and catalog |
| Finance Officer | Agri Finance Officer | Mobile payments, reconciliation, credit ledger, and open balances |
| POS Cashier | Agri POS Cashier | Agri POS role marker for cashier-facing POS hardening |
| Reporting User | Agri Reporting User | Read-focused operational snapshots and monitoring |

## Target user roles

### 1. Agri Administrator

Purpose:

- Configure the system.
- Manage master data.
- Assign users and roles.
- Access all records.

Implemented views:

- Workspace Administration.
- Workspace Personas.
- Existing core, inventory, sales, payments, POS, and reporting menus through administrative access.

### 2. Operations Manager

Purpose:

- Oversee field operations across regions and dukas.
- Monitor sales, inventory, payments, and credit health.

Implemented views:

- Existing operational reports.
- Reporting Workspace.
- Operational Snapshots.
- Farmer Register.
- Credit Ledger.

### 3. Duka Manager

Purpose:

- Manage one or more dukas.
- Monitor local stock, sales, POS orders, and pickup/delivery status.

Implemented views:

- Duka Manager Workspace.
- My Dukas.
- My Duka Farmers.
- Stock Policies.
- Stock Observations.
- Duka Sales.
- POS Orders.

Scoped actions use the current logged-in user through `manager_user_id` on the duka.

### 4. Field Agent

Purpose:

- Register farmers and support field sales workflows.

Implemented views:

- Field Agent Workspace.
- My Farmers.
- My Farmer Groups.
- Record Stock Counts.

Scoped actions use the current logged-in user through `field_agent_id.user_id`.

### 5. Inventory Officer

Purpose:

- Manage input catalog, stock policies, and observations.

Implemented views:

- Inventory Officer Workspace.
- Stock Policies.
- Stock Observations.
- Stockouts.
- Reorder Signals.
- Input Catalog.

### 6. Finance Officer

Purpose:

- Manage payments, reconciliation, and credit records.

Implemented views:

- Finance Workspace.
- Mobile Payments.
- Payments to Reconcile.
- Credit Ledger.
- Open Credit Balances.

### 7. POS Cashier

Purpose:

- Process shop transactions at the duka.

Current implementation:

- Security group marker added.
- Persona registry entry added.
- POS backend and frontend contract assets already exist from Milestone 9A.

Remaining work:

- Add standard Odoo POS user permission mapping during actual user creation.
- Build deeper OWL/POS cashier interface in the POS frontend milestone.

### 8. Reporting User

Purpose:

- Review operational reports without full write access.

Implemented views:

- Reporting Workspace.
- Operational Snapshots.
- Farmer Register.
- Credit Ledger.

Reporting users receive read-focused report access.

## Proposed demo login users

The following demo users should be added after partner/accounting schema stabilization:

| Login | Role | Scope |
|---|---|---|
| admin.agri@example.com | Agri Administrator | All records |
| operations.western@example.com | Operations Manager | Western operations |
| duka.kakamega@example.com | Duka Manager | Kakamega Demo Duka |
| duka.bungoma@example.com | Duka Manager | Bungoma Demo Duka |
| agent.kakamega@example.com | Field Agent | Kakamega Territory |
| inventory.agri@example.com | Inventory Officer | Inventory records |
| finance.agri@example.com | Finance Officer | Payments and credit |
| cashier.kakamega@example.com | POS Cashier | Kakamega Demo Duka |
| reports.agri@example.com | Reporting User | Read-only reporting |

These login users are deliberately not created yet because `res.users` creation may create or require `res.partner` records. That should be handled after the accounting/partner schema is reviewed.

## Required security hardening still remaining

### Record rules

The current milestone adds scoped action domains, not strict global record rules.

Future rules:

- Field agents can only see farmers assigned to themselves or their region.
- Duka managers can only see records linked to their assigned duka.
- Finance officers can see payment and credit records, with optional regional scoping.
- Operations managers can see region-level records.
- Administrators can see all records.

Record rules should be added carefully after real login users are created and tested, because overly aggressive rules can break reports, integrations, and Odoo internal workflows.

## Acceptance criteria for Milestone 10A

Milestone 10A is complete when:

- `agri_workspaces` installs.
- Workspace persona records exist.
- Role-specific groups exist.
- Workspace menus and actions load.
- Scoped domains reference the current logged-in user where appropriate.
- Inventory, finance, and reporting groups have the minimum required model access.
- The full custom test suite includes `agri_workspaces` and passes.

## Next milestone

The next logical milestone is one of:

1. Real demo login users after partner/accounting schema review.
2. Accounting integration foundation.
3. Mobile money provider abstraction.
4. POS/OWL cashier frontend professionalization.


## Milestone 10E update - demo access profiles

The proposed demo users have now been implemented as `agri.demo.user.profile` records in the `agri_demo_access` addon.

The system still avoids automatic XML-created `res.users` records. Instead, administrators can create or update local demo users through a controlled ORM action from Workspace Administration. This preserves safety around partner/accounting schema constraints while allowing real local login accounts to be prepared for demos.

The profile matrix now covers administrator, operations, duka manager, field agent, inventory, finance, POS cashier, and reporting personas. Scoped profiles can link users to demo dukas or field-agent records so the existing workspace domains become meaningful under real logins.

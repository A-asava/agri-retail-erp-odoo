# User Roles and Persona-Specific Views Plan

## Purpose

This document defines the user and view strategy for turning the current Agri Retail ERP backend into a role-aware operational system.

The project currently has security groups, model access controls, and functional backend views. The next step is to create a polished set of demo users, record rules, role-specific menus, and persona-focused workflows.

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

Odoo login users need further hardening:

- Demo users need to be created.
- Users need to be assigned to security groups.
- Users need scoped access to records.
- Users need role-specific menus and views.

## Target user roles

### 1. Agri Administrator

Purpose:

- Configure the system.
- Manage master data.
- Assign users and roles.
- Access all records.

Typical actions:

- Create regions.
- Create dukas.
- Create field agents.
- Configure input categories and products.
- Configure security groups.
- Review all reports.

Required views:

- Full configuration menus.
- Region and duka management.
- User setup guide.
- Product synchronization status views.
- Global operational snapshots.

### 2. Operations Manager

Purpose:

- Oversee field operations across regions and dukas.
- Monitor sales, inventory, payments, and credit health.

Typical actions:

- Review operational snapshots.
- Drill down into stockouts and overdue credit.
- Review duka performance.
- Monitor field-agent activity.

Required views:

- Operations dashboard.
- Operational snapshots.
- Stockout and reorder-signal views.
- Credit-health views.
- Duka and region filters.

### 3. Duka Manager

Purpose:

- Manage one or more dukas.
- Monitor local stock, sales, POS orders, and pickup/delivery status.

Typical actions:

- Review duka stock policies.
- Record or review stock observations.
- Confirm local sale readiness.
- Review local POS orders.
- Review duka payment and credit status.

Required views:

- My Duka dashboard.
- My stock policies.
- My stock observations.
- My sale orders.
- My POS orders.
- My reorder alerts.

### 4. Field Agent

Purpose:

- Register farmers and support field sales workflows.

Typical actions:

- Register farmers.
- Assign farmers to groups.
- Capture farmer status and credit status.
- Support farmer orders.
- Review farmer purchase history.

Required views:

- My farmers.
- New farmer form.
- Farmer group list.
- Farmer order history.
- Field-agent activity list.

### 5. Inventory Officer

Purpose:

- Manage input catalog, stock policies, and observations.

Typical actions:

- Maintain input categories.
- Maintain input products.
- Review product sync status.
- Configure stock thresholds.
- Record observations.
- Investigate low stock or stockout.

Required views:

- Input catalog.
- Product sync readiness filters.
- Stock policies.
- Stock observations.
- Low stock and stockout action views.

### 6. Finance Officer

Purpose:

- Manage payments, reconciliation, and credit records.

Typical actions:

- Confirm mobile payment references.
- Reconcile payments.
- Reject invalid payments.
- Review credit ledger balances.
- Review overdue or partially paid credit.

Required views:

- Mobile payments dashboard.
- Draft payments.
- Confirmed payments.
- Reconciled payments.
- Rejected payments.
- Credit ledger.
- Overdue credit.

### 7. POS Cashier

Purpose:

- Process shop transactions at the duka.

Typical actions:

- Start POS session.
- Select duka context.
- Select or capture farmer context.
- Add agri input products.
- Capture mobile reference.
- Process cash, mobile, credit, or mixed sale.

Required views:

- POS screen with agri context.
- Farmer badge.
- Duka badge.
- Mobile reference input.
- Stock warning display.
- Credit warning display.

### 8. Reporting User

Purpose:

- Review operational reports without full write access.

Typical actions:

- Open dashboards.
- Review snapshots.
- Use drill-downs where permitted.
- Export reports where permitted.

Required views:

- Operational snapshot read-only views.
- Duka and region filters.
- Farmer, stock, sales, POS, payment, and credit metrics.

## Proposed demo users

The following demo users should be added in a future data file only for demo/dev environments:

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

## Required security hardening

### Access controls

Current model access should be reviewed for:

- Read access.
- Create access.
- Write access.
- Delete access.

Delete access should be limited. Operational systems should prefer archiving or state transitions over deletion.

### Record rules

Record rules should be added after demo users are stable.

Target rules:

- Field agents can see farmers assigned to their region or themselves.
- Duka managers can see records linked to their duka.
- Finance officers can see payment and credit records, with optional regional scoping.
- Operations managers can see region-level records.
- Administrators can see all records.
- Reporting users can read reports but not modify operational records.

### View visibility

Menu visibility should align with role groups:

- Field agents should not see accounting configuration.
- Cashiers should not see global reporting configuration.
- Finance officers should not manage stock thresholds unless granted inventory rights.
- Duka managers should see local stock and sales, not every duka by default.

## Role-specific workspace plan

### Phase 1: Backend role menus

Add role-friendly menu groups:

- My Field Work.
- My Duka.
- Inventory Control.
- Payments and Credit.
- POS Operations.
- Operations Reporting.
- Configuration.

### Phase 2: Search defaults and action domains

Create actions with default domains:

- My duka stock policies.
- My duka stock observations.
- My farmers.
- My unpaid orders.
- My unreconciled payments.
- My overdue credit.

### Phase 3: Dashboards

Add dashboard-style action windows:

- Duka manager dashboard.
- Finance dashboard.
- Inventory dashboard.
- Operations dashboard.

### Phase 4: Tests

Add tests for:

- Group membership.
- Read/write permissions.
- Record-rule isolation.
- Menu/action availability.
- User-specific domains.

## Acceptance criteria

This milestone is complete when:

- Demo users can be loaded safely.
- Each role has a clear menu path.
- Record access is scoped correctly.
- Each user can perform their expected workflow.
- Tests prove that restricted users cannot access records outside their scope.
- Documentation explains the intended user experience.

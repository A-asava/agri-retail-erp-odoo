# Demo Access and Login Matrix

## Purpose

This document explains how the project handles demo users after the persona workspace milestone.

The system now has role groups, persona workspaces, scoped actions, and a dedicated demo access module. The next step is not to silently seed real users into every environment. Instead, the system registers safe demo user profiles and lets an administrator create local demo users deliberately through the UI.

## Implemented module

Module: `agri_demo_access`

Implemented objects:

- `agri.demo.user.profile`
- Demo login profile registry
- Safe local user provisioning action
- Optional operational scope linkage for duka managers and field agents
- Admin menu under Workspace Administration
- Tests for profile registration, group mapping, admin group inheritance, and local user creation

## Why users are not created automatically

Odoo user creation can create or link `res.partner` records. Earlier project work deliberately avoided direct `res.partner` XML fixtures because the local Odoo database exposed accounting-related partner schema constraints.

For that reason, Milestone 10E avoids fragile XML-created users. It creates demo user profiles first, then provides an administrator-triggered action that creates users through ORM logic. The ORM path can safely include optional partner defaults when accounting-related partner fields exist.

## Demo login profiles

| Login | Profile | Scope |
|---|---|---|
| admin.agri@example.com | Agri Administrator | Full local demo administration |
| operations.western@example.com | Operations Manager | Western operations zone |
| duka.kakamega@example.com | Duka Manager | Kakamega Demo Duka |
| duka.bungoma@example.com | Duka Manager | Bungoma Demo Duka |
| agent.kakamega@example.com | Field Agent | Kakamega field-agent assignment |
| inventory.agri@example.com | Inventory Officer | Inventory workflows |
| finance.agri@example.com | Finance Officer | Payments, credit, and accounting bridge review |
| cashier.kakamega@example.com | POS Cashier | Kakamega POS flow |
| reports.agri@example.com | Reporting User | Read-focused reports |

## Local demo password

The profile model includes a local demo password field with a non-production default.

This is for portfolio demonstration only. It must not be used in production.

Before production:

- Remove demo passwords.
- Use organization-specific identity management.
- Enforce strong password policy or SSO.
- Audit created users and groups.
- Disable or remove demo profiles.

## User creation flow

1. Install/update the custom modules.
2. Open Agri Retail ERP > Workspace Administration > Demo User Profiles.
3. Review the profiles.
4. Open one profile or select profiles.
5. Run Create or Update Demo User.
6. Confirm that the linked user is created.
7. For scoped roles, confirm that duka or field-agent records are linked to the new user.

## Scope linkage

The profile creation action links users to operational records where applicable:

- Duka manager profiles update `agri.duka.manager_user_id`.
- Field agent profiles update `agri.field.agent.user_id`.
- Administrator and operations profiles can update region manager assignment.

This allows the scoped workspace actions from Milestone 10B to work with real local demo users.

## Interview answer

If asked whether the system has users now, answer:

The system has a formal role model and local demo user provisioning foundation. I did not simply hard-code XML users because Odoo user creation touches partner records, and partner/accounting constraints can be fragile. I created a safer demo access module that registers the login matrix, maps each persona to security groups and workspace scope, and provides an admin-triggered ORM action to create or update demo users for local demonstration.

## Remaining production hardening

This is still demo access readiness, not production identity management.

Remaining production tasks:

- Add strict record rules after real users are validated.
- Add password/SSO policy.
- Add audit logging for access changes.
- Add environment-specific demo-data toggle.
- Decide whether demo users should exist in production at all.

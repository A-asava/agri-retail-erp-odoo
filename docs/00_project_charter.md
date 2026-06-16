# Project Charter: Agri Retail ERP for Odoo

## Purpose

Build a production-grade Odoo 18 addon suite for rural agricultural retail, sales, stock, POS, mobile payment, credit, and accounting-ready operations.

The project is grounded in two portfolio realities:

1. Prior client-facing financial-management system work for FLYBIRD ADVENTURES under Savanah AI.
2. Existing demonstrated enterprise workflow experience from Harmony HIMS, especially role-based access, inventory, pharmacy, billing-adjacent workflows, and operational dashboards.

## Strategic objective

Create an Odoo project that proves practical ability in:

- Odoo module architecture.
- Python ORM models.
- PostgreSQL-backed business data design.
- XML views, menus, actions, and security rules.
- QWeb reports.
- OWL/JavaScript extension points where appropriate.
- Automated Odoo tests.
- Docker-based reproducible setup.
- Documentation-driven implementation.

## Product narrative

The system supports a rural retail operating model where farmers interact with field agents and local shops to buy farm inputs, seedlings, tools, services, or bundled products using cash, credit, or mobile payments. Operational teams need visibility into farmer records, shop stock, product movement, sales, repayments, pickup/delivery status, and accounting-ready records.

## Non-negotiable quality rules

- No throwaway mini-project structure.
- No undocumented business logic.
- No untested core workflow.
- No overclaiming production readiness until install, update, and test commands pass.
- No copying Odoo core into this repository.
- No hardcoded client secrets.
- Every module must have a manifest, access rules, tests, demo data where useful, and clear dependency justification.

## First production-grade milestone

A reviewer should be able to run Docker, install all modules, load demo data, create a farmer, register a duka, configure stock policy, create a farmer sale order, record mobile payment, generate a repayment/credit record, and view at least one operational report.

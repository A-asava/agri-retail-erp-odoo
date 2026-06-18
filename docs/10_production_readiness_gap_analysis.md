# Production Readiness Gap Analysis

## Purpose

This document records the current production-readiness gaps in the Agri Retail ERP project after the validated review-remediation baseline. It is paired with `docs/24_production_readiness_operating_model.md`, which defines the release levels, evidence gates, and go/no-go checklists.

The project already has a strong operational ERP foundation: modular Odoo addons, tested domain models, inventory-aware sales, payment-reference tracking, credit ledger logic, POS backend awareness, operational reporting, CI validation, and end-to-end acceptance coverage.

The next phase is not a rewrite. It is a structured productionization phase that turns the validated prototype into a stronger field-ready ERP candidate.

## Current validated foundation

Current strengths:

- Modular Odoo 18 addon architecture.
- Rural agri-retail domain model covering regions, dukas, field agents, farmer groups, farmers, inventory, sales, payments, POS, and reporting.
- Business constraints for alignment, stock availability, credit eligibility, mobile-reference validation, and product synchronization safety.
- Odoo backend forms, lists, search views, menus, filters, grouped views, status fields, and reporting drill-downs.
- Mobile payment reference and reconciliation workflow.
- Credit ledger debit, repayment, balance, and state tracking.
- POS backend awareness for farmer, duka, agri input products, stock availability, payment mode, and mobile reference.
- Operational snapshot reporting and drill-down actions.
- End-to-end acceptance test.
- Docker-backed local validation and GitHub Actions CI.

## Main production-readiness gaps

### 1. Live mobile-money integration

Current state:

- The system records mobile payment references internally.
- It validates references, confirms payments, reconciles payments, and connects reconciled payments to the credit ledger.

Gap:

- The system does not yet call live M-Pesa or Airtel Money APIs.
- It does not yet receive provider callbacks.
- It does not yet maintain provider request/response logs.
- It does not yet have sandbox or production credentials management.

Required work:

- Add a provider abstraction layer.
- Add provider-specific adapters for M-Pesa and Airtel Money.
- Add secure provider configuration.
- Add callback controllers.
- Add idempotency keys.
- Add transaction status polling and reconciliation jobs.
- Add tests for duplicate callbacks, failed callbacks, successful payment callbacks, and pending transactions.

### 2. Role-based demo users and persona-specific views

Current state:

- The system defines security groups and model access controls.
- It has backend views for major records.

Gap:

- It does not yet ship a polished demo user set for each role.
- It does not yet have persona-specific workspaces for field agents, duka managers, finance officers, cashiers, operations managers, and administrators.
- Region/duka-scoped record rules are planned but not fully implemented.

Required work:

- Create realistic demo login users.
- Assign them to role groups.
- Add role-specific menu visibility and workflows.
- Add record rules for region and duka scoping.
- Add acceptance tests that verify each role can see and act only where intended.

### 3. Full Odoo frontend and POS OWL implementation

Current state:

- XML backend views exist and are functional.
- POS placeholder assets have been replaced with frontend contract helpers and a QWeb/OWL-ready template.

Gap:

- The project does not yet have a full custom POS OWL screen.
- It does not yet provide cashier-first UX for farmer selection, duka context, mobile reference capture, stock warnings, or credit warnings.
- It does not yet provide role-specific dashboard components.

Required work:

- Build POS frontend components for farmer and duka context.
- Add frontend model loading for required agri fields.
- Add POS screen/widget extensions for agri input items, mobile references, and stock warnings.
- Add tests for asset presence, component contracts, and backend/frontend consistency.

### 4. Formal accounting integration

Current state:

- The project has operational finance logic: sale payment status, mobile payment records, reconciliation, and credit ledger state.
- The custom modules already depend on Odoo accounting where needed.

Gap:

- The project does not yet generate formal customer invoices or journal entries from every agri transaction.
- Mobile payments are not yet posted to formal Odoo journals.
- Credit ledger entries are not yet fully connected to receivables.
- Tax, chart-of-accounts mapping, fiscal positions, and accounting reports are not yet implemented.

Required work:

- Define agri accounting policy.
- Configure journals for cash, M-Pesa, Airtel Money, and credit receivables.
- Generate invoices or account moves from agri sales.
- Post payments from reconciled mobile-money records.
- Link credit ledger entries to receivable move lines.
- Evaluate OCA accounting addons only after the minimal standard Odoo accounting path is stable.

### 5. Production deployment and security hardening

Current state:

- The project runs through Docker Compose and validates modules locally and through CI.

Gap:

- It is not yet production-deployed.
- Secrets, backups, SSL, monitoring, logging retention, and production database policies are not yet finalized.
- Record rules require further hardening.

Required work:

- Add production deployment guide.
- Add backup and restore procedure.
- Add environment variable and secret management policy.
- Add SSL/reverse proxy plan.
- Add production log and audit plan.
- Add record-rule tests.

### 6. Observability and operational support

Current state:

- Odoo logs are produced and CI uploads logs.
- Operational snapshots summarize business state.

Gap:

- No dedicated runtime monitoring plan exists.
- No alerting exists for payment callback failures, stale stock observations, overdue credit, or failed synchronization.

Required work:

- Add scheduled health checks.
- Add failed-payment queue views.
- Add stale-stock warning reports.
- Add overdue-credit monitoring.
- Add sync-error dashboards.

## Priority order

The next implementation should follow this order:

1. Role-based users, views, and record rules.
2. Accounting integration foundation.
3. Mobile-money provider abstraction.
4. POS/OWL frontend professionalization.
5. Production deployment and monitoring.

Reason:

- User roles define who can use the system.
- Accounting defines how money becomes official financial records.
- Mobile-money APIs should connect to a stable finance/accounting layer.
- POS frontend should sit on stable user, inventory, payment, and accounting rules.
- Deployment should happen after the internal workflows are stable.

## Scope rationale

The current system is a validated operational ERP foundation rather than a field-production deployment. The domain model, constraints, workflows, tests, CI, reporting, accounting-boundary checks, and Cybrosys runtime evidence were built before live integrations and deployment hardening so later production work has a stable base to connect to. The detailed production release gates are now maintained in `docs/24_production_readiness_operating_model.md`.

## Definition of done for production-readiness phase

This phase is complete when:

- Demo users exist for all major roles.
- Each role has a realistic workspace and menu flow.
- Region/duka record rules are tested.
- Accounting entries are generated from sales, credit, and reconciled payments.
- M-Pesa and Airtel provider adapters are defined and sandbox-testable.
- POS frontend can capture farmer, duka, payment, and stock context clearly.
- CI runs the full custom suite after each change.
- Documentation explains both current behavior and remaining production limits.

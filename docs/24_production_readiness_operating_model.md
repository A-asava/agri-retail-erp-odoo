# Production Readiness Operating Model

## Purpose

This document defines the professional production-readiness model for the Agri Retail ERP project. It is not a marketing summary and it is not a declaration that the system is production-deployed. It is the control document used to decide what is ready, what is only locally validated, and what evidence must exist before the system can move from portfolio/demo use into a controlled pilot or production deployment.

The current baseline is best described as a **locally validated ERP engineering baseline** with strong domain modeling, automated tests, Docker-backed validation, controlled accounting boundaries, and documented production gaps. It should not be described as a field-production system until the release gates in this document are met.

## Readiness classification

| Level | Name | Meaning | Current status |
| --- | --- | --- | --- |
| R0 | Concept / scaffold | Repository exists, but workflows are not validated. | Complete |
| R1 | Local engineering baseline | Core modules install and tests run locally. | Complete |
| R2 | Integrated validation baseline | Cross-module flows, accounting boundaries, and CI-like Docker validation are documented and repeatable. | Current target baseline |
| R3 | Demo / portfolio release | A reviewer can run the system locally, follow a scripted demo, and verify claims from commands and docs. | Near complete |
| R4 | Internal pilot candidate | Data, users, security, backup, monitoring, and operational procedures are ready for a controlled internal pilot. | Not complete |
| R5 | Field production candidate | Live integrations, support, data protection, observability, recovery, and operational ownership are validated. | Not complete |

## Current production-readiness boundary

The project can currently claim:

- The custom Odoo modules have a reproducible local validation flow.
- Core agri operations, inventory, sales, payments, POS awareness, reporting, persona navigation, and accounting-boundary modules are implemented and tested.
- Cybrosys Full Accounting Kit is vendored, attributed, dependency-backed, installed in the local validation runtime, and available as a Community accounting UI/reporting layer.
- First-party agri operational posting remains guarded through the native `account.move` / `account.move.line` bridge.
- The repository contains evidence scripts and tests to verify that Cybrosys is installed while first-party agri modules do not directly depend on `base_accounting_kit`.

The project must not claim:

- That it is production-deployed.
- That Cybrosys has passed full security, reporting-depth, workflow-depth, or upgrade validation.
- That live M-Pesa or Airtel Money production integrations are complete.
- That record rules, backup/restore, observability, and incident response are production-ready.
- That the POS frontend is a fully wired cashier application beyond the current frontend contract and template layer.

## Evidence required for each release level

### R2 - Integrated validation baseline

Required evidence:

- `bash scripts/scaffold_check.sh` returns `0`.
- `python3 -m compileall addons` or targeted compile commands return `0`.
- `docker compose build odoo` returns `0`.
- `./scripts/update_modules.sh` returns `0`.
- `./scripts/check_cybrosys_runtime.sh` returns `0`.
- Focused accounting/POS tests return `0`.
- Combined first-party custom suite returns `0`.
- `git status --short` is clean after commit.
- Generated package SHA-256 is recorded.

Current R2 gap: GitHub-hosted CI must be confirmed green after the Docker/Cybrosys boundary changes, not only inferred from local execution.

### R3 - Demo / portfolio release

Required evidence:

- R2 evidence is complete.
- Demo database can be created from documented commands.
- Demo-access profiles are visible and usable.
- Demo script covers at least one complete agri retail flow: duka, farmer, product, stock, sale, payment, credit, POS context, and report review.
- README and docs explain current scope without overclaiming production deployment.
- Reviewer-facing documents distinguish implemented, locally validated, sandbox-installed, and future-work items.

Current R3 gaps:

- Confirm demo access flow on a fresh database.
- Confirm the POS frontend contract is visible in loaded assets, not only present in static files.
- Confirm screenshots or demo notes for the latest baseline if the project is shared externally.

### R4 - Internal pilot candidate

Required evidence:

- Role-based record rules are implemented and tested for region and duka scoping.
- Demo profiles are converted into controlled internal pilot users or provisioning instructions.
- Backup and restore procedure is tested against the PostgreSQL database.
- Production-like environment variables and secrets policy are documented.
- Reverse proxy, SSL/TLS, domain, and database persistence plan are documented.
- Structured logging and log-retention plan exist.
- Basic operational monitoring exists for server health, failed jobs, payment exceptions, stale stock observations, and overdue credit.
- Accounting posting is validated against a realistic chart of accounts and sample financial statements.

Current R4 gaps:

- Record-rule tests are incomplete.
- Backup/restore has not been validated as a repeatable drill.
- No production deployment runbook exists yet.
- No monitoring or alerting stack is wired.
- Accounting reports have not been reconciled against real accounting expectations.

### R5 - Field production candidate

Required evidence:

- Live or sandbox M-Pesa/Airtel Money provider integration is implemented with callbacks, idempotency, retries, and reconciliation.
- Payment failures, duplicate callbacks, delayed callbacks, and manual reconciliation flows are tested.
- Data protection policy is documented for farmer, payment, and user data.
- Security review covers access rules, exposed controllers, secrets, dependencies, and audit logs.
- Upgrade rehearsal is performed against the selected Odoo version path and vendored modules.
- Operational support model exists: owner, escalation path, incident response, backup owner, restore target, and support hours.
- Field pilot acceptance criteria are met and signed off by a responsible owner.

Current R5 gaps:

- Live provider integrations are not complete.
- Third-party accounting kit security and upgrade reviews are not complete.
- Field support and incident-response procedures are not defined.
- No production data migration plan exists.

## Functional readiness matrix

| Area | Current status | Evidence | Production gap |
| --- | --- | --- | --- |
| Core geography and duka model | Locally validated | `agri_core` tests and module update | Production record rules and data governance |
| Inventory | Locally validated | `agri_inventory` tests and stock policy logic | Real stock audit process and exception monitoring |
| Sales | Locally validated | `agri_sales` tests and inventory-aware checks | Final invoice/accounting policy and tax handling |
| Payments | Locally validated internally | `agri_payments` tests and reference reconciliation | Live provider callbacks, retries, and reconciliation jobs |
| Credit ledger | Locally validated | Credit entry and repayment logic | Receivable linkage, aging, collections workflow |
| POS backend | Locally validated | `agri_pos` tests | Fully wired cashier OWL interface and receipt flow |
| POS frontend contract | Contract-ready | JS helpers, XML templates, SCSS, asset tests | Live OWL component integration and UI testing |
| Reporting | Locally validated | `agri_reports` tests and drill-downs | Production dashboards, alerts, and scheduled reports |
| Workspaces | Locally validated | `agri_workspaces` module | Role-specific record rules and real user provisioning |
| Accounting bridge | Locally validated | posting, native move, model setup tests | Fiscal review, chart mapping, tax, statement reconciliation |
| Cybrosys accounting kit | Sandbox-installed / locally validated runtime availability | Docker dependency install, Odoo registry check, boundary tests, isolated `vendor_addons/cybrosys` path | Security review, report-depth validation, upgrade rehearsal |
| CI | Locally and workflow-defined | GitHub workflow, Docker-backed scripts | Confirm latest hosted CI run is green |
| Deployment | Not production-ready | Docker Compose local setup | Production deployment runbook, backups, SSL, monitoring |
| Observability | Partial | Logs and operational reports | Alerts, health checks, incident workflows |

## Accounting production policy

The production accounting policy is deliberately conservative.

1. First-party agri operational events must continue to use the native Odoo `account.move` posting path for formal entries.
2. Cybrosys may provide Community accounting screens, reports, budgets, assets, and related accounting UI capabilities, but it must not silently become the agri posting adapter.
3. Direct Cybrosys-specific workflow integration requires a separate milestone, dedicated tests, and explicit approval.
4. Any move from `warning` to `pass` in security, reporting, posting workflow, or upgrade status must be backed by a test, command log, checklist, or review artifact.
5. Accounting claims in README, docs, demo scripts, and portfolio material must match the evidence register.

## Security and compliance production policy

Before internal pilot or field production, the project needs a dedicated security hardening pass covering:

- Odoo users and groups.
- Record rules by region, duka, and role.
- Sensitive fields in farmer, payment, credit, and accounting records.
- Controller exposure and callback authentication.
- Database backup encryption and retention.
- Secret management and environment variable policy.
- Dependency review for first-party and vendored modules.
- Audit logs for financial actions.
- User deactivation and access review procedure.

The project should not be exposed to real farmer/payment data until these controls are reviewed.

## Data readiness policy

Production data readiness requires:

- Seed data separated from demo data.
- Migration scripts or import templates for regions, dukas, products, farmers, opening stock, and opening credit balances.
- Duplicate detection for farmer records and mobile numbers.
- Data correction workflows for stock observations, payments, and credit balances.
- Backout plan for failed imports.
- Clear ownership of master data maintenance.

## Operational readiness policy

A production operator must be able to answer:

- Who owns the server?
- Who owns database backup and restore?
- Who responds when payment callbacks fail?
- Who approves accounting posting rules?
- Who can create users and reset access?
- Who reviews overdue credit and stale stock?
- What is the restore time objective?
- What is the acceptable data loss window?
- Where are logs stored and for how long?

Until these answers are documented, the system remains below R4.

## Go / no-go checklist

### Local/demo release gate

- [ ] Latest branch is merged into `main`.
- [ ] Scaffold check passes.
- [ ] Docker image builds.
- [ ] Module update passes.
- [ ] Cybrosys runtime boundary check passes.
- [ ] Focused tests pass.
- [ ] Combined suite passes.
- [ ] Git status is clean.
- [ ] Package SHA-256 is recorded.
- [ ] README and docs do not overclaim production readiness.

### Internal pilot gate

- [ ] Demo users or pilot users are provisioned intentionally.
- [ ] Record rules are tested.
- [ ] Backup and restore drill passes.
- [ ] Security checklist is reviewed.
- [ ] Operational monitoring exists.
- [ ] Accounting policy is approved.
- [ ] Support owner is assigned.
- [ ] Incident response process is documented.

### Field production gate

- [ ] Live payment provider integration is validated.
- [ ] Production infrastructure is deployed with SSL/TLS.
- [ ] Monitoring and alerts are active.
- [ ] Data migration is rehearsed.
- [ ] Security and dependency reviews are complete.
- [ ] Upgrade path is rehearsed.
- [ ] Financial reports are validated by a finance/accounting reviewer.
- [ ] Written go-live approval exists.

## Recommended next milestones

1. **11D - Production readiness operating model**: add this document, link it from README and project status, and make the release gates explicit.
2. **12A - Security and record-rule hardening**: implement and test region/duka scoped access.
3. **12B - Production deployment runbook**: document Docker host, reverse proxy, SSL, backup, restore, logs, and environment variables.
4. **12C - Payment provider sandbox integration**: implement callback and reconciliation flows with idempotency tests.
5. **12D - POS OWL integration**: move from frontend contract helpers into live cashier screens.
6. **12E - Accounting report-depth validation**: validate Cybrosys and native account.move outputs against realistic scenarios.

## Maintainer rule

Every future production-readiness claim must be paired with one of the following evidence types:

- command output;
- automated test;
- Odoo registry/database query;
- documented manual review checklist;
- runbook drill result;
- signed decision record.

If no evidence exists, the claim must remain a gap, warning, or future-work item.

# Milestone 10 Implementation Plan

## Purpose

Milestone 10 moves the project from validated review-remediation baseline into production-readiness hardening.

This milestone exists because the project now has a strong core, but the next professional questions are clear:

- Who are the actual users?
- What does each user see?
- How does money become formal accounting?
- How will M-Pesa and Airtel Money connect?
- How will the Odoo frontend/POS experience become polished?

## Milestone 10 theme

Production-readiness foundation.

## Current baseline before Milestone 10

The current baseline includes:

- Validated custom Odoo module suite.
- End-to-end acceptance test.
- CI-backed module update and test suite.
- Payment and credit operational workflow.
- POS backend awareness.
- Reporting snapshots and drill-downs.
- Product sync safety and visibility.

## Milestone 10A - Planning and documentation pack

Status:

- Complete.

Scope:

- Add production-readiness gap analysis.
- Add user roles and persona views plan.
- Add mobile-money integration plan.
- Add accounting integration plan.
- Add Odoo frontend/OWL/POS plan.
- Update README documentation list.
- Update project status.

Deliverables:

- `docs/10_production_readiness_gap_analysis.md`
- `docs/11_user_roles_and_persona_views.md`
- `docs/12_mobile_money_integration_plan.md`
- `docs/13_accounting_integration_plan.md`
- `docs/14_odoo_frontend_owl_pos_plan.md`
- `docs/15_milestone_10_implementation_plan.md`

Validation:

- Documentation review.
- No code behavior change.
- Optional compile check remains safe.

## Milestone 10B - Persona workspaces, role groups, and scoped actions

Status:

- Complete.
- Merged into `main` as the persona workspaces milestone.

Goal:

Create a realistic role-aware workspace layer for demonstrations and future production hardening without prematurely creating fragile demo login users.

Deliverables:

- `agri_workspaces` addon.
- Workspace persona registry model.
- Eight persona registry records.
- New role groups for inventory, finance, POS cashier, and reporting.
- Role-specific menu actions.
- Duka Manager Workspace.
- Field Agent Workspace.
- Finance Workspace.
- Inventory Officer Workspace.
- Reporting Workspace.
- Workspace Administration.
- Scoped action domains for duka and field-agent workflows.
- Tests for personas, groups, actions, and domains.

Deferred intentionally:

- Demo login user creation.
- Strict global record rules.

These are deferred because `res.users` creation can trigger `res.partner` creation, and this database previously showed accounting-related partner schema constraints. Login users and record rules should be added after partner/accounting schema review.

Acceptance criteria:

- `agri_workspaces` installs.
- Workspace persona records exist.
- New groups exist.
- Role workspaces and action domains load.
- Full custom suite passes with `agri_workspaces` included.
- Real demo login users remain a documented next step.

## Milestone 10C - Accounting integration foundation

Goal:

Connect operational finance to formal Odoo accounting in a controlled way.

Deliverables:

- Accounting policy document finalized.
- Journals for cash, M-Pesa, Airtel, credit receivables.
- Account mapping approach.
- Sale-to-invoice or sale-to-account-move workflow.
- Mobile payment posting workflow.
- Credit ledger to receivable linkage.
- Tests for supported payment modes.

Acceptance criteria:

- Cash, mobile, credit, and mixed sales have documented accounting behavior.
- Reconciled mobile payments can create accounting records.
- Duplicate posting is blocked.
- Accounting records link back to operational records.

## Milestone 10D - Mobile-money provider abstraction

Goal:

Prepare the system for M-Pesa and Airtel Money integration without hardcoding provider behavior into business logic.

Deliverables:

- Payment provider model.
- Provider transaction log model.
- Callback event model.
- Manual provider adapter for tests.
- M-Pesa sandbox adapter plan or first implementation.
- Airtel Money sandbox adapter plan or first implementation.
- Callback controller skeleton.
- Idempotency handling.
- Tests for callbacks and duplicate events.

Acceptance criteria:

- Provider integration has a stable internal interface.
- Duplicate callbacks cannot create duplicate payment effects.
- Failed provider events are visible for finance review.

## Milestone 10E - POS/OWL frontend professionalization

Goal:

Move from POS backend awareness and frontend contract assets to a practical cashier-facing POS experience.

Deliverables:

- POS context badge component.
- Farmer selector plan or first implementation.
- Duka context guard.
- Mobile reference capture widget.
- Stock warning widget.
- Credit warning widget.
- POS walkthrough in demo script.
- Asset and backend/frontend contract tests.

Acceptance criteria:

- Cashier can see farmer, duka, and payment context.
- Mobile reference requirements are visible.
- Stock and credit warnings are visible.
- Backend remains final authority for validation.

## Milestone 10F - Production deployment and monitoring plan

Goal:

Document what is required to run the project outside the developer laptop.

Deliverables:

- Deployment guide.
- Environment/secrets policy.
- Backup and restore guide.
- SSL/reverse proxy plan.
- Log retention plan.
- Monitoring checklist.
- Production readiness checklist.

Acceptance criteria:

- A reviewer can understand what remains before production.
- No secrets are committed.
- Operational risks are documented.

## Recommended branch strategy

Use one branch per sub-milestone:

- `milestone-10a-production-readiness-docs`
- `milestone-10b-users-roles-views`
- `milestone-10c-accounting-foundation`
- `milestone-10d-mobile-money-provider-layer`
- `milestone-10e-pos-owl-frontend`
- `milestone-10f-production-deployment-plan`

## Validation commands

Run after each implementation sub-milestone:

    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access

Run targeted tests when a specific module changes:

    ./scripts/test_modules.sh agri_core
    ./scripts/test_modules.sh agri_inventory
    ./scripts/test_modules.sh agri_sales
    ./scripts/test_modules.sh agri_payments
    ./scripts/test_modules.sh agri_pos
    ./scripts/test_modules.sh agri_reports
    ./scripts/test_modules.sh agri_workspaces

## Interview defense for this milestone

If asked why the project does not yet have full M-Pesa, Airtel, accounting, and OWL frontend, answer:

The project already has a validated operational ERP foundation. I intentionally built and tested the core business workflow before integrating external payment APIs, formal accounting postings, and custom POS frontend work. Milestone 10 starts productionization by adding role-aware workspaces and persona documentation without prematurely creating fragile demo login users. Accounting, provider integration, and deeper frontend work will connect to this stable internal structure.

## Definition of done for Milestone 10

Milestone 10 is complete when:

- Demo users and role-specific workflows are implemented.
- Record rules are tested.
- Accounting integration foundation is working and tested.
- Mobile-money provider abstraction exists.
- POS frontend has practical cashier-facing agri context.
- Production deployment requirements are documented.
- Full custom suite passes.
- README and PROJECT_STATUS reflect the new baseline.


## Milestone 10C - Mobile money provider and gateway-event foundation

Status:

- Ready for local validation after applying the drop-in package.

Goal:

Move the payments module from simple internal reference tracking toward a safe live-integration foundation without calling external APIs yet.

Why this milestone exists:

Live M-Pesa and Airtel Money integrations require provider credentials, callback URLs, webhook controllers, idempotency handling, provider logs, retries, and reconciliation logic. Before adding live API calls, the system needs internal provider configuration and callback-event staging models.

Deliverables:

- Add `agri.payment.provider.config`.
- Add `agri.payment.gateway.event`.
- Extend `agri.mobile.payment` with provider configuration, gateway source, gateway event, and idempotency metadata.
- Add provider readiness computation.
- Add gateway event processing that can create confirmed mobile payments.
- Add gateway event matching to avoid duplicate internal payments.
- Add M-Pesa and Airtel Money sandbox provider demo records.
- Add provider and gateway-event menus.
- Add tests for readiness, missing configuration, gateway processing, farmer requirements, duplicate matching, and normalization.
- Update README, mobile money plan, implementation plan, and project status.

Validation required:

- `python3 -m compileall addons`
- `./scripts/update_modules.sh`
- `./scripts/test_modules.sh agri_payments`
- `./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access`

Out of scope:

- Real M-Pesa Daraja API calls.
- Real Airtel Money API calls.
- Public HTTP callback controllers.
- Production secrets.
- Automated bank/mobile-money reconciliation jobs.
- Formal accounting postings.

Expected result:

The project can now truthfully say it has a payment-provider integration foundation, not merely manual mobile-money references.


## Milestone 10D implementation update - Accounting integration foundation

Milestone 10D adds a safe accounting bridge layer instead of jumping directly to posted accounting entries.

Implemented deliverables:

- New `agri_accounting` addon.
- Accounting configuration model.
- Accounting bridge event model.
- Sale-order invoice-candidate bridge events.
- Reconciled mobile-payment bridge events.
- Idempotency controls.
- Menu actions for finance review.
- Demo readiness profile.
- Test coverage for the accounting bridge flow.

Important design boundary:

This milestone does not yet post `account.move` records. That decision is deliberate. Formal accounting posting requires a confirmed chart of accounts, journals, tax policy, invoice policy, and review of whether OCA accounting modules should be included. The bridge event model gives the system a professional staging layer so the future posting step is controlled, reviewable, and testable.

Validation commands:

    bash scripts/scaffold_check.sh
    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_accounting
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access


## Milestone 10E - Demo access and login matrix foundation

Goal:

Convert the proposed demo user list into a safe, tested demo-access implementation.

Implemented deliverables:

- New `agri_demo_access` addon.
- `agri.demo.user.profile` model.
- Nine demo login profiles.
- Mapping from profiles to workspace personas and security groups.
- Controlled local demo user creation/update action.
- Scope linkage to demo regions, dukas, and field agents.
- Admin UI under Workspace Administration.
- Tests for profile registration, group mapping, admin inheritance, and user provisioning.

Out of scope:

- Production identity management.
- SSO.
- Strict global record rules.
- Automatic demo users in production.

Validation commands:

    bash scripts/scaffold_check.sh
    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_demo_access
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_demo_access

## Milestone 10F - Accounting engine evaluation and adapter readiness

Goal:

Choose the accounting-engine path professionally instead of prematurely installing a third-party kit.

Implemented deliverables:

- New `agri_accounting_engine` addon.
- Accounting engine candidate registry.
- Candidate records for Odoo Enterprise Accounting, OCA Accounting Modules, Cybrosys Full Accounting Kit, and Native account.move Bridge.
- Evaluation matrix covering installation, licensing, security, posting workflow, reporting, and upgrade path.
- Adoption guardrails: failed or unchecked candidates cannot be adopted.
- Adapter profile model with bridge-only safe default.
- Cybrosys later installed in Milestone 10J as the Community accounting UI/reporting layer, not as the agri posting adapter.
- Tests for candidate records, evaluation adoption controls, and adapter profile safety.

Out of scope:

- Installing Cybrosys.
- Installing OCA addons.
- Enterprise subscription setup.
- Formal `account.move` posting.
- Posting journal entries from agri bridge events.

Validation commands:

    bash scripts/scaffold_check.sh
    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_accounting_engine
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine

## Milestone 10G - Native Accounting Posting Readiness

Goal:

Define posting rules and dry-run posting plans before creating formal account moves.

Implemented deliverables:

- New `agri_accounting_posting` addon.
- `agri.accounting.posting.rule` model.
- `agri.accounting.posting.plan` model.
- Accounting-event posting-plan extension.
- Default mapping-required rules for sale, M-Pesa, Airtel Money, and credit receivable signals.
- Idempotent posting-plan generation.
- Dry-run `account.move` value generation.
- Finance review menus.
- Tests for rule readiness, blocked plan generation, idempotency, and auto-post guardrails.

Out of scope:

- Actual `account.move` creation.
- Invoice generation.
- Tax posting.
- Final accounting engine adoption.
- Cybrosys/OCA installation.

Validation commands:

    bash scripts/scaffold_check.sh
    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_accounting_posting
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting

## Milestone 10H - Selected Native account.move Accounting Engine

Goal:

Finish the accounting bridge by selecting the native Odoo `account.move` path as the main baseline engine and adding guarded real move creation from approved posting plans.

Decision:

- Native account.move Bridge is selected for the main baseline.
- Cybrosys Full Accounting Kit is installed in the local validation runtime as the Community accounting UI/reporting layer after Milestone 10J.
- OCA accounting modules remain a future community accounting/reporting candidate.
- The project does not hard-wire any external kit before isolated validation.

Implemented deliverables:

- New `agri_accounting_native_move` addon.
- Selected native engine evaluation record.
- Guarded formal adapter profile.
- `action_post_native_account_move()` on posting plans.
- Company, account, journal, adapter, rule, amount, and idempotency guardrails.
- Linking from posting plan and bridge event to the created account move.
- Tests for blocked posting, successful posting, and duplicate prevention.

Out of scope:

- Cybrosys installation.
- OCA installation.
- Tax-specific invoice generation.
- Automated global posting.
- Statutory financial reports.

Validation commands:

    bash scripts/scaffold_check.sh
    python3 -m compileall addons
    ./scripts/update_modules.sh
    ./scripts/test_modules.sh agri_accounting_native_move
    ./scripts/test_modules.sh agri_core,agri_inventory,agri_sales,agri_payments,agri_pos,agri_reports,agri_workspaces,agri_accounting,agri_demo_access,agri_accounting_engine,agri_accounting_posting,agri_accounting_native_move,agri_accounting_model_setup

Next milestone:

After 10H is merged, move to POS frontend professionalization.

## Milestone 10I: Accounting Model Setup and Bridge Verification

Status: Ready for implementation.

Scope:

- Add `agri_accounting_model_setup`.
- Bind native Odoo accounting models to the agri accounting bridge.
- Create or reuse demo accounts and journals through controlled ORM actions.
- Sync `agri.accounting.config` from the model binding.
- Apply concrete accounts and journals to default posting rules.
- Keep automatic posting disabled by default.
- Prove bridge readiness through targeted and full-suite tests.

Acceptance criteria:

- Scaffold check passes.
- Python compile check passes.
- Module update passes.
- `agri_accounting_model_setup` tests pass.
- Full custom suite passes with `agri_accounting_model_setup` included.

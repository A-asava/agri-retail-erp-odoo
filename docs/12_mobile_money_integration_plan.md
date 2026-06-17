# Mobile Money Integration Plan

## Purpose

This document defines the path from the current internal mobile-money reference workflow to real M-Pesa and Airtel Money provider integration.

The current system should be understood as an internal payment operations layer. It records payment provider, reference, farmer, sale order, amount, confirmation, reconciliation, rejection, and credit-ledger effects. It does not yet call live payment-provider APIs.

## Current payment capability

Current implemented behavior:

- Mobile payment records can be created.
- Provider and reference can be tracked.
- References can be normalized.
- Duplicate provider references can be rejected.
- Payments can move through draft, confirmed, reconciled, rejected, and reset flows.
- Reconciled payments can create credit-ledger repayment entries.
- Sale-order payment status can be updated from payment activity.

This is the correct foundation for real provider integration because external callbacks should update stable internal records, not directly mutate sales or credit logic in an uncontrolled way.

## Why live integration is not yet implemented

Live mobile-money integration requires infrastructure that is intentionally outside the first backend domain milestone:

- Provider credentials.
- Sandbox applications.
- Secure secret storage.
- Public callback URLs.
- API request signing or authentication.
- Provider-specific transaction states.
- Webhook/callback controllers.
- Idempotency handling.
- Transaction logs.
- Retry handling.
- Reconciliation jobs.
- Failure monitoring.

Adding provider APIs before the internal payment and credit model is stable would make the system harder to debug.

## Target architecture

### Internal domain models

Existing model:

- `agri.mobile.payment`

Proposed new models:

- `agri.payment.provider`
- `agri.payment.transaction.log`
- `agri.payment.callback.event`
- `agri.payment.reconciliation.job`

### Provider abstraction

A provider abstraction should expose common methods:

- `initiate_collection(payment)`
- `query_transaction(payment)`
- `process_callback(payload)`
- `validate_callback(payload)`
- `map_provider_status(payload)`
- `normalize_provider_reference(payload)`

Provider-specific adapters:

- M-Pesa adapter.
- Airtel Money adapter.
- Manual/reference-only adapter for offline testing.

### Payment states

Internal states should remain provider-neutral:

- draft
- initiated
- pending
- confirmed
- reconciled
- failed
- rejected
- cancelled

Provider-specific statuses should be stored in transaction logs, not hardcoded into core business flows.

## M-Pesa integration direction

M-Pesa integration should be implemented through a dedicated provider adapter.

Expected capabilities:

- Configure sandbox and production credentials.
- Initiate payment collection where supported.
- Receive callback notifications.
- Match callbacks to internal payment records.
- Prevent duplicate callback processing.
- Store raw request and response metadata safely.
- Update payment state based on verified provider status.

Implementation note:

M-Pesa integration should be treated as a financial integration, not a simple HTTP call. Every callback must be idempotent and auditable.

## Airtel Money integration direction

Airtel Money should follow the same provider abstraction.

Expected capabilities:

- Configure country/operator-specific settings.
- Initiate collection where supported.
- Receive provider callbacks.
- Normalize external references.
- Map external status codes to internal payment states.
- Store transaction logs.
- Reconcile successful payments into existing finance workflows.

## Security requirements

Credentials:

- Store credentials in Odoo system parameters or environment-backed configuration.
- Do not commit secrets to Git.
- Keep sandbox and production configuration separate.
- Restrict provider configuration to administrators.

Callbacks:

- Validate callback authenticity where provider mechanisms allow it.
- Reject malformed payloads.
- Store raw payloads only where safe and necessary.
- Never expose secrets in logs.

Idempotency:

- Each provider transaction reference must be processed once.
- Duplicate callbacks should not create duplicate credit repayments.
- Callback events should be logged even when ignored as duplicates.

## Proposed implementation phases

### Phase 12A: Provider configuration model

Deliverables:

- `agri.payment.provider` model.
- Provider type selection: manual, mpesa, airtel.
- Sandbox/production mode.
- Active/inactive state.
- Secure credential references.
- Views and access controls.

### Phase 12B: Transaction log model

Deliverables:

- Request log.
- Response log.
- Callback log.
- Provider reference.
- Internal payment reference.
- Status mapping.
- Error message.

### Phase 12C: Manual provider adapter

Deliverables:

- Internal adapter interface.
- Manual/reference provider for tests.
- No external calls.
- Tests proving state mapping and idempotency.

### Phase 12D: M-Pesa sandbox adapter

Deliverables:

- Sandbox configuration.
- Request builder.
- Callback controller.
- Status mapping.
- Duplicate callback handling.
- Tests with mocked payloads.

### Phase 12E: Airtel Money sandbox adapter

Deliverables:

- Sandbox configuration.
- Request builder.
- Callback controller.
- Status mapping.
- Duplicate callback handling.
- Tests with mocked payloads.

### Phase 12F: Reconciliation dashboard

Deliverables:

- Pending provider transactions.
- Failed provider transactions.
- Duplicate callbacks.
- Reconciled payments.
- Retry action.
- Manual review action.

## Test strategy

Required tests:

- Provider configuration validation.
- Missing credentials blocked.
- Invalid callback payload rejected.
- Successful callback confirms payment.
- Duplicate callback does not duplicate payment effects.
- Reconciled payment creates exactly one credit repayment.
- Failed transaction does not mark payment as reconciled.
- Provider logs are created.
- Finance officer can see logs.
- Restricted users cannot edit provider credentials.

## Production-readiness checklist

Before live rollout:

- Provider sandbox tests pass.
- Callback URLs are configured and reachable.
- Secrets are stored securely.
- Duplicate callback behavior is tested.
- Failure dashboard exists.
- Logs do not expose secrets.
- Finance officer workflow is documented.
- Reconciliation reports are available.
- Accounting posting behavior is integrated or explicitly deferred.

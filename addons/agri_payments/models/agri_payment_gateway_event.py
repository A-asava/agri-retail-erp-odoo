import json

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriPaymentGatewayEvent(models.Model):
    _name = "agri.payment.gateway.event"
    _description = "Agri Payment Gateway Event"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "received_at desc, id desc"

    name = fields.Char(compute="_compute_name", store=True)
    provider_config_id = fields.Many2one(
        "agri.payment.provider.config",
        required=True,
        ondelete="restrict",
        tracking=True,
    )
    provider = fields.Selection(related="provider_config_id.provider", store=True, readonly=True)
    environment = fields.Selection(related="provider_config_id.environment", store=True, readonly=True)

    event_type = fields.Selection(
        [
            ("stk_push_callback", "STK Push Callback"),
            ("c2b_validation", "C2B Validation"),
            ("c2b_confirmation", "C2B Confirmation"),
            ("airtel_collection_callback", "Airtel Collection Callback"),
            ("reconciliation_import", "Reconciliation Import"),
            ("manual_import", "Manual Import"),
            ("other", "Other"),
        ],
        required=True,
        default="c2b_confirmation",
        tracking=True,
    )
    external_reference = fields.Char(required=True, index=True, tracking=True)
    checkout_request_id = fields.Char(index=True)
    conversation_id = fields.Char(index=True)
    transaction_id = fields.Char(index=True)
    idempotency_key = fields.Char(index=True, readonly=True)

    phone = fields.Char()
    normalized_phone = fields.Char(compute="_compute_normalized_phone", store=True)
    amount = fields.Monetary(required=True, currency_field="currency_id", tracking=True)
    currency_id = fields.Many2one(
        "res.currency",
        default=lambda self: self.env.company.currency_id.id,
        required=True,
    )

    farmer_id = fields.Many2one("agri.farmer", ondelete="set null", tracking=True)
    sale_order_id = fields.Many2one("sale.order", ondelete="set null", tracking=True)
    mobile_payment_id = fields.Many2one("agri.mobile.payment", readonly=True, ondelete="set null")

    raw_payload = fields.Text(
        help="Raw JSON or text payload received from a provider callback, file import, or manual gateway simulation."
    )
    processing_state = fields.Selection(
        [
            ("received", "Received"),
            ("matched", "Matched Existing Payment"),
            ("payment_created", "Payment Created"),
            ("duplicate", "Duplicate"),
            ("failed", "Failed"),
            ("ignored", "Ignored"),
        ],
        required=True,
        default="received",
        tracking=True,
    )
    error_message = fields.Text()
    received_at = fields.Datetime(default=fields.Datetime.now, required=True)
    processed_at = fields.Datetime(readonly=True)

    _sql_constraints = [
        (
            "agri_gateway_event_unique_reference",
            "unique(provider_config_id, event_type, external_reference)",
            "Gateway event reference must be unique per provider and event type.",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._normalize_vals(vals)
        records = super().create(vals_list)
        records._set_idempotency_keys()
        return records

    def write(self, vals):
        vals = dict(vals)
        self._normalize_vals(vals)
        result = super().write(vals)
        self._set_idempotency_keys()
        return result

    @api.model
    def _normalize_vals(self, vals):
        if vals.get("external_reference"):
            vals["external_reference"] = vals["external_reference"].strip().upper()
        if vals.get("checkout_request_id"):
            vals["checkout_request_id"] = vals["checkout_request_id"].strip()
        if vals.get("conversation_id"):
            vals["conversation_id"] = vals["conversation_id"].strip()
        if vals.get("transaction_id"):
            vals["transaction_id"] = vals["transaction_id"].strip().upper()
        if vals.get("phone"):
            vals["phone"] = vals["phone"].strip()
        return vals

    @api.depends("provider_config_id.code", "event_type", "external_reference")
    def _compute_name(self):
        for event in self:
            provider_code = event.provider_config_id.code or "PROVIDER"
            reference = event.external_reference or "NO-REFERENCE"
            event.name = "%s / %s / %s" % (provider_code, event.event_type or "event", reference)

    @api.depends("phone")
    def _compute_normalized_phone(self):
        for event in self:
            digits = "".join(ch for ch in (event.phone or "") if ch.isdigit())
            if digits.startswith("0") and len(digits) == 10:
                digits = "254%s" % digits[1:]
            elif digits.startswith("7") and len(digits) == 9:
                digits = "254%s" % digits
            event.normalized_phone = digits

    def _set_idempotency_keys(self):
        for event in self:
            if not event.provider_config_id or not event.external_reference:
                continue
            key = "%s:%s:%s" % (
                event.provider_config_id.code,
                event.event_type,
                event.external_reference,
            )
            if event.idempotency_key != key:
                event.idempotency_key = key

    @api.constrains("amount")
    def _check_amount(self):
        for event in self:
            if event.amount <= 0:
                raise ValidationError("Gateway event amount must be greater than zero.")

    @api.constrains("farmer_id", "sale_order_id")
    def _check_sale_order_farmer_alignment(self):
        for event in self:
            order_farmer = event.sale_order_id.agri_farmer_id
            if order_farmer and event.farmer_id and order_farmer != event.farmer_id:
                raise ValidationError("Gateway event farmer must match the farmer on the sale order.")

    def _matching_mobile_payment_domain(self):
        self.ensure_one()
        return [
            ("provider", "=", self.provider),
            ("reference", "=", self.external_reference),
        ]

    def _prepare_mobile_payment_vals(self):
        self.ensure_one()
        if not self.farmer_id:
            raise ValidationError("A farmer must be linked before creating a mobile payment from a gateway event.")

        notes = "Created from gateway event %s." % self.name
        if self.raw_payload:
            notes = "%s\nRaw payload retained on the gateway event." % notes

        return {
            "provider": self.provider,
            "provider_config_id": self.provider_config_id.id,
            "gateway_event_id": self.id,
            "source": "gateway",
            "reference": self.external_reference,
            "farmer_id": self.farmer_id.id,
            "sale_order_id": self.sale_order_id.id if self.sale_order_id else False,
            "amount": self.amount,
            "currency_id": self.currency_id.id,
            "idempotency_key": self.idempotency_key,
            "notes": notes,
        }

    def action_process_event(self):
        Payment = self.env["agri.mobile.payment"]

        for event in self:
            if event.processing_state == "payment_created" and event.mobile_payment_id:
                continue

            existing_payment = Payment.search(event._matching_mobile_payment_domain(), limit=1)
            if existing_payment:
                event.mobile_payment_id = existing_payment
                event.processing_state = "matched"
                event.processed_at = fields.Datetime.now()
                event.error_message = False
                continue

            try:
                payment = Payment.create(event._prepare_mobile_payment_vals())
                payment.action_confirm()

                event.mobile_payment_id = payment
                event.processing_state = "payment_created"
                event.processed_at = fields.Datetime.now()
                event.error_message = False
            except ValidationError as exc:
                event.processing_state = "failed"
                event.error_message = str(exc)
                event.processed_at = fields.Datetime.now()
                continue

    def action_mark_ignored(self):
        for event in self:
            event.processing_state = "ignored"
            event.processed_at = fields.Datetime.now()

    def action_reset_to_received(self):
        for event in self:
            if event.mobile_payment_id:
                raise ValidationError("Gateway events linked to a mobile payment cannot be reset.")
            event.processing_state = "received"
            event.error_message = False
            event.processed_at = False

    def payload_as_dict(self):
        self.ensure_one()
        if not self.raw_payload:
            return {}
        try:
            return json.loads(self.raw_payload)
        except json.JSONDecodeError:
            return {}

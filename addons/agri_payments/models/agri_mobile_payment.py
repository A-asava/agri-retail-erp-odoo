from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriMobilePayment(models.Model):
    _name = "agri.mobile.payment"
    _description = "Agri Mobile Payment Reference"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "payment_date desc, id desc"

    provider = fields.Selection(
        [
            ("mpesa", "M-Pesa"),
            ("airtel", "Airtel Money"),
            ("bank", "Bank"),
            ("other", "Other"),
        ],
        required=True,
        default="mpesa",
        tracking=True,
    )
    reference = fields.Char(required=True, tracking=True, index=True)
    provider_config_id = fields.Many2one(
        "agri.payment.provider.config",
        string="Provider Configuration",
        ondelete="set null",
        tracking=True,
    )
    gateway_event_id = fields.Many2one(
        "agri.payment.gateway.event",
        string="Gateway Event",
        ondelete="set null",
        readonly=True,
    )
    source = fields.Selection(
        [
            ("manual", "Manual Entry"),
            ("gateway", "Gateway Callback"),
            ("import", "Statement Import"),
        ],
        required=True,
        default="manual",
        tracking=True,
    )
    idempotency_key = fields.Char(index=True, readonly=True)
    farmer_id = fields.Many2one("agri.farmer", required=True, ondelete="restrict", tracking=True)
    sale_order_id = fields.Many2one("sale.order", string="Sale Order", ondelete="set null", tracking=True)
    sale_order_state = fields.Selection(related="sale_order_id.state", store=True, readonly=True)
    sale_order_amount_total = fields.Monetary(
        related="sale_order_id.amount_total",
        currency_field="currency_id",
        store=True,
        readonly=True,
    )

    amount = fields.Monetary(required=True, currency_field="currency_id", tracking=True)
    currency_id = fields.Many2one(
        "res.currency",
        default=lambda self: self.env.company.currency_id.id,
        required=True,
    )
    payment_date = fields.Datetime(default=fields.Datetime.now, required=True, tracking=True)
    confirmed_at = fields.Datetime(readonly=True)
    reconciled_at = fields.Datetime(readonly=True)
    rejected_at = fields.Datetime(readonly=True)
    rejected_reason = fields.Text()

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("reconciled", "Reconciled"),
            ("rejected", "Rejected"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    notes = fields.Text()

    _sql_constraints = [
        (
            "agri_mobile_reference_unique",
            "unique(provider, reference)",
            "Mobile payment reference must be unique per provider.",
        ),
        (
            "agri_mobile_payment_idempotency_unique",
            "unique(idempotency_key)",
            "Mobile payment idempotency key must be unique.",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        seen_keys = set()

        for vals in vals_list:
            self._normalize_vals(vals)
            provider = vals.get("provider") or "mpesa"
            reference = vals.get("reference")

            if reference:
                key = (provider, reference)
                if key in seen_keys:
                    raise ValidationError("Mobile payment reference must be unique per provider.")
                seen_keys.add(key)

                self._ensure_unique_reference(provider, reference)

        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        self._normalize_vals(vals)

        for payment in self:
            provider = vals.get("provider", payment.provider)
            reference = vals.get("reference", payment.reference)
            payment._ensure_unique_reference(provider, reference, exclude_id=payment.id)

        return super().write(vals)

    @api.model
    def _normalize_vals(self, vals):
        if vals.get("reference"):
            vals["reference"] = vals["reference"].strip().upper()
        if vals.get("idempotency_key"):
            vals["idempotency_key"] = vals["idempotency_key"].strip().upper()
        return vals

    @api.model
    def _ensure_unique_reference(self, provider, reference, exclude_id=False):
        if not provider or not reference:
            return

        domain = [
            ("provider", "=", provider),
            ("reference", "=", reference),
        ]

        if exclude_id:
            domain.append(("id", "!=", exclude_id))

        if self.search_count(domain):
            raise ValidationError("Mobile payment reference must be unique per provider.")

    @api.onchange("sale_order_id")
    def _onchange_sale_order_id(self):
        for payment in self:
            order = payment.sale_order_id
            if not order:
                continue

            if order.agri_farmer_id:
                payment.farmer_id = order.agri_farmer_id

            if order.currency_id:
                payment.currency_id = order.currency_id

            if not payment.amount and order.amount_total:
                payment.amount = order.amount_total

    @api.constrains("reference")
    def _check_reference(self):
        for rec in self:
            if not rec.reference or not rec.reference.strip():
                raise ValidationError("Payment reference is required.")

    @api.constrains("amount")
    def _check_amount(self):
        for rec in self:
            if rec.amount <= 0:
                raise ValidationError("Payment amount must be greater than zero.")

    @api.constrains("farmer_id", "sale_order_id")
    def _check_sale_order_farmer_alignment(self):
        for payment in self:
            order_farmer = payment.sale_order_id.agri_farmer_id
            if order_farmer and payment.farmer_id and order_farmer != payment.farmer_id:
                raise ValidationError("The mobile payment farmer must match the farmer on the sale order.")

    @api.constrains("provider", "provider_config_id")
    def _check_provider_config_alignment(self):
        for payment in self:
            if payment.provider_config_id and payment.provider_config_id.provider != payment.provider:
                raise ValidationError("The provider configuration must match the mobile payment provider.")

    def _ensure_can_confirm(self):
        for payment in self:
            if payment.state not in ("draft", "rejected"):
                raise ValidationError("Only draft or rejected mobile payments can be confirmed.")

    def _ensure_can_reconcile(self):
        for payment in self:
            if payment.state != "confirmed":
                raise ValidationError("Only confirmed mobile payments can be reconciled.")

    def _ensure_can_reject(self):
        for payment in self:
            if payment.state == "reconciled":
                raise ValidationError("Reconciled mobile payments cannot be rejected.")

    def action_confirm(self):
        self._ensure_can_confirm()

        for payment in self:
            payment.state = "confirmed"
            payment.confirmed_at = fields.Datetime.now()
            payment.rejected_at = False
            payment.rejected_reason = False

            if payment.sale_order_id:
                payment.sale_order_id.agri_mobile_reference = payment.reference

    def action_reconcile(self):
        self._ensure_can_reconcile()

        for payment in self:
            payment.state = "reconciled"
            payment.reconciled_at = fields.Datetime.now()

            if payment.sale_order_id:
                payment.sale_order_id.agri_mobile_reference = payment.reference

        self._create_credit_ledger_entries_from_reconciled_payments()


    def _create_credit_ledger_entries_from_reconciled_payments(self):
        Ledger = self.env["agri.credit.ledger"]

        for payment in self:
            if payment.state != "reconciled" or not payment.sale_order_id:
                continue

            existing = Ledger.search([
                ("mobile_payment_id", "=", payment.id),
                ("credit_amount", ">", 0),
            ], limit=1)

            vals = {
                "farmer_id": payment.farmer_id.id,
                "sale_order_id": payment.sale_order_id.id,
                "mobile_payment_id": payment.id,
                "debit_amount": 0.0,
                "credit_amount": payment.amount,
                "currency_id": payment.currency_id.id,
                "notes": "Auto-created from reconciled mobile payment.",
            }

            if existing:
                existing.write(vals)
                ledger = existing
            else:
                ledger = Ledger.create(vals)

            related_ledgers = Ledger.search([
                ("sale_order_id", "=", payment.sale_order_id.id),
            ])
            related_ledgers.action_update_state_from_balance()

    def action_reject(self):
        self._ensure_can_reject()

        for payment in self:
            payment.state = "rejected"
            payment.rejected_at = fields.Datetime.now()

    def action_reset_to_draft(self):
        for payment in self:
            if payment.state == "reconciled":
                raise ValidationError("Reconciled mobile payments cannot be reset to draft.")
            payment.state = "draft"
            payment.confirmed_at = False
            payment.reconciled_at = False
            payment.rejected_at = False

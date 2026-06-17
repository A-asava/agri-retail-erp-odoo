from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriPaymentProviderConfig(models.Model):
    _name = "agri.payment.provider.config"
    _description = "Agri Payment Provider Configuration"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, provider, name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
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
    environment = fields.Selection(
        [
            ("sandbox", "Sandbox"),
            ("production", "Production"),
        ],
        required=True,
        default="sandbox",
        tracking=True,
    )
    active = fields.Boolean(default=True, tracking=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        ondelete="cascade",
    )

    merchant_identifier = fields.Char(
        string="Merchant / Short Code",
        help="Provider-side merchant identifier such as an M-Pesa short code or Airtel merchant code.",
    )
    callback_url = fields.Char(
        help="Public callback URL expected by the mobile-money provider.",
    )
    validation_url = fields.Char(
        help="Optional validation URL for providers that support pre-confirmation validation.",
    )
    confirmation_url = fields.Char(
        help="Optional confirmation URL for providers that separate confirmation callbacks.",
    )

    consumer_key_reference = fields.Char(
        help="Reference to the stored consumer key or secret manager entry. Do not store raw secrets here.",
    )
    consumer_secret_reference = fields.Char(
        help="Reference to the stored consumer secret or secret manager entry. Do not store raw secrets here.",
    )

    readiness_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("missing_config", "Missing Configuration"),
            ("ready_for_sandbox", "Ready for Sandbox"),
            ("ready_for_production_review", "Ready for Production Review"),
        ],
        compute="_compute_readiness",
        store=False,
    )
    readiness_message = fields.Text(compute="_compute_readiness", store=False)
    gateway_event_count = fields.Integer(compute="_compute_gateway_event_count")
    notes = fields.Text()

    _sql_constraints = [
        (
            "agri_payment_provider_code_company_unique",
            "unique(code, company_id)",
            "Payment provider code must be unique per company.",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._normalize_vals(vals)
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        self._normalize_vals(vals)
        return super().write(vals)

    @api.model
    def _normalize_vals(self, vals):
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if vals.get("merchant_identifier"):
            vals["merchant_identifier"] = vals["merchant_identifier"].strip()
        return vals

    @api.constrains("code")
    def _check_code(self):
        for provider in self:
            if not provider.code or not provider.code.strip():
                raise ValidationError("Payment provider code is required.")

    @api.depends(
        "callback_url",
        "merchant_identifier",
        "consumer_key_reference",
        "consumer_secret_reference",
        "environment",
    )
    def _compute_readiness(self):
        for provider in self:
            missing = []
            if not provider.merchant_identifier:
                missing.append("merchant identifier")
            if not provider.callback_url:
                missing.append("callback URL")
            if not provider.consumer_key_reference:
                missing.append("consumer key reference")
            if not provider.consumer_secret_reference:
                missing.append("consumer secret reference")

            if missing:
                provider.readiness_state = "missing_config"
                provider.readiness_message = "Missing: %s." % ", ".join(missing)
                continue

            if provider.environment == "production":
                provider.readiness_state = "ready_for_production_review"
                provider.readiness_message = (
                    "Configuration references are present. Production use still requires provider approval, "
                    "public callback verification, secret rotation policy, and live transaction testing."
                )
            else:
                provider.readiness_state = "ready_for_sandbox"
                provider.readiness_message = "Configuration references are present for sandbox integration testing."

    def _compute_gateway_event_count(self):
        Event = self.env["agri.payment.gateway.event"]
        for provider in self:
            provider.gateway_event_count = Event.search_count([("provider_config_id", "=", provider.id)])

    def action_view_gateway_events(self):
        self.ensure_one()
        action = self.env.ref("agri_payments.action_agri_payment_gateway_event").read()[0]
        action["domain"] = [("provider_config_id", "=", self.id)]
        action["context"] = {
            "default_provider_config_id": self.id,
            "default_event_type": "c2b_confirmation",
        }
        return action

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriMobilePayment(models.Model):
    _name = "agri.mobile.payment"
    _description = "Agri Mobile Payment Reference"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "payment_date desc"

    provider = fields.Selection([("mpesa", "M-Pesa"), ("airtel", "Airtel Money"), ("bank", "Bank"), ("other", "Other")], required=True, default="mpesa")
    reference = fields.Char(required=True, tracking=True)
    farmer_id = fields.Many2one("agri.farmer", required=True, ondelete="restrict")
    sale_order_id = fields.Many2one("sale.order", string="Sale Order", ondelete="set null")
    amount = fields.Monetary(required=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id, required=True)
    payment_date = fields.Datetime(default=fields.Datetime.now, required=True)
    state = fields.Selection([("draft", "Draft"), ("confirmed", "Confirmed"), ("reconciled", "Reconciled"), ("rejected", "Rejected")], default="draft", tracking=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_mobile_reference_unique", "unique(provider, reference)", "Mobile payment reference must be unique per provider."),
    ]

    @api.constrains("amount")
    def _check_amount(self):
        for rec in self:
            if rec.amount <= 0:
                raise ValidationError("Payment amount must be greater than zero.")

    def action_confirm(self):
        for payment in self:
            payment.state = "confirmed"

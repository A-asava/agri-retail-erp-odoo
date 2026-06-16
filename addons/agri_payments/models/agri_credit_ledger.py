from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriCreditLedger(models.Model):
    _name = "agri.credit.ledger"
    _description = "Agri Credit Ledger"
    _order = "due_date asc, id desc"

    farmer_id = fields.Many2one("agri.farmer", required=True, ondelete="restrict")
    sale_order_id = fields.Many2one("sale.order", ondelete="set null")
    debit_amount = fields.Monetary(default=0.0, currency_field="currency_id")
    credit_amount = fields.Monetary(default=0.0, currency_field="currency_id")
    balance_amount = fields.Monetary(compute="_compute_balance_amount", store=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id.id, required=True)
    due_date = fields.Date()
    state = fields.Selection([("open", "Open"), ("partially_paid", "Partially Paid"), ("paid", "Paid"), ("overdue", "Overdue"), ("written_off", "Written Off")], default="open")
    notes = fields.Text()

    @api.depends("debit_amount", "credit_amount")
    def _compute_balance_amount(self):
        for rec in self:
            rec.balance_amount = rec.debit_amount - rec.credit_amount

    @api.constrains("debit_amount", "credit_amount")
    def _check_amounts(self):
        for rec in self:
            if rec.debit_amount < 0 or rec.credit_amount < 0:
                raise ValidationError("Ledger amounts cannot be negative.")

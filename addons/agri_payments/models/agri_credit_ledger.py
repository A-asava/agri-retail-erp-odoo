from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriCreditLedger(models.Model):
    _name = "agri.credit.ledger"
    _description = "Agri Credit Ledger"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "due_date asc, id desc"

    farmer_id = fields.Many2one("agri.farmer", required=True, ondelete="restrict", tracking=True)
    sale_order_id = fields.Many2one("sale.order", ondelete="set null", tracking=True)
    mobile_payment_id = fields.Many2one("agri.mobile.payment", ondelete="set null", tracking=True)

    debit_amount = fields.Monetary(default=0.0, currency_field="currency_id", tracking=True)
    credit_amount = fields.Monetary(default=0.0, currency_field="currency_id", tracking=True)
    balance_amount = fields.Monetary(
        compute="_compute_balance_amount",
        store=True,
        currency_field="currency_id",
    )
    currency_id = fields.Many2one(
        "res.currency",
        default=lambda self: self.env.company.currency_id.id,
        required=True,
    )

    due_date = fields.Date(tracking=True)
    state = fields.Selection(
        [
            ("open", "Open"),
            ("partially_paid", "Partially Paid"),
            ("paid", "Paid"),
            ("overdue", "Overdue"),
            ("written_off", "Written Off"),
        ],
        default="open",
        required=True,
        tracking=True,
    )
    notes = fields.Text()

    @api.depends("debit_amount", "credit_amount")
    def _compute_balance_amount(self):
        for rec in self:
            rec.balance_amount = rec.debit_amount - rec.credit_amount

    @api.onchange("sale_order_id")
    def _onchange_sale_order_id(self):
        for ledger in self:
            order = ledger.sale_order_id
            if not order:
                continue

            if order.agri_farmer_id:
                ledger.farmer_id = order.agri_farmer_id

            if order.currency_id:
                ledger.currency_id = order.currency_id

            if not ledger.debit_amount and order.amount_total:
                ledger.debit_amount = order.amount_total

    @api.onchange("mobile_payment_id")
    def _onchange_mobile_payment_id(self):
        for ledger in self:
            payment = ledger.mobile_payment_id
            if not payment:
                continue

            ledger.farmer_id = payment.farmer_id
            ledger.sale_order_id = payment.sale_order_id
            ledger.currency_id = payment.currency_id
            if not ledger.credit_amount:
                ledger.credit_amount = payment.amount

    @api.constrains("debit_amount", "credit_amount")
    def _check_amounts(self):
        for rec in self:
            if rec.debit_amount < 0 or rec.credit_amount < 0:
                raise ValidationError("Ledger amounts cannot be negative.")
            if rec.debit_amount == 0 and rec.credit_amount == 0:
                raise ValidationError("A credit ledger entry must have a debit amount, a credit amount, or both.")

    @api.constrains("farmer_id", "sale_order_id")
    def _check_sale_order_farmer_alignment(self):
        for ledger in self:
            order_farmer = ledger.sale_order_id.agri_farmer_id
            if order_farmer and ledger.farmer_id and order_farmer != ledger.farmer_id:
                raise ValidationError("The credit ledger farmer must match the farmer on the sale order.")

    @api.constrains("farmer_id", "mobile_payment_id")
    def _check_mobile_payment_farmer_alignment(self):
        for ledger in self:
            payment_farmer = ledger.mobile_payment_id.farmer_id
            if payment_farmer and ledger.farmer_id and payment_farmer != ledger.farmer_id:
                raise ValidationError("The credit ledger farmer must match the farmer on the mobile payment.")

    def action_update_state_from_balance(self):
        today = fields.Date.context_today(self)

        for ledger in self:
            if ledger.state == "written_off":
                continue

            if ledger.balance_amount <= 0:
                ledger.state = "paid"
            elif ledger.credit_amount > 0:
                ledger.state = "partially_paid"
            elif ledger.due_date and ledger.due_date < today:
                ledger.state = "overdue"
            else:
                ledger.state = "open"

    def action_mark_written_off(self):
        for ledger in self:
            if ledger.state == "paid":
                raise ValidationError("Paid ledger entries cannot be written off.")
            ledger.state = "written_off"

    def action_reset_to_open(self):
        for ledger in self:
            if ledger.state == "written_off":
                raise ValidationError("Written-off ledger entries cannot be reset directly.")
            ledger.state = "open"

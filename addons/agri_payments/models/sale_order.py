from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    agri_mobile_payment_ids = fields.One2many(
        "agri.mobile.payment",
        "sale_order_id",
        string="Agri Mobile Payments",
    )
    agri_credit_ledger_ids = fields.One2many(
        "agri.credit.ledger",
        "sale_order_id",
        string="Agri Credit Ledger",
    )

    agri_mobile_payment_count = fields.Integer(compute="_compute_agri_payment_credit_summary")
    agri_credit_ledger_count = fields.Integer(compute="_compute_agri_payment_credit_summary")

    agri_payment_total = fields.Monetary(
        compute="_compute_agri_payment_credit_summary",
        currency_field="currency_id",
    )
    agri_reconciled_payment_total = fields.Monetary(
        compute="_compute_agri_payment_credit_summary",
        currency_field="currency_id",
    )
    agri_credit_debit_total = fields.Monetary(
        compute="_compute_agri_payment_credit_summary",
        currency_field="currency_id",
    )
    agri_credit_paid_total = fields.Monetary(
        compute="_compute_agri_payment_credit_summary",
        currency_field="currency_id",
    )
    agri_credit_balance_total = fields.Monetary(
        compute="_compute_agri_payment_credit_summary",
        currency_field="currency_id",
    )

    agri_payment_status = fields.Selection(
        [
            ("no_amount", "No Amount"),
            ("unpaid", "Unpaid"),
            ("partially_paid", "Partially Paid"),
            ("paid", "Paid"),
            ("credit_open", "Credit Open"),
        ],
        compute="_compute_agri_payment_credit_summary",
        string="Agri Payment Status",
    )

    @api.depends(
        "amount_total",
        "agri_mobile_payment_ids.amount",
        "agri_mobile_payment_ids.state",
        "agri_credit_ledger_ids.debit_amount",
        "agri_credit_ledger_ids.credit_amount",
        "agri_credit_ledger_ids.balance_amount",
        "agri_credit_ledger_ids.state",
    )
    def _compute_agri_payment_credit_summary(self):
        for order in self:
            payments = order.agri_mobile_payment_ids
            reconciled_payments = payments.filtered(lambda p: p.state == "reconciled")
            ledgers = order.agri_credit_ledger_ids.filtered(lambda l: l.state != "written_off")

            payment_total = sum(payments.mapped("amount"))
            reconciled_total = sum(reconciled_payments.mapped("amount"))
            debit_total = sum(ledgers.mapped("debit_amount"))
            credit_total = sum(ledgers.mapped("credit_amount"))
            balance_total = sum(ledgers.mapped("balance_amount"))

            order.agri_mobile_payment_count = len(payments)
            order.agri_credit_ledger_count = len(order.agri_credit_ledger_ids)
            order.agri_payment_total = payment_total
            order.agri_reconciled_payment_total = reconciled_total
            order.agri_credit_debit_total = debit_total
            order.agri_credit_paid_total = credit_total
            order.agri_credit_balance_total = balance_total

            if order.amount_total <= 0:
                order.agri_payment_status = "no_amount"
            elif reconciled_total >= order.amount_total:
                order.agri_payment_status = "paid"
            elif reconciled_total > 0:
                order.agri_payment_status = "partially_paid"
            elif balance_total > 0:
                order.agri_payment_status = "credit_open"
            else:
                order.agri_payment_status = "unpaid"

    def _agri_credit_sale_modes(self):
        return ("credit", "mixed")

    def _default_credit_due_date(self):
        self.ensure_one()
        base_date = fields.Date.context_today(self)
        return base_date + timedelta(days=30)

    def _credit_debit_ledger_domain(self):
        self.ensure_one()
        return [
            ("sale_order_id", "=", self.id),
            ("mobile_payment_id", "=", False),
            ("debit_amount", ">", 0),
        ]

    def _ensure_credit_ledger_for_order(self):
        Ledger = self.env["agri.credit.ledger"]

        for order in self:
            if order.agri_order_mode not in order._agri_credit_sale_modes():
                continue

            if order.amount_total <= 0:
                continue

            if not order.agri_farmer_id:
                raise ValidationError("A farmer is required before creating credit ledger entries for agri credit sales.")

            ledger = Ledger.search(order._credit_debit_ledger_domain(), limit=1)

            vals = {
                "farmer_id": order.agri_farmer_id.id,
                "sale_order_id": order.id,
                "debit_amount": order.amount_total,
                "credit_amount": 0.0,
                "currency_id": order.currency_id.id,
                "due_date": order._default_credit_due_date(),
                "notes": "Auto-created from agri sale order confirmation.",
            }

            if ledger:
                ledger.write(vals)
            else:
                ledger = Ledger.create(vals)

            ledger.action_update_state_from_balance()

    def action_confirm(self):
        result = super().action_confirm()
        self._ensure_credit_ledger_for_order()
        return result

    def action_view_agri_mobile_payments(self):
        self.ensure_one()
        action = self.env.ref("agri_payments.action_agri_mobile_payment").read()[0]
        action["domain"] = [("sale_order_id", "=", self.id)]
        action["context"] = {
            "default_sale_order_id": self.id,
            "default_farmer_id": self.agri_farmer_id.id,
            "default_amount": self.amount_total,
        }
        return action

    def action_view_agri_credit_ledgers(self):
        self.ensure_one()
        action = self.env.ref("agri_payments.action_agri_credit_ledger").read()[0]
        action["domain"] = [("sale_order_id", "=", self.id)]
        action["context"] = {
            "default_sale_order_id": self.id,
            "default_farmer_id": self.agri_farmer_id.id,
            "default_debit_amount": self.amount_total,
        }
        return action

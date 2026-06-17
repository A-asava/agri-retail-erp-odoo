from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriMobilePayment(models.Model):
    _inherit = "agri.mobile.payment"

    agri_accounting_event_ids = fields.One2many(
        "agri.accounting.event",
        "mobile_payment_id",
        string="Agri Accounting Events",
    )
    agri_accounting_event_count = fields.Integer(compute="_compute_agri_accounting_event_count")
    agri_accounting_state = fields.Selection(
        [
            ("no_event", "No Accounting Event"),
            ("blocked", "Accounting Blocked"),
            ("ready", "Ready for Posting"),
            ("posted", "Posted"),
            ("ignored", "Ignored"),
        ],
        compute="_compute_agri_accounting_state",
        store=True,
    )

    @api.depends("agri_accounting_event_ids")
    def _compute_agri_accounting_event_count(self):
        for payment in self:
            payment.agri_accounting_event_count = len(payment.agri_accounting_event_ids)

    @api.depends("agri_accounting_event_ids.processing_state")
    def _compute_agri_accounting_state(self):
        for payment in self:
            states = set(payment.agri_accounting_event_ids.mapped("processing_state"))
            if not states:
                payment.agri_accounting_state = "no_event"
            elif "posted" in states:
                payment.agri_accounting_state = "posted"
            elif "ready" in states:
                payment.agri_accounting_state = "ready"
            elif "blocked" in states:
                payment.agri_accounting_state = "blocked"
            elif states == {"ignored"}:
                payment.agri_accounting_state = "ignored"
            else:
                payment.agri_accounting_state = "no_event"

    def action_create_agri_accounting_event(self):
        Event = self.env["agri.accounting.event"]
        Config = self.env["agri.accounting.config"]

        for payment in self:
            if payment.state != "reconciled":
                raise ValidationError("Only reconciled mobile payments can create accounting bridge events.")

            idempotency_key = "MOBILE-PAYMENT:%s:RECONCILIATION" % payment.id
            event = Event.search([("idempotency_key", "=", idempotency_key)], limit=1)
            if not event:
                event = Event.create({
                    "event_type": "mobile_payment_reconciliation",
                    "company_id": self.env.company.id,
                    "config_id": Config.get_default_config(self.env.company).id,
                    "sale_order_id": payment.sale_order_id.id if payment.sale_order_id else False,
                    "mobile_payment_id": payment.id,
                    "amount": payment.amount,
                    "currency_id": payment.currency_id.id,
                    "notes": "Created as an accounting bridge event from a reconciled mobile payment.",
                })
            event.action_evaluate_readiness()

        return True

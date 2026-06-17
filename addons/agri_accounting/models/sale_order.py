from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    agri_accounting_event_ids = fields.One2many(
        "agri.accounting.event",
        "sale_order_id",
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
        for order in self:
            order.agri_accounting_event_count = len(order.agri_accounting_event_ids)

    @api.depends("agri_accounting_event_ids.processing_state")
    def _compute_agri_accounting_state(self):
        for order in self:
            states = set(order.agri_accounting_event_ids.mapped("processing_state"))
            if not states:
                order.agri_accounting_state = "no_event"
            elif "posted" in states:
                order.agri_accounting_state = "posted"
            elif "ready" in states:
                order.agri_accounting_state = "ready"
            elif "blocked" in states:
                order.agri_accounting_state = "blocked"
            elif states == {"ignored"}:
                order.agri_accounting_state = "ignored"
            else:
                order.agri_accounting_state = "no_event"

    def action_create_agri_accounting_event(self):
        Event = self.env["agri.accounting.event"]
        Config = self.env["agri.accounting.config"]

        for order in self:
            idempotency_key = "SALE:%s:INVOICE-CANDIDATE" % order.id
            event = Event.search([("idempotency_key", "=", idempotency_key)], limit=1)
            if not event:
                event = Event.create({
                    "event_type": "sale_invoice_candidate",
                    "company_id": order.company_id.id,
                    "config_id": Config.get_default_config(order.company_id).id,
                    "sale_order_id": order.id,
                    "amount": order.amount_total,
                    "currency_id": order.currency_id.id,
                    "notes": "Created as an accounting bridge event from an agri sale order.",
                })
            event.action_evaluate_readiness()

        return True

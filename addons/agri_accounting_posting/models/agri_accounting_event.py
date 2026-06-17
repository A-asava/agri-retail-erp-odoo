from odoo import api, fields, models


class AgriAccountingEvent(models.Model):
    _inherit = "agri.accounting.event"

    agri_posting_plan_ids = fields.One2many(
        "agri.accounting.posting.plan",
        "event_id",
        string="Posting Plans",
    )
    agri_posting_plan_count = fields.Integer(compute="_compute_agri_posting_plan_count")
    agri_posting_plan_state = fields.Selection(
        [
            ("no_plan", "No Posting Plan"),
            ("blocked", "Posting Blocked"),
            ("draft", "Draft Plan"),
            ("ready_for_posting", "Ready for Posting"),
            ("posted", "Posted"),
            ("cancelled", "Cancelled"),
        ],
        compute="_compute_agri_posting_plan_state",
        store=True,
    )

    @api.depends("agri_posting_plan_ids")
    def _compute_agri_posting_plan_count(self):
        for event in self:
            event.agri_posting_plan_count = len(event.agri_posting_plan_ids)

    @api.depends("agri_posting_plan_ids.state")
    def _compute_agri_posting_plan_state(self):
        for event in self:
            states = set(event.agri_posting_plan_ids.mapped("state"))
            if not states:
                event.agri_posting_plan_state = "no_plan"
            elif "posted" in states:
                event.agri_posting_plan_state = "posted"
            elif "ready_for_posting" in states:
                event.agri_posting_plan_state = "ready_for_posting"
            elif "blocked" in states:
                event.agri_posting_plan_state = "blocked"
            elif "draft" in states:
                event.agri_posting_plan_state = "draft"
            elif states == {"cancelled"}:
                event.agri_posting_plan_state = "cancelled"
            else:
                event.agri_posting_plan_state = "no_plan"

    def action_prepare_posting_plan(self):
        Rule = self.env["agri.accounting.posting.rule"]
        Plan = self.env["agri.accounting.posting.plan"]

        for event in self:
            idempotency_key = "ACCOUNTING-EVENT:%s:POSTING-PLAN" % event.id
            plan = Plan.search([("idempotency_key", "=", idempotency_key)], limit=1)
            rule = Rule.find_rule_for_event(event)

            vals = {
                "event_id": event.id,
                "rule_id": rule.id if rule else False,
                "journal_id": rule.journal_id.id if rule else False,
                "debit_account_id": rule.debit_account_id.id if rule else False,
                "credit_account_id": rule.credit_account_id.id if rule else False,
                "amount": event.amount,
                "currency_id": event.currency_id.id,
            }

            if plan:
                plan.write(vals)
            else:
                vals["idempotency_key"] = idempotency_key
                plan = Plan.create(vals)

            plan.action_evaluate_plan()

        return True

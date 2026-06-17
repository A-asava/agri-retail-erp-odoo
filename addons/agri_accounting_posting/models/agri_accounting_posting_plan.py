import json

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriAccountingPostingPlan(models.Model):
    _name = "agri.accounting.posting.plan"
    _description = "Agri Accounting Posting Plan"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc, id desc"

    name = fields.Char(compute="_compute_name", store=True)
    event_id = fields.Many2one(
        "agri.accounting.event",
        string="Accounting Bridge Event",
        required=True,
        ondelete="cascade",
        tracking=True,
    )
    rule_id = fields.Many2one("agri.accounting.posting.rule", ondelete="set null", tracking=True)
    company_id = fields.Many2one(related="event_id.company_id", store=True, readonly=True)
    event_type = fields.Selection(related="event_id.event_type", store=True, readonly=True)
    sale_order_id = fields.Many2one(related="event_id.sale_order_id", store=True, readonly=True)
    mobile_payment_id = fields.Many2one(related="event_id.mobile_payment_id", store=True, readonly=True)
    journal_id = fields.Many2one("account.journal", string="Target Journal", tracking=True)
    debit_account_id = fields.Many2one("account.account", string="Debit Account", tracking=True)
    credit_account_id = fields.Many2one("account.account", string="Credit Account", tracking=True)
    amount = fields.Monetary(currency_field="currency_id", required=True)
    currency_id = fields.Many2one("res.currency", required=True)
    idempotency_key = fields.Char(index=True, readonly=True)
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("blocked", "Blocked"),
            ("ready_for_posting", "Ready for Posting"),
            ("posted", "Posted"),
            ("cancelled", "Cancelled"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    processing_message = fields.Text()
    dry_run_move_values = fields.Text(readonly=True)
    account_move_id = fields.Many2one("account.move", string="Future Accounting Move", readonly=True, ondelete="set null")

    _sql_constraints = [
        (
            "agri_accounting_posting_plan_idempotency_unique",
            "unique(idempotency_key)",
            "Posting plan idempotency key must be unique.",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._set_idempotency_keys()
        return records

    def write(self, vals):
        result = super().write(vals)
        self._set_idempotency_keys()
        return result

    @api.depends("event_id", "rule_id")
    def _compute_name(self):
        for plan in self:
            event_name = plan.event_id.name or "Accounting Event"
            rule_name = plan.rule_id.name or "No Rule"
            plan.name = "%s / %s" % (event_name, rule_name)

    def _set_idempotency_keys(self):
        for plan in self:
            if plan.idempotency_key or not plan.event_id:
                continue
            plan.idempotency_key = "ACCOUNTING-EVENT:%s:POSTING-PLAN" % plan.event_id.id

    def _missing_required_components(self):
        self.ensure_one()
        missing = []
        if not self.rule_id:
            missing.append("posting rule")
        if not self.journal_id:
            missing.append("target journal")
        if not self.debit_account_id:
            missing.append("debit account")
        if not self.credit_account_id:
            missing.append("credit account")
        if self.amount <= 0:
            missing.append("positive amount")
        return missing

    def action_evaluate_plan(self):
        for plan in self:
            missing = plan._missing_required_components()
            if missing:
                plan.state = "blocked"
                plan.processing_message = "Posting plan is blocked. Missing: %s." % ", ".join(missing)
            else:
                plan.state = "ready_for_posting"
                plan.processing_message = "Posting plan is ready for future account.move posting. No move has been created."
                plan.action_generate_dry_run_values()
        return True

    def action_generate_dry_run_values(self):
        for plan in self:
            dry_run = {
                "move_type": "entry",
                "journal_id": plan.journal_id.id if plan.journal_id else False,
                "ref": plan.event_id.name,
                "line_ids": [
                    {
                        "name": plan.rule_id.debit_label if plan.rule_id else "Agri debit line",
                        "account_id": plan.debit_account_id.id if plan.debit_account_id else False,
                        "debit": plan.amount,
                        "credit": 0.0,
                    },
                    {
                        "name": plan.rule_id.credit_label if plan.rule_id else "Agri credit line",
                        "account_id": plan.credit_account_id.id if plan.credit_account_id else False,
                        "debit": 0.0,
                        "credit": plan.amount,
                    },
                ],
            }
            plan.dry_run_move_values = json.dumps(dry_run, indent=2, sort_keys=True)
        return True

    def action_cancel(self):
        for plan in self:
            if plan.account_move_id:
                raise ValidationError("A plan linked to an accounting move cannot be cancelled here.")
            plan.state = "cancelled"
            plan.processing_message = "Posting plan was cancelled before formal posting."
        return True

    def action_reset_to_draft(self):
        for plan in self:
            if plan.account_move_id:
                raise ValidationError("A plan linked to an accounting move cannot be reset here.")
            plan.state = "draft"
            plan.processing_message = False
        return True

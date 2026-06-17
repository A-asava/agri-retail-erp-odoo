from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriAccountingPostingRule(models.Model):
    _name = "agri.accounting.posting.rule"
    _description = "Agri Accounting Posting Rule"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, id"

    name = fields.Char(required=True, tracking=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    event_type = fields.Selection(
        [
            ("sale_invoice_candidate", "Sale Invoice Candidate"),
            ("mobile_payment_reconciliation", "Mobile Payment Reconciliation"),
            ("credit_receivable_signal", "Credit Receivable Signal"),
            ("manual_review", "Manual Review"),
        ],
        required=True,
        tracking=True,
    )
    payment_provider_filter = fields.Selection(
        [
            ("any", "Any Provider"),
            ("mpesa", "M-Pesa"),
            ("airtel", "Airtel Money"),
            ("bank", "Bank"),
            ("other", "Other"),
        ],
        default="any",
        required=True,
        tracking=True,
        help="Used only for mobile-payment reconciliation events.",
    )
    adapter_profile_id = fields.Many2one(
        "agri.accounting.adapter.profile",
        string="Adapter Profile",
        ondelete="set null",
        tracking=True,
    )
    engine_candidate_id = fields.Many2one(
        related="adapter_profile_id.engine_candidate_id",
        string="Accounting Engine",
        readonly=True,
        store=True,
    )
    journal_id = fields.Many2one(
        "account.journal",
        string="Target Journal",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
    )
    debit_account_id = fields.Many2one(
        "account.account",
        string="Debit Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    credit_account_id = fields.Many2one(
        "account.account",
        string="Credit Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    debit_label = fields.Char(default="Agri debit line")
    credit_label = fields.Char(default="Agri credit line")
    allow_auto_post = fields.Boolean(
        default=False,
        tracking=True,
        help="Reserved for a later milestone. It cannot be enabled until the rule is fully mapped.",
    )
    readiness_state = fields.Selection(
        [
            ("missing_mapping", "Missing Mapping"),
            ("ready_for_review", "Ready for Review"),
            ("ready_for_dry_run", "Ready for Dry Run"),
        ],
        compute="_compute_readiness",
        store=True,
    )
    readiness_message = fields.Text(compute="_compute_readiness", store=True)

    @api.depends("journal_id", "debit_account_id", "credit_account_id", "adapter_profile_id")
    def _compute_readiness(self):
        for rule in self:
            missing = rule._missing_required_components()
            if missing:
                rule.readiness_state = "missing_mapping"
                rule.readiness_message = "Missing posting mapping: %s." % ", ".join(missing)
            elif not rule.adapter_profile_id:
                rule.readiness_state = "ready_for_review"
                rule.readiness_message = "Core debit/credit/journal mapping exists, but no adapter profile is selected."
            else:
                rule.readiness_state = "ready_for_dry_run"
                rule.readiness_message = "Rule is ready to generate dry-run posting plans. Formal posting remains disabled."

    @api.constrains("allow_auto_post", "journal_id", "debit_account_id", "credit_account_id")
    def _check_auto_post_requires_complete_mapping(self):
        for rule in self:
            if rule.allow_auto_post and rule._missing_required_components():
                raise ValidationError("Auto-post cannot be enabled until journal, debit account, and credit account are mapped.")

    @api.constrains("debit_account_id", "credit_account_id")
    def _check_debit_credit_are_different(self):
        for rule in self:
            if rule.debit_account_id and rule.credit_account_id and rule.debit_account_id == rule.credit_account_id:
                raise ValidationError("Debit and credit accounts must be different.")

    def _missing_required_components(self):
        self.ensure_one()
        missing = []
        if not self.journal_id:
            missing.append("target journal")
        if not self.debit_account_id:
            missing.append("debit account")
        if not self.credit_account_id:
            missing.append("credit account")
        return missing

    def _matches_event(self, event):
        self.ensure_one()
        if not self.active or self.company_id != event.company_id or self.event_type != event.event_type:
            return False
        if self.event_type == "mobile_payment_reconciliation":
            provider = event.mobile_payment_id.provider if event.mobile_payment_id else False
            return self.payment_provider_filter in ("any", provider)
        return True

    @api.model
    def find_rule_for_event(self, event):
        candidates = self.search([
            ("active", "=", True),
            ("company_id", "=", event.company_id.id),
            ("event_type", "=", event.event_type),
        ])
        for rule in candidates:
            if rule._matches_event(event):
                return rule
        return self.browse()

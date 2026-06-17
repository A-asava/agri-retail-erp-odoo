from odoo import api, fields, models


class AgriAccountingConfig(models.Model):
    _name = "agri.accounting.config"
    _description = "Agri Accounting Configuration"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "company_id, name"

    name = fields.Char(required=True, tracking=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    receivable_account_id = fields.Many2one(
        "account.account",
        string="Credit Receivable Account",
        tracking=True,
        domain="[('deprecated', '=', False)]",
        help="Account that should eventually receive farmer credit receivable postings.",
    )
    revenue_account_id = fields.Many2one(
        "account.account",
        string="Agri Revenue Account",
        tracking=True,
        domain="[('deprecated', '=', False)]",
        help="Default income account for agri input sales when formal posting is enabled.",
    )
    cash_journal_id = fields.Many2one(
        "account.journal",
        string="Cash Journal",
        tracking=True,
        domain="[('type', 'in', ['cash', 'bank'])]",
    )
    mpesa_journal_id = fields.Many2one(
        "account.journal",
        string="M-Pesa Journal",
        tracking=True,
        domain="[('type', 'in', ['cash', 'bank'])]",
    )
    airtel_journal_id = fields.Many2one(
        "account.journal",
        string="Airtel Money Journal",
        tracking=True,
        domain="[('type', 'in', ['cash', 'bank'])]",
    )
    credit_journal_id = fields.Many2one(
        "account.journal",
        string="Credit Journal",
        tracking=True,
        domain="[('type', 'in', ['sale', 'general'])]",
    )
    readiness_state = fields.Selection(
        [
            ("missing_config", "Missing Configuration"),
            ("ready_for_review", "Ready for Accounting Review"),
            ("ready_for_posting", "Ready for Posting"),
        ],
        compute="_compute_readiness",
        store=True,
    )
    readiness_message = fields.Text(compute="_compute_readiness", store=True)

    @api.depends(
        "receivable_account_id",
        "revenue_account_id",
        "cash_journal_id",
        "mpesa_journal_id",
        "airtel_journal_id",
        "credit_journal_id",
    )
    def _compute_readiness(self):
        for config in self:
            missing = config._missing_required_components()
            partial_components = [
                config.receivable_account_id,
                config.revenue_account_id,
                config.cash_journal_id,
                config.mpesa_journal_id,
                config.airtel_journal_id,
                config.credit_journal_id,
            ]

            if not any(partial_components):
                config.readiness_state = "missing_config"
                config.readiness_message = (
                    "No accounting accounts or journals have been mapped yet. "
                    "Use this profile to document the required chart-of-accounts and journal setup before posting."
                )
            elif missing:
                config.readiness_state = "ready_for_review"
                config.readiness_message = "Partial accounting mapping exists. Missing: %s." % ", ".join(missing)
            else:
                config.readiness_state = "ready_for_posting"
                config.readiness_message = "All core agri accounting accounts and journals are mapped."

    def _missing_required_components(self):
        self.ensure_one()
        missing = []
        if not self.receivable_account_id:
            missing.append("credit receivable account")
        if not self.revenue_account_id:
            missing.append("agri revenue account")
        if not self.cash_journal_id:
            missing.append("cash journal")
        if not self.mpesa_journal_id:
            missing.append("M-Pesa journal")
        if not self.airtel_journal_id:
            missing.append("Airtel Money journal")
        if not self.credit_journal_id:
            missing.append("credit journal")
        return missing

    @api.model
    def get_default_config(self, company=False):
        company = company or self.env.company
        return self.search([
            ("company_id", "=", company.id),
            ("active", "=", True),
        ], order="id", limit=1)

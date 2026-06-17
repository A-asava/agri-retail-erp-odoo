from odoo import api, fields, models


class AgriAccountingAdapterProfile(models.Model):
    _name = "agri.accounting.adapter.profile"
    _description = "Agri Accounting Adapter Profile"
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
    candidate_id = fields.Many2one(
        "agri.accounting.engine.candidate",
        string="Accounting Engine Candidate",
        tracking=True,
    )
    evaluation_id = fields.Many2one(
        "agri.accounting.engine.evaluation",
        string="Engine Evaluation",
        tracking=True,
    )
    accounting_config_id = fields.Many2one(
        "agri.accounting.config",
        string="Accounting Bridge Configuration",
        tracking=True,
    )
    posting_mode = fields.Selection(
        [
            ("disabled", "Disabled"),
            ("bridge_only", "Bridge Events Only"),
            ("dry_run", "Dry Run"),
            ("formal_account_move", "Formal account.move Posting"),
            ("external_engine", "External Engine Adapter"),
        ],
        required=True,
        default="bridge_only",
        tracking=True,
    )
    adapter_state = fields.Selection(
        [
            ("blocked", "Blocked"),
            ("bridge_ready", "Bridge Ready"),
            ("evaluation_required", "Evaluation Required"),
            ("posting_ready", "Posting Ready"),
        ],
        compute="_compute_adapter_state",
        store=True,
    )
    readiness_message = fields.Text(compute="_compute_adapter_state", store=True)
    allow_formal_posting = fields.Boolean(
        default=False,
        tracking=True,
        help="Guardrail flag. Formal posting remains disabled until a candidate is fully adopted and tested.",
    )
    notes = fields.Text()

    @api.depends(
        "posting_mode",
        "candidate_id",
        "evaluation_id.evaluation_stage",
        "accounting_config_id.readiness_state",
        "allow_formal_posting",
    )
    def _compute_adapter_state(self):
        for profile in self:
            if profile.posting_mode == "disabled":
                profile.adapter_state = "blocked"
                profile.readiness_message = "Accounting adapter is disabled."
                continue

            if profile.posting_mode == "bridge_only":
                profile.adapter_state = "bridge_ready"
                profile.readiness_message = "Bridge events are enabled; formal posting is intentionally disabled."
                continue

            if not profile.candidate_id or not profile.evaluation_id:
                profile.adapter_state = "evaluation_required"
                profile.readiness_message = "Select and evaluate an accounting engine before enabling this adapter mode."
                continue

            if profile.evaluation_id.evaluation_stage != "adopted":
                profile.adapter_state = "evaluation_required"
                profile.readiness_message = "Accounting engine has not been adopted for this company."
                continue

            if not profile.accounting_config_id or profile.accounting_config_id.readiness_state != "ready_for_posting":
                profile.adapter_state = "blocked"
                profile.readiness_message = "Accounting configuration is not ready for posting."
                continue

            if not profile.allow_formal_posting:
                profile.adapter_state = "blocked"
                profile.readiness_message = "Formal posting guardrail is still disabled."
                continue

            profile.adapter_state = "posting_ready"
            profile.readiness_message = "Adapter is ready for the future formal posting milestone."

    def action_disable_formal_posting(self):
        for profile in self:
            profile.allow_formal_posting = False

    def action_enable_dry_run(self):
        for profile in self:
            profile.posting_mode = "dry_run"
            profile.allow_formal_posting = False

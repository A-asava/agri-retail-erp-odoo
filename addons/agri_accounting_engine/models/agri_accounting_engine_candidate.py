from odoo import api, fields, models


class AgriAccountingEngineCandidate(models.Model):
    _name = "agri.accounting.engine.candidate"
    _description = "Agri Accounting Engine Candidate"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence, name"

    name = fields.Char(required=True, tracking=True)
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    engine_key = fields.Selection(
        [
            ("odoo_enterprise", "Odoo Enterprise Accounting"),
            ("oca", "OCA Accounting Modules"),
            ("cybrosys", "Cybrosys Full Accounting Kit"),
            ("native_account_move", "Native account.move Bridge"),
            ("custom", "Custom / Other Engine"),
        ],
        required=True,
        tracking=True,
    )
    engine_category = fields.Selection(
        [
            ("official", "Official Odoo"),
            ("community", "Community / OCA"),
            ("third_party", "Third Party"),
            ("custom", "Custom Internal"),
        ],
        required=True,
        default="custom",
        tracking=True,
    )
    install_strategy = fields.Selection(
        [
            ("enterprise_subscription", "Enterprise Subscription"),
            ("external_addons_path", "External Addons Path"),
            ("native_dependency", "Native Odoo Dependency"),
            ("custom_adapter", "Custom Adapter"),
        ],
        required=True,
        default="custom_adapter",
        tracking=True,
    )
    community_edition_fit = fields.Selection(
        [
            ("unknown", "Unknown"),
            ("strong", "Strong"),
            ("possible", "Possible with Review"),
            ("weak", "Weak / Risky"),
            ("not_applicable", "Not Applicable"),
        ],
        required=True,
        default="unknown",
        tracking=True,
    )
    license_review_state = fields.Selection(
        [
            ("not_reviewed", "Not Reviewed"),
            ("review_required", "Review Required"),
            ("approved_for_internal_use", "Approved for Internal Use"),
            ("blocked", "Blocked"),
        ],
        required=True,
        default="review_required",
        tracking=True,
    )
    risk_level = fields.Selection(
        [
            ("low", "Low"),
            ("medium", "Medium"),
            ("high", "High"),
        ],
        required=True,
        default="medium",
        tracking=True,
    )
    dependency_notes = fields.Text()
    accounting_scope = fields.Text()
    evaluation_policy = fields.Text(
        default=(
            "Do not adopt this engine until installation, licensing, security, upgrade, "
            "journal/account mapping, and posting workflow tests are complete."
        )
    )
    evaluation_count = fields.Integer(compute="_compute_evaluation_count")

    _sql_constraints = [
        (
            "agri_accounting_engine_candidate_key_unique",
            "unique(engine_key)",
            "Each accounting engine candidate key must be unique.",
        ),
    ]

    @api.depends("engine_key")
    def _compute_evaluation_count(self):
        Evaluation = self.env["agri.accounting.engine.evaluation"]
        for candidate in self:
            candidate.evaluation_count = Evaluation.search_count([("candidate_id", "=", candidate.id)])

    def action_open_evaluations(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Accounting Engine Evaluations",
            "res_model": "agri.accounting.engine.evaluation",
            "view_mode": "list,form",
            "domain": [("candidate_id", "=", self.id)],
            "context": {"default_candidate_id": self.id},
        }

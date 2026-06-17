from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriAccountingEngineEvaluation(models.Model):
    _name = "agri.accounting.engine.evaluation"
    _description = "Agri Accounting Engine Evaluation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "company_id, candidate_id, create_date desc"

    name = fields.Char(compute="_compute_name", store=True)
    candidate_id = fields.Many2one(
        "agri.accounting.engine.candidate",
        required=True,
        ondelete="cascade",
        tracking=True,
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    evaluation_stage = fields.Selection(
        [
            ("not_started", "Not Started"),
            ("shortlisted", "Shortlisted"),
            ("sandbox_install", "Sandbox Install"),
            ("workflow_testing", "Workflow Testing"),
            ("adopted", "Adopted"),
            ("rejected", "Rejected"),
        ],
        required=True,
        default="not_started",
        tracking=True,
    )
    installation_result = fields.Selection(
        [
            ("not_checked", "Not Checked"),
            ("pass", "Pass"),
            ("warning", "Warning"),
            ("fail", "Fail"),
        ],
        default="not_checked",
        required=True,
        tracking=True,
    )
    license_result = fields.Selection(
        [
            ("not_checked", "Not Checked"),
            ("pass", "Pass"),
            ("warning", "Warning"),
            ("fail", "Fail"),
        ],
        default="not_checked",
        required=True,
        tracking=True,
    )
    security_result = fields.Selection(
        [
            ("not_checked", "Not Checked"),
            ("pass", "Pass"),
            ("warning", "Warning"),
            ("fail", "Fail"),
        ],
        default="not_checked",
        required=True,
        tracking=True,
    )
    posting_workflow_result = fields.Selection(
        [
            ("not_checked", "Not Checked"),
            ("pass", "Pass"),
            ("warning", "Warning"),
            ("fail", "Fail"),
        ],
        default="not_checked",
        required=True,
        tracking=True,
    )
    reporting_result = fields.Selection(
        [
            ("not_checked", "Not Checked"),
            ("pass", "Pass"),
            ("warning", "Warning"),
            ("fail", "Fail"),
        ],
        default="not_checked",
        required=True,
        tracking=True,
    )
    upgrade_result = fields.Selection(
        [
            ("not_checked", "Not Checked"),
            ("pass", "Pass"),
            ("warning", "Warning"),
            ("fail", "Fail"),
        ],
        default="not_checked",
        required=True,
        tracking=True,
    )
    decision_state = fields.Selection(
        [
            ("under_review", "Under Review"),
            ("shortlisted", "Shortlisted"),
            ("adopted", "Adopted"),
            ("rejected", "Rejected"),
        ],
        compute="_compute_decision_state",
        store=True,
    )
    readiness_score = fields.Integer(compute="_compute_readiness_score", store=True)
    blocker_notes = fields.Text()
    decision_summary = fields.Text()
    next_step = fields.Text()

    _sql_constraints = [
        (
            "agri_accounting_engine_evaluation_candidate_company_unique",
            "unique(candidate_id, company_id)",
            "Only one evaluation per accounting engine candidate and company is allowed.",
        ),
    ]

    @api.depends("candidate_id", "company_id")
    def _compute_name(self):
        for evaluation in self:
            candidate = evaluation.candidate_id.name or "Accounting Engine"
            company = evaluation.company_id.name or "Company"
            evaluation.name = "%s / %s" % (candidate, company)

    @api.depends("evaluation_stage")
    def _compute_decision_state(self):
        for evaluation in self:
            if evaluation.evaluation_stage == "adopted":
                evaluation.decision_state = "adopted"
            elif evaluation.evaluation_stage == "rejected":
                evaluation.decision_state = "rejected"
            elif evaluation.evaluation_stage == "shortlisted":
                evaluation.decision_state = "shortlisted"
            else:
                evaluation.decision_state = "under_review"

    @api.depends(
        "installation_result",
        "license_result",
        "security_result",
        "posting_workflow_result",
        "reporting_result",
        "upgrade_result",
    )
    def _compute_readiness_score(self):
        weights = {
            "pass": 2,
            "warning": 1,
            "not_checked": 0,
            "fail": -3,
        }
        for evaluation in self:
            fields_to_score = [
                evaluation.installation_result,
                evaluation.license_result,
                evaluation.security_result,
                evaluation.posting_workflow_result,
                evaluation.reporting_result,
                evaluation.upgrade_result,
            ]
            evaluation.readiness_score = sum(weights.get(value, 0) for value in fields_to_score)

    def _has_blocking_result(self):
        self.ensure_one()
        return "fail" in {
            self.installation_result,
            self.license_result,
            self.security_result,
            self.posting_workflow_result,
            self.reporting_result,
            self.upgrade_result,
        }

    def action_mark_shortlisted(self):
        for evaluation in self:
            if evaluation._has_blocking_result():
                raise ValidationError("A candidate with a failed evaluation item cannot be shortlisted.")
            evaluation.evaluation_stage = "shortlisted"
            evaluation.next_step = "Run sandbox installation and workflow tests before adoption."

    def action_mark_sandbox_install(self):
        for evaluation in self:
            if evaluation.evaluation_stage not in {"shortlisted", "sandbox_install", "workflow_testing"}:
                evaluation.evaluation_stage = "shortlisted"
            evaluation.evaluation_stage = "sandbox_install"
            evaluation.next_step = "Install the accounting engine in a separate branch and run module update plus full tests."

    def action_mark_workflow_testing(self):
        for evaluation in self:
            if evaluation.installation_result == "fail":
                raise ValidationError("Workflow testing cannot start while installation result is failed.")
            evaluation.evaluation_stage = "workflow_testing"
            evaluation.next_step = "Validate sale invoice, mobile payment, credit receivable, reporting, and rollback workflows."

    def action_mark_adopted(self):
        for evaluation in self:
            if evaluation._has_blocking_result():
                raise ValidationError("A candidate with a failed evaluation item cannot be adopted.")
            required = [
                evaluation.installation_result,
                evaluation.license_result,
                evaluation.security_result,
                evaluation.posting_workflow_result,
                evaluation.reporting_result,
                evaluation.upgrade_result,
            ]
            if any(value == "not_checked" for value in required):
                raise ValidationError("All evaluation items must be checked before adopting an accounting engine.")
            same_company_adopted = self.search([
                ("company_id", "=", evaluation.company_id.id),
                ("evaluation_stage", "=", "adopted"),
                ("id", "!=", evaluation.id),
            ])
            if same_company_adopted:
                raise ValidationError("Only one accounting engine can be adopted per company.")
            evaluation.evaluation_stage = "adopted"
            evaluation.next_step = "Create adapter-specific posting tests before enabling formal account.move posting."

    def action_mark_rejected(self):
        for evaluation in self:
            evaluation.evaluation_stage = "rejected"
            if not evaluation.decision_summary:
                evaluation.decision_summary = "Rejected during accounting engine evaluation."

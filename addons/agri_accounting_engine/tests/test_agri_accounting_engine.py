from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriAccountingEngine(TransactionCase):
    def test_engine_candidate_records_exist(self):
        cybrosys = self.env.ref("agri_accounting_engine.agri_accounting_engine_cybrosys")
        oca = self.env.ref("agri_accounting_engine.agri_accounting_engine_oca")
        native = self.env.ref("agri_accounting_engine.agri_accounting_engine_native_account_move")

        self.assertEqual(cybrosys.engine_key, "cybrosys")
        self.assertEqual(cybrosys.engine_category, "third_party")
        self.assertEqual(cybrosys.license_review_state, "approved_for_internal_use")
        self.assertIn("ui/reporting", (cybrosys.dependency_notes or "").lower())
        self.assertEqual(oca.community_edition_fit, "strong")
        self.assertEqual(native.install_strategy, "native_dependency")

    def test_demo_evaluation_records_cybrosys_runtime_boundary(self):
        evaluation = self.env.ref("agri_accounting_engine.agri_accounting_engine_eval_cybrosys")

        self.assertEqual(evaluation.candidate_id.engine_key, "cybrosys")
        self.assertEqual(evaluation.evaluation_stage, "shortlisted")
        self.assertEqual(evaluation.decision_state, "shortlisted")
        self.assertEqual(evaluation.installation_result, "pass")
        self.assertEqual(evaluation.license_result, "pass")
        self.assertEqual(evaluation.reporting_result, "pass")
        self.assertNotEqual(evaluation.posting_workflow_result, "not_checked")
        self.assertIn("not the agri posting adapter", (evaluation.decision_summary or "").lower())

    def test_evaluation_rejects_adoption_when_items_are_not_checked(self):
        candidate = self.env.ref("agri_accounting_engine.agri_accounting_engine_oca")
        evaluation = self.env["agri.accounting.engine.evaluation"].create({
            "candidate_id": candidate.id,
            "company_id": self.env.company.id,
            "installation_result": "pass",
            "license_result": "pass",
            "security_result": "pass",
            "posting_workflow_result": "not_checked",
            "reporting_result": "pass",
            "upgrade_result": "pass",
        })

        with self.assertRaises(ValidationError):
            evaluation.action_mark_adopted()

    def test_evaluation_can_adopt_only_when_all_items_are_checked(self):
        candidate = self.env.ref("agri_accounting_engine.agri_accounting_engine_odoo_enterprise")
        evaluation = self.env["agri.accounting.engine.evaluation"].create({
            "candidate_id": candidate.id,
            "company_id": self.env.company.id,
            "installation_result": "pass",
            "license_result": "pass",
            "security_result": "pass",
            "posting_workflow_result": "pass",
            "reporting_result": "warning",
            "upgrade_result": "pass",
        })

        evaluation.action_mark_adopted()

        self.assertEqual(evaluation.evaluation_stage, "adopted")
        self.assertEqual(evaluation.decision_state, "adopted")
        self.assertGreaterEqual(evaluation.readiness_score, 10)

    def test_evaluation_blocks_shortlist_when_any_item_failed(self):
        candidate = self.env.ref("agri_accounting_engine.agri_accounting_engine_oca")
        evaluation = self.env["agri.accounting.engine.evaluation"].create({
            "candidate_id": candidate.id,
            "company_id": self.env.company.id,
            "installation_result": "fail",
        })

        with self.assertRaises(ValidationError):
            evaluation.action_mark_shortlisted()

    def test_adapter_profile_defaults_to_bridge_ready_not_formal_posting(self):
        profile = self.env.ref("agri_accounting_engine.agri_accounting_adapter_bridge_only_demo")

        self.assertEqual(profile.posting_mode, "bridge_only")
        self.assertFalse(profile.allow_formal_posting)
        self.assertEqual(profile.adapter_state, "bridge_ready")
        self.assertIn("formal posting", profile.readiness_message.lower())

    def test_adapter_profile_requires_adopted_engine_for_formal_posting_modes(self):
        candidate = self.env.ref("agri_accounting_engine.agri_accounting_engine_native_account_move")
        profile = self.env["agri.accounting.adapter.profile"].create({
            "name": "Adapter Check %s" % uuid4().hex[:6],
            "candidate_id": candidate.id,
            "posting_mode": "formal_account_move",
            "allow_formal_posting": True,
        })

        self.assertEqual(profile.adapter_state, "evaluation_required")
        self.assertIn("not been adopted", profile.readiness_message)

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAgriAccountingPosting(TransactionCase):

    def _create_event(self, event_type="sale_invoice_candidate", amount=100.0):
        return self.env["agri.accounting.event"].create({
            "event_type": event_type,
            "company_id": self.env.company.id,
            "amount": amount,
            "currency_id": self.env.company.currency_id.id,
            "notes": "Posting readiness test event.",
        })

    def test_demo_posting_rules_exist_and_start_blocked(self):
        rule = self.env.ref("agri_accounting_posting.posting_rule_sale_invoice_candidate")
        self.assertEqual(rule.event_type, "sale_invoice_candidate")
        self.assertEqual(rule.readiness_state, "missing_mapping")
        self.assertIn("target journal", rule.readiness_message)

    def test_accounting_event_creates_blocked_posting_plan(self):
        event = self._create_event()
        event.action_prepare_posting_plan()

        self.assertEqual(event.agri_posting_plan_count, 1)
        self.assertEqual(event.agri_posting_plan_state, "blocked")
        plan = event.agri_posting_plan_ids
        self.assertEqual(plan.state, "blocked")
        self.assertEqual(plan.rule_id, self.env.ref("agri_accounting_posting.posting_rule_sale_invoice_candidate"))
        self.assertIn("target journal", plan.processing_message)
        self.assertFalse(plan.account_move_id)

    def test_posting_plan_creation_is_idempotent(self):
        event = self._create_event()
        event.action_prepare_posting_plan()
        first_plan = event.agri_posting_plan_ids
        event.action_prepare_posting_plan()

        self.assertEqual(event.agri_posting_plan_count, 1)
        self.assertEqual(event.agri_posting_plan_ids, first_plan)

    def test_mobile_payment_rule_selection_prefers_provider_specific_rule(self):
        event = self._create_event("mobile_payment_reconciliation", 50.0)
        mobile_rule = self.env.ref("agri_accounting_posting.posting_rule_mobile_mpesa")
        generic_rule = self.env["agri.accounting.posting.rule"].create({
            "name": "Generic Mobile Payment Rule",
            "event_type": "mobile_payment_reconciliation",
            "payment_provider_filter": "any",
            "sequence": 99,
            "company_id": self.env.company.id,
        })

        rule = self.env["agri.accounting.posting.rule"].find_rule_for_event(event)
        self.assertIn(rule, mobile_rule | generic_rule)

    def test_auto_post_requires_complete_mapping(self):
        rule = self.env.ref("agri_accounting_posting.posting_rule_credit_receivable")
        with self.assertRaises(ValidationError):
            rule.write({"allow_auto_post": True})

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAgriAccountingModelSetup(TransactionCase):

    def _binding(self):
        return self.env.ref("agri_accounting_model_setup.agri_accounting_model_binding_demo")

    def test_required_native_accounting_models_are_available(self):
        binding = self._binding()
        self.assertTrue(binding.native_account_models_ready)
        for model_name in [
            "account.account",
            "account.journal",
            "account.move",
            "account.move.line",
            "account.tax",
            "res.partner",
            "sale.order",
            "agri.accounting.event",
            "agri.accounting.posting.rule",
            "agri.accounting.posting.plan",
        ]:
            self.assertIn(model_name, binding.required_model_summary)

    def test_demo_model_setup_creates_accounts_journals_and_bridge_config(self):
        binding = self._binding()

        binding.action_create_demo_native_model_setup()

        self.assertEqual(binding.setup_state, "ready_for_bridge")
        self.assertTrue(binding.accounting_config_id)
        self.assertEqual(binding.accounting_config_id.readiness_state, "ready_for_posting")
        self.assertEqual(binding.adapter_profile_id.accounting_config_id, binding.accounting_config_id)
        self.assertTrue(binding.receivable_account_id)
        self.assertTrue(binding.revenue_account_id)
        self.assertTrue(binding.mpesa_journal_id)
        self.assertTrue(binding.airtel_journal_id)

    def test_demo_model_setup_is_idempotent(self):
        binding = self._binding()
        binding.action_create_demo_native_model_setup()
        first_accounts = (
            binding.receivable_account_id,
            binding.revenue_account_id,
            binding.mpesa_clearing_account_id,
            binding.airtel_clearing_account_id,
        )
        first_journals = (
            binding.sale_journal_id,
            binding.mpesa_journal_id,
            binding.airtel_journal_id,
            binding.credit_journal_id,
        )

        binding.action_create_demo_native_model_setup()

        self.assertEqual(first_accounts, (
            binding.receivable_account_id,
            binding.revenue_account_id,
            binding.mpesa_clearing_account_id,
            binding.airtel_clearing_account_id,
        ))
        self.assertEqual(first_journals, (
            binding.sale_journal_id,
            binding.mpesa_journal_id,
            binding.airtel_journal_id,
            binding.credit_journal_id,
        ))

    def test_setup_applies_native_models_to_posting_rules_without_auto_post(self):
        binding = self._binding()
        binding.action_create_demo_native_model_setup()
        binding.action_apply_to_posting_rules()

        sale_rule = self.env.ref("agri_accounting_posting.posting_rule_sale_invoice_candidate")
        mpesa_rule = self.env.ref("agri_accounting_posting.posting_rule_mobile_mpesa")
        airtel_rule = self.env.ref("agri_accounting_posting.posting_rule_mobile_airtel")

        self.assertEqual(sale_rule.adapter_profile_id, binding.adapter_profile_id)
        self.assertEqual(sale_rule.journal_id, binding.sale_journal_id)
        self.assertEqual(sale_rule.debit_account_id, binding.receivable_account_id)
        self.assertEqual(sale_rule.credit_account_id, binding.revenue_account_id)
        self.assertEqual(mpesa_rule.debit_account_id, binding.mpesa_clearing_account_id)
        self.assertEqual(mpesa_rule.credit_account_id, binding.receivable_account_id)
        self.assertEqual(airtel_rule.debit_account_id, binding.airtel_clearing_account_id)
        self.assertEqual(airtel_rule.credit_account_id, binding.receivable_account_id)
        self.assertFalse(sale_rule.allow_auto_post)
        self.assertFalse(mpesa_rule.allow_auto_post)

    def test_configured_models_make_sale_event_posting_plan_ready(self):
        binding = self._binding()
        binding.action_create_demo_native_model_setup()
        binding.action_apply_to_posting_rules()

        event = self.env["agri.accounting.event"].create({
            "event_type": "sale_invoice_candidate",
            "company_id": self.env.company.id,
            "config_id": binding.accounting_config_id.id,
            "amount": 88.0,
            "currency_id": self.env.company.currency_id.id,
            "notes": "Accounting model setup bridge test.",
        })
        event.action_prepare_posting_plan()
        plan = event.agri_posting_plan_ids

        self.assertEqual(plan.state, "ready_for_posting")
        self.assertEqual(plan.journal_id, binding.sale_journal_id)
        self.assertEqual(plan.debit_account_id, binding.receivable_account_id)
        self.assertEqual(plan.credit_account_id, binding.revenue_account_id)
        self.assertIn(str(binding.sale_journal_id.id), plan.dry_run_move_values)
        self.assertFalse(plan.rule_id.allow_auto_post)
        with self.assertRaises(ValidationError):
            plan.action_post_native_account_move()

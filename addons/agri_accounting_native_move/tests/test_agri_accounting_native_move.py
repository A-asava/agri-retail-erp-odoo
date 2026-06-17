from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestAgriAccountingNativeMove(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:6]}".upper()[:12]

    def _create_account(self, account_type, prefix):
        Account = self.env["account.account"]
        vals = {
            "name": "%s Account %s" % (prefix, uuid4().hex[:6]),
            "code": self._unique_code(prefix),
            "account_type": account_type,
        }
        if "company_ids" in Account._fields:
            vals["company_ids"] = [(6, 0, [self.env.company.id])]
        elif "company_id" in Account._fields:
            vals["company_id"] = self.env.company.id
        return Account.create(vals)

    def _create_journal(self):
        return self.env["account.journal"].create({
            "name": "Agri Native Posting Journal %s" % uuid4().hex[:6],
            "code": ("NJ" + uuid4().hex[:3]).upper(),
            "type": "general",
            "company_id": self.env.company.id,
        })

    def _create_ready_config(self, journal, receivable, revenue):
        return self.env["agri.accounting.config"].create({
            "name": "Native Move Ready Config %s" % uuid4().hex[:6],
            "company_id": self.env.company.id,
            "receivable_account_id": receivable.id,
            "revenue_account_id": revenue.id,
            "cash_journal_id": journal.id,
            "mpesa_journal_id": journal.id,
            "airtel_journal_id": journal.id,
            "credit_journal_id": journal.id,
        })

    def _create_posting_context(self):
        debit = self._create_account("asset_receivable", "ANREC")
        credit = self._create_account("income", "ANREV")
        journal = self._create_journal()
        config = self._create_ready_config(journal, debit, credit)
        native_candidate = self.env.ref("agri_accounting_engine.agri_accounting_engine_native_account_move")
        native_evaluation = self.env.ref("agri_accounting_native_move.agri_accounting_engine_eval_native_selected")
        profile = self.env["agri.accounting.adapter.profile"].create({
            "name": "Native Formal Adapter %s" % uuid4().hex[:6],
            "company_id": self.env.company.id,
            "candidate_id": native_candidate.id,
            "evaluation_id": native_evaluation.id,
            "accounting_config_id": config.id,
            "posting_mode": "formal_account_move",
            "allow_formal_posting": True,
        })
        rule = self.env["agri.accounting.posting.rule"].create({
            "name": "Native Posting Rule %s" % uuid4().hex[:6],
            "company_id": self.env.company.id,
            "event_type": "sale_invoice_candidate",
            "payment_provider_filter": "any",
            "sequence": 1,
            "adapter_profile_id": profile.id,
            "journal_id": journal.id,
            "debit_account_id": debit.id,
            "credit_account_id": credit.id,
            "debit_label": "Farmer receivable",
            "credit_label": "Agri revenue",
            "allow_auto_post": True,
        })
        event = self.env["agri.accounting.event"].create({
            "event_type": "sale_invoice_candidate",
            "company_id": self.env.company.id,
            "config_id": config.id,
            "amount": 125.0,
            "currency_id": self.env.company.currency_id.id,
            "notes": "Native move posting test.",
        })
        event.action_prepare_posting_plan()
        plan = event.agri_posting_plan_ids
        self.assertEqual(plan.rule_id, rule)
        self.assertEqual(plan.state, "ready_for_posting")
        return event, plan

    def test_native_account_move_engine_is_selected_but_guarded_by_default(self):
        evaluation = self.env.ref("agri_accounting_native_move.agri_accounting_engine_eval_native_selected")
        profile = self.env.ref("agri_accounting_native_move.agri_accounting_adapter_native_selected")

        self.assertEqual(evaluation.candidate_id.engine_key, "native_account_move")
        self.assertEqual(evaluation.evaluation_stage, "adopted")
        self.assertEqual(profile.posting_mode, "formal_account_move")
        self.assertFalse(profile.allow_formal_posting)
        self.assertNotEqual(profile.adapter_state, "posting_ready")

    def test_native_posting_requires_ready_plan(self):
        event = self.env["agri.accounting.event"].create({
            "event_type": "sale_invoice_candidate",
            "company_id": self.env.company.id,
            "amount": 50.0,
            "currency_id": self.env.company.currency_id.id,
        })
        event.action_prepare_posting_plan()
        plan = event.agri_posting_plan_ids

        with self.assertRaises(ValidationError):
            plan.action_post_native_account_move()

        self.assertFalse(plan.account_move_id)

    def test_ready_plan_posts_native_account_move_and_links_event(self):
        event, plan = self._create_posting_context()

        plan.action_post_native_account_move()

        self.assertEqual(plan.state, "posted")
        self.assertTrue(plan.account_move_id)
        self.assertEqual(plan.account_move_id.state, "posted")
        self.assertEqual(event.processing_state, "posted")
        self.assertEqual(event.account_move_id, plan.account_move_id)
        self.assertEqual(len(plan.account_move_id.line_ids), 2)

    def test_native_posting_is_idempotent_after_move_exists(self):
        event, plan = self._create_posting_context()
        plan.action_post_native_account_move()
        first_move = plan.account_move_id

        plan.action_post_native_account_move()

        self.assertEqual(plan.account_move_id, first_move)
        self.assertEqual(event.account_move_id, first_move)

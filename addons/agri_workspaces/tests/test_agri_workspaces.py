from odoo.tests.common import TransactionCase


class TestAgriWorkspaces(TransactionCase):
    def test_workspace_personas_are_registered(self):
        personas = self.env["agri.workspace.persona"].search([])
        codes = set(personas.mapped("code"))

        self.assertEqual(len(codes), 8)
        self.assertIn("PERSONA-ADMIN", codes)
        self.assertIn("PERSONA-OPS", codes)
        self.assertIn("PERSONA-DUKA", codes)
        self.assertIn("PERSONA-AGENT", codes)
        self.assertIn("PERSONA-INVENTORY", codes)
        self.assertIn("PERSONA-FINANCE", codes)
        self.assertIn("PERSONA-POS", codes)
        self.assertIn("PERSONA-REPORTING", codes)

    def test_new_operational_groups_exist(self):
        self.assertTrue(self.env.ref("agri_core.group_agri_inventory_officer"))
        self.assertTrue(self.env.ref("agri_core.group_agri_finance_officer"))
        self.assertTrue(self.env.ref("agri_core.group_agri_pos_cashier"))
        self.assertTrue(self.env.ref("agri_core.group_agri_reporting_user"))

    def test_role_workspace_actions_are_loaded(self):
        action_refs = [
            "agri_workspaces.action_agri_workspace_field_agent_farmers",
            "agri_workspaces.action_agri_workspace_duka_my_dukas",
            "agri_workspaces.action_agri_workspace_duka_sales",
            "agri_workspaces.action_agri_workspace_inventory_stockouts",
            "agri_workspaces.action_agri_workspace_finance_payments_to_reconcile",
            "agri_workspaces.action_agri_workspace_finance_open_credit",
            "agri_workspaces.action_agri_workspace_persona",
        ]

        for action_ref in action_refs:
            action = self.env.ref(action_ref)
            self.assertTrue(action)
            self.assertTrue(action.res_model)

    def test_scoped_duka_workspace_domains_use_current_user(self):
        duka_action = self.env.ref("agri_workspaces.action_agri_workspace_duka_my_dukas")
        farmer_action = self.env.ref("agri_workspaces.action_agri_workspace_duka_farmers")
        sales_action = self.env.ref("agri_workspaces.action_agri_workspace_duka_sales")

        self.assertIn("uid", duka_action.domain)
        self.assertIn("manager_user_id", duka_action.domain)
        self.assertIn("preferred_duka_id.manager_user_id", farmer_action.domain)
        self.assertIn("agri_duka_id.manager_user_id", sales_action.domain)

    def test_finance_workspace_domains_focus_on_reconciliation_and_open_credit(self):
        payment_action = self.env.ref("agri_workspaces.action_agri_workspace_finance_payments_to_reconcile")
        credit_action = self.env.ref("agri_workspaces.action_agri_workspace_finance_open_credit")

        self.assertIn("draft", payment_action.domain)
        self.assertIn("confirmed", payment_action.domain)
        self.assertIn("open", credit_action.domain)
        self.assertIn("overdue", credit_action.domain)

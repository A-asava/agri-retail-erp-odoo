from odoo.tests.common import TransactionCase


class TestAgriDemoAccess(TransactionCase):
    def test_demo_profiles_are_registered(self):
        profiles = self.env["agri.demo.user.profile"].search([])
        logins = set(profiles.mapped("login"))

        self.assertEqual(len(logins), 9)
        self.assertIn("admin.agri@example.com", logins)
        self.assertIn("operations.western@example.com", logins)
        self.assertIn("duka.kakamega@example.com", logins)
        self.assertIn("duka.bungoma@example.com", logins)
        self.assertIn("agent.kakamega@example.com", logins)
        self.assertIn("inventory.agri@example.com", logins)
        self.assertIn("finance.agri@example.com", logins)
        self.assertIn("cashier.kakamega@example.com", logins)
        self.assertIn("reports.agri@example.com", logins)

    def test_profiles_include_internal_user_and_primary_group(self):
        internal_group = self.env.ref("base.group_user")
        for profile in self.env["agri.demo.user.profile"].search([]):
            self.assertIn(internal_group, profile.group_ids)
            self.assertIn(profile.primary_group_id, profile.group_ids)
            self.assertEqual(profile.primary_group_id, profile.persona_id.primary_group_id)

    def test_admin_group_implies_broader_operational_groups(self):
        admin_group = self.env.ref("agri_core.group_agri_admin")
        implied = admin_group.implied_ids
        expected_groups = [
            self.env.ref("agri_core.group_agri_operations_manager"),
            self.env.ref("agri_core.group_agri_inventory_officer"),
            self.env.ref("agri_core.group_agri_finance_officer"),
            self.env.ref("agri_core.group_agri_pos_cashier"),
            self.env.ref("agri_core.group_agri_reporting_user"),
        ]
        for group in expected_groups:
            self.assertIn(group, implied)

    def test_create_demo_user_links_duka_manager_scope(self):
        profile = self.env.ref("agri_demo_access.profile_duka_kakamega")
        action = profile.action_create_or_update_user()
        user = self.env["res.users"].browse(action["res_id"])

        self.assertTrue(user.exists())
        self.assertEqual(user.login, "duka.kakamega@example.com")
        self.assertIn(self.env.ref("agri_core.group_agri_duka_manager"), user.groups_id)
        self.assertEqual(profile.duka_id.manager_user_id, user)
        self.assertEqual(profile.user_state, "created")

    def test_create_demo_user_links_field_agent_scope(self):
        profile = self.env.ref("agri_demo_access.profile_agent_kakamega")
        action = profile.action_create_or_update_user()
        user = self.env["res.users"].browse(action["res_id"])

        self.assertTrue(user.exists())
        self.assertEqual(user.login, "agent.kakamega@example.com")
        self.assertIn(self.env.ref("agri_core.group_agri_field_agent"), user.groups_id)
        self.assertEqual(profile.field_agent_id.user_id, user)

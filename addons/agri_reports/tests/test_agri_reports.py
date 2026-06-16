from uuid import uuid4

from odoo.tests.common import TransactionCase


class TestAgriReports(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _unique_phone(self):
        return "+2547%08d" % (uuid4().int % 100000000)

    def _create_region(self):
        return self.env["agri.region"].create({
            "name": f"Report Region {uuid4().hex[:6]}",
            "code": self._unique_code("RPTREG"),
        })

    def _create_duka(self, region):
        return self.env["agri.duka"].create({
            "name": f"Report Duka {uuid4().hex[:6]}",
            "code": self._unique_code("RPTDUKA"),
            "region_id": region.id,
            "status": "active",
        })

    def _create_farmer(self, region, duka):
        partner = self.env["res.partner"].create({
            "name": f"Report Farmer Partner {uuid4().hex[:6]}",
        })
        return self.env["agri.farmer"].create({
            "name": f"Report Farmer {uuid4().hex[:6]}",
            "farmer_code": self._unique_code("RPTFARM"),
            "phone": self._unique_phone(),
            "region_id": region.id,
            "preferred_duka_id": duka.id,
            "partner_id": partner.id,
            "status": "active",
            "credit_status": "eligible",
        })

    def test_report_template_exists(self):
        template = self.env.ref("agri_reports.report_farmer_purchase_history_document", raise_if_not_found=False)
        self.assertTrue(template)

    def test_operational_snapshot_action_exists(self):
        action = self.env.ref("agri_reports.action_agri_operational_snapshot", raise_if_not_found=False)
        self.assertTrue(action)

    def test_operational_snapshot_model_fields_are_registered(self):
        Snapshot = self.env["agri.operational.snapshot"]

        self.assertIn("farmer_count", Snapshot._fields)
        self.assertIn("stock_policy_count", Snapshot._fields)
        self.assertIn("sale_amount_total", Snapshot._fields)
        self.assertIn("pos_amount_total", Snapshot._fields)
        self.assertIn("mobile_payment_amount_total", Snapshot._fields)
        self.assertIn("credit_balance_total", Snapshot._fields)

    def test_operational_snapshot_counts_region_core_records(self):
        region = self._create_region()
        duka = self._create_duka(region)
        self._create_farmer(region, duka)

        snapshot = self.env["agri.operational.snapshot"].create({
            "name": "Test Snapshot",
            "report_date": "2026-06-16",
            "region_id": region.id,
            "duka_id": duka.id,
        })

        self.assertEqual(snapshot.duka_count, 1)
        self.assertEqual(snapshot.active_duka_count, 1)
        self.assertEqual(snapshot.farmer_count, 1)
        self.assertEqual(snapshot.active_farmer_count, 1)

    def test_operational_snapshot_refresh_returns_reload_action(self):
        snapshot = self.env["agri.operational.snapshot"].create({
            "name": "Refresh Snapshot",
        })

        action = snapshot.action_refresh()

        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(action["tag"], "reload")

    def test_operational_snapshot_drilldown_actions_return_window_actions(self):
        region = self._create_region()
        duka = self._create_duka(region)

        snapshot = self.env["agri.operational.snapshot"].create({
            "name": "Drilldown Snapshot",
            "report_date": "2026-06-16",
            "region_id": region.id,
            "duka_id": duka.id,
        })

        actions = [
            snapshot.action_view_farmers(),
            snapshot.action_view_dukas(),
            snapshot.action_view_stock_policies(),
            snapshot.action_view_stock_observations(),
            snapshot.action_view_sale_orders(),
            snapshot.action_view_pos_orders(),
            snapshot.action_view_mobile_payments(),
            snapshot.action_view_credit_ledger(),
        ]

        for action in actions:
            self.assertEqual(action["type"], "ir.actions.act_window")
            self.assertIn("domain", action)
            self.assertIn("res_model", action)

    def test_operational_snapshot_stockout_action_filters_stockout_observations(self):
        snapshot = self.env["agri.operational.snapshot"].create({
            "name": "Stockout Snapshot",
            "report_date": "2026-06-16",
        })

        action = snapshot.action_view_stockouts()

        self.assertIn(("observed_qty", "<=", 0), action["domain"])
        self.assertEqual(action["res_model"], "agri.duka.stock.observation")

    def test_operational_snapshot_reconciled_payment_action_filters_reconciled_state(self):
        snapshot = self.env["agri.operational.snapshot"].create({
            "name": "Payment Snapshot",
            "report_date": "2026-06-16",
        })

        action = snapshot.action_view_reconciled_mobile_payments()

        self.assertIn(("state", "=", "reconciled"), action["domain"])
        self.assertEqual(action["res_model"], "agri.mobile.payment")

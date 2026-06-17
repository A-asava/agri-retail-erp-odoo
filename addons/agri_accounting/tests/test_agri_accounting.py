from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriAccounting(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _create_region(self):
        return self.env["agri.region"].create({
            "name": f"Accounting Region {uuid4().hex[:6]}",
            "code": self._unique_code("ACCREG"),
        })

    def _create_duka(self, region):
        return self.env["agri.duka"].create({
            "name": f"Accounting Duka {uuid4().hex[:6]}",
            "code": self._unique_code("ACCDUKA"),
            "region_id": region.id,
            "status": "active",
        })

    def _create_farmer(self, region, duka):
        partner = self.env["res.partner"].create({
            "name": f"Accounting Farmer Partner {uuid4().hex[:6]}",
        })
        return self.env["agri.farmer"].create({
            "name": f"Accounting Farmer {uuid4().hex[:6]}",
            "farmer_code": self._unique_code("ACCFARM"),
            "phone": "0700000011",
            "region_id": region.id,
            "preferred_duka_id": duka.id,
            "partner_id": partner.id,
            "status": "active",
            "credit_status": "eligible",
        })

    def _create_order(self, farmer, duka):
        return self.env["sale.order"].create({
            "partner_id": farmer.partner_id.id,
            "agri_farmer_id": farmer.id,
            "agri_duka_id": duka.id,
        })

    def _create_payment(self, farmer, sale_order, amount=100.0):
        payment = self.env["agri.mobile.payment"].create({
            "provider": "mpesa",
            "reference": self._unique_code("ACCPAY"),
            "farmer_id": farmer.id,
            "sale_order_id": sale_order.id,
            "amount": amount,
        })
        payment.action_confirm()
        payment.action_reconcile()
        return payment

    def test_accounting_config_reports_missing_configuration(self):
        config = self.env["agri.accounting.config"].create({
            "name": "Minimal Accounting Config",
        })

        self.assertEqual(config.readiness_state, "missing_config")
        self.assertIn("No accounting", config.readiness_message)

    def test_demo_accounting_config_exists(self):
        config = self.env.ref("agri_accounting.agri_accounting_config_demo")

        self.assertTrue(config)
        self.assertEqual(config.readiness_state, "missing_config")

    def test_sale_order_creates_accounting_bridge_event_idempotently(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka)
        order = self._create_order(farmer, duka)

        order.action_create_agri_accounting_event()
        first_event = order.agri_accounting_event_ids

        order.action_create_agri_accounting_event()
        second_event = order.agri_accounting_event_ids

        self.assertEqual(len(first_event), 1)
        self.assertEqual(first_event, second_event)
        self.assertEqual(first_event.event_type, "sale_invoice_candidate")
        self.assertEqual(first_event.processing_state, "blocked")
        self.assertIn("accounting", first_event.readiness_message.lower())
        self.assertEqual(order.agri_accounting_state, "blocked")

    def test_reconciled_mobile_payment_creates_accounting_bridge_event(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka)
        order = self._create_order(farmer, duka)
        payment = self._create_payment(farmer, order, amount=150.0)

        payment.action_create_agri_accounting_event()
        event = payment.agri_accounting_event_ids

        self.assertEqual(len(event), 1)
        self.assertEqual(event.event_type, "mobile_payment_reconciliation")
        self.assertEqual(event.amount, payment.amount)
        self.assertEqual(event.sale_order_id, order)
        self.assertEqual(event.processing_state, "blocked")
        self.assertEqual(payment.agri_accounting_state, "blocked")

    def test_mobile_payment_accounting_event_requires_reconciled_state(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka)
        order = self._create_order(farmer, duka)
        payment = self.env["agri.mobile.payment"].create({
            "provider": "mpesa",
            "reference": self._unique_code("DRAFTPAY"),
            "farmer_id": farmer.id,
            "sale_order_id": order.id,
            "amount": 100.0,
        })

        with self.assertRaises(ValidationError):
            payment.action_create_agri_accounting_event()

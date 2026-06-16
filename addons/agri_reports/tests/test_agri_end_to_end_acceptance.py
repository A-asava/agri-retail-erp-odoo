from uuid import uuid4

from odoo import fields
from odoo.tests.common import TransactionCase


class TestAgriEndToEndAcceptance(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _unique_phone(self):
        return "+2547%08d" % (uuid4().int % 100000000)

    def _unit(self):
        return self.env.ref("uom.product_uom_unit")

    def _existing_odoo_product(self):
        product = self.env["product.product"].search([
            ("active", "=", True),
            ("sale_ok", "=", True),
        ], limit=1)
        self.assertTrue(product, "Expected at least one active saleable Odoo product fixture.")
        return product

    def _create_region(self):
        return self.env["agri.region"].create({
            "name": f"Acceptance Region {uuid4().hex[:6]}",
            "code": self._unique_code("ACCREG"),
        })

    def _create_duka(self, region):
        return self.env["agri.duka"].create({
            "name": f"Acceptance Duka {uuid4().hex[:6]}",
            "code": self._unique_code("ACCDUKA"),
            "region_id": region.id,
            "status": "active",
        })

    def _create_farmer(self, region, duka):
        partner = self.env["res.partner"].create({
            "name": f"Acceptance Farmer Partner {uuid4().hex[:6]}",
        })
        return self.env["agri.farmer"].create({
            "name": f"Acceptance Farmer {uuid4().hex[:6]}",
            "farmer_code": self._unique_code("ACCFARM"),
            "phone": self._unique_phone(),
            "region_id": region.id,
            "preferred_duka_id": duka.id,
            "partner_id": partner.id,
            "status": "active",
            "credit_status": "eligible",
        })

    def _create_input_category(self):
        return self.env["agri.input.category"].create({
            "name": f"Acceptance Input Category {uuid4().hex[:6]}",
            "code": self._unique_code("ACCCAT"),
            "input_type": "seed",
        })

    def _create_input_product(self, odoo_product, price=500.0):
        return self.env["agri.input.product"].create({
            "name": f"Acceptance Input Product {uuid4().hex[:6]}",
            "code": self._unique_code("ACCINP"),
            "category_id": self._create_input_category().id,
            "default_uom_id": self._unit().id,
            "package_size": 1.0,
            "package_uom_id": self._unit().id,
            "recommended_retail_price": price,
            "sale_ok": True,
            "inventory_tracking": True,
            "product_id": odoo_product.id,
        })

    def _create_stock_policy(self, duka, agri_input):
        return self.env["agri.stock.policy"].create({
            "duka_id": duka.id,
            "input_product_id": agri_input.id,
            "min_qty": 5.0,
            "max_qty": 100.0,
            "reorder_qty": 20.0,
        })

    def _create_stock_observation(self, duka, agri_input, observed_qty=50.0):
        return self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "input_product_id": agri_input.id,
            "observed_qty": observed_qty,
        })

    def test_full_agri_retail_credit_sale_payment_pos_and_report_flow(self):
        now = fields.Datetime.now()
        report_date = fields.Date.to_date(now)

        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka)

        odoo_product = self._existing_odoo_product()
        agri_input = self._create_input_product(odoo_product, price=500.0)

        stock_policy = self._create_stock_policy(duka, agri_input)
        stock_observation = self._create_stock_observation(duka, agri_input, observed_qty=50.0)

        self.assertEqual(stock_policy.input_product_id, agri_input)
        self.assertEqual(stock_observation.state, "normal")

        sale_order = self.env["sale.order"].create({
            "partner_id": farmer.partner_id.id,
            "agri_farmer_id": farmer.id,
            "agri_duka_id": duka.id,
            "agri_order_mode": "credit",
            "date_order": now,
        })

        sale_line = self.env["sale.order.line"].create({
            "order_id": sale_order.id,
            "agri_input_product_id": agri_input.id,
            "product_uom_qty": 2.0,
        })

        self.assertEqual(sale_line.product_id, odoo_product)
        self.assertEqual(sale_line.price_unit, 500.0)
        self.assertEqual(sale_order.agri_input_line_count, 1)
        self.assertEqual(sale_order.amount_total, 1000.0)

        sale_order.action_confirm()

        self.assertIn(sale_order.state, ("sale", "done"))
        self.assertEqual(sale_order.agri_payment_status, "credit_open")

        debit_ledger = self.env["agri.credit.ledger"].search([
            ("sale_order_id", "=", sale_order.id),
            ("debit_amount", ">", 0),
        ], limit=1)

        self.assertTrue(debit_ledger)
        self.assertEqual(debit_ledger.farmer_id, farmer)
        self.assertEqual(debit_ledger.balance_amount, sale_order.amount_total)

        payment = self.env["agri.mobile.payment"].create({
            "farmer_id": farmer.id,
            "sale_order_id": sale_order.id,
            "provider": "mpesa",
            "reference": self._unique_code("ACCPAY"),
            "amount": sale_order.amount_total,
            "payment_date": now,
        })

        payment.action_confirm()
        payment.action_reconcile()

        self.assertEqual(payment.state, "reconciled")
        self.assertEqual(sale_order.agri_payment_status, "paid")

        ledgers = self.env["agri.credit.ledger"].search([
            ("sale_order_id", "=", sale_order.id),
        ])
        self.assertEqual(sum(ledgers.mapped("balance_amount")), 0.0)

        pos_config = self.env["pos.config"].create({
            "name": f"Acceptance POS {uuid4().hex[:6]}",
            "agri_duka_id": duka.id,
        })

        self.assertEqual(pos_config.agri_duka_id, duka)
        self.assertEqual(pos_config.agri_region_id, region)

        pos_line = self.env["pos.order.line"].new({
            "product_id": odoo_product.id,
            "agri_input_product_id": agri_input.id,
            "qty": 1.0,
            "price_unit": 500.0,
        })
        pos_line._ensure_agri_input_inventory_available(duka)

        snapshot = self.env["agri.operational.snapshot"].create({
            "name": "Acceptance Operational Snapshot",
            "report_date": report_date,
            "region_id": region.id,
            "duka_id": duka.id,
        })

        self.assertEqual(snapshot.farmer_count, 1)
        self.assertEqual(snapshot.active_farmer_count, 1)
        self.assertEqual(snapshot.duka_count, 1)
        self.assertEqual(snapshot.active_duka_count, 1)

        self.assertEqual(snapshot.stock_policy_count, 1)
        self.assertGreaterEqual(snapshot.stock_observation_count, 1)
        self.assertEqual(snapshot.stockout_observation_count, 0)

        self.assertEqual(snapshot.sale_order_count, 1)
        self.assertEqual(snapshot.sale_amount_total, sale_order.amount_total)

        self.assertEqual(snapshot.mobile_payment_count, 1)
        self.assertEqual(snapshot.mobile_payment_amount_total, payment.amount)
        self.assertEqual(snapshot.reconciled_mobile_payment_amount_total, payment.amount)

        self.assertGreaterEqual(snapshot.credit_ledger_count, 2)
        self.assertEqual(snapshot.credit_balance_total, 0.0)
        self.assertEqual(snapshot.stock_health_status, "healthy")
        self.assertEqual(snapshot.credit_health_status, "clear")
        self.assertFalse(snapshot.attention_required)

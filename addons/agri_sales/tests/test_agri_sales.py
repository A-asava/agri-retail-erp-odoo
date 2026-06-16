from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriSales(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _create_region(self, prefix="SALREG"):
        return self.env["agri.region"].create({
            "name": f"Sales Region {uuid4().hex[:6]}",
            "code": self._unique_code(prefix),
        })

    def _create_duka(self, region, status="active", prefix="SALDUKA"):
        return self.env["agri.duka"].create({
            "name": f"Sales Duka {uuid4().hex[:6]}",
            "code": self._unique_code(prefix),
            "region_id": region.id,
            "status": status,
        })

    def _create_farmer(self, region, preferred_duka=None, status="active", credit_status="eligible", prefix="SALFARM"):
        partner = self.env["res.partner"].create({
            "name": f"Sales Farmer Partner {uuid4().hex[:6]}",
        })
        return self.env["agri.farmer"].create({
            "name": f"Sales Farmer {uuid4().hex[:6]}",
            "farmer_code": self._unique_code(prefix),
            "phone": "0700000002",
            "region_id": region.id,
            "preferred_duka_id": preferred_duka.id if preferred_duka else False,
            "partner_id": partner.id,
            "status": status,
            "credit_status": credit_status,
        })

    def _create_order(self, farmer=None, duka=None, **extra):
        partner = farmer.partner_id if farmer and farmer.partner_id else self.env["res.partner"].create({
            "name": f"Sales Customer {uuid4().hex[:6]}",
        })

        vals = {
            "partner_id": partner.id,
            "agri_farmer_id": farmer.id if farmer else False,
            "agri_duka_id": duka.id if duka else False,
        }
        vals.update(extra)
        return self.env["sale.order"].create(vals)

    def test_sale_order_can_reference_farmer_and_duka(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, preferred_duka=duka)

        order = self._create_order(farmer=farmer, duka=duka)

        self.assertEqual(order.agri_farmer_id, farmer)
        self.assertEqual(order.agri_duka_id, duka)
        self.assertEqual(order.agri_region_id, region)
        self.assertEqual(order.agri_farmer_status, "active")
        self.assertEqual(order.agri_farmer_credit_status, "eligible")

    def test_order_rejects_farmer_and_duka_region_mismatch(self):
        farmer_region = self._create_region("FR")
        duka_region = self._create_region("DR")
        duka = self._create_duka(duka_region)
        farmer = self._create_farmer(farmer_region)

        with self.assertRaises(ValidationError):
            self._create_order(farmer=farmer, duka=duka)

    def test_credit_order_requires_credit_eligible_or_limited_farmer(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, credit_status="not_assessed")

        with self.assertRaises(ValidationError):
            self._create_order(farmer=farmer, duka=duka, agri_order_mode="credit")

    def test_credit_order_rejects_blocked_farmer(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, credit_status="blocked")

        with self.assertRaises(ValidationError):
            self._create_order(farmer=farmer, duka=duka, agri_order_mode="credit")

    def test_mixed_order_rejects_blocked_farmer(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, credit_status="blocked")

        with self.assertRaises(ValidationError):
            self._create_order(farmer=farmer, duka=duka, agri_order_mode="mixed")

    def test_ready_for_pickup_requires_active_duka(self):
        region = self._create_region()
        duka = self._create_duka(region, status="suspended")
        farmer = self._create_farmer(region)

        order = self._create_order(farmer=farmer, duka=duka)

        with self.assertRaises(ValidationError):
            order.action_mark_ready_for_pickup()

    def test_fulfillment_flow_ready_collected(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region)

        order = self._create_order(farmer=farmer, duka=duka)

        order.action_mark_ready_for_pickup()
        self.assertEqual(order.agri_fulfillment_state, "ready_for_pickup")

        order.action_mark_collected()
        self.assertEqual(order.agri_fulfillment_state, "collected")

    def test_collected_requires_ready_for_pickup(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region)

        order = self._create_order(farmer=farmer, duka=duka)

        with self.assertRaises(ValidationError):
            order.action_mark_collected()

    def test_delivery_flow(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region)

        order = self._create_order(farmer=farmer, duka=duka)

        order.action_mark_delivery_planned()
        self.assertEqual(order.agri_fulfillment_state, "delivery_planned")

        order.action_mark_delivered()
        self.assertEqual(order.agri_fulfillment_state, "delivered")

    def test_cancelled_fulfillment_cannot_progress(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region)

        order = self._create_order(farmer=farmer, duka=duka)

        order.action_cancel_agri_fulfillment()
        self.assertEqual(order.agri_fulfillment_state, "cancelled")

        with self.assertRaises(ValidationError):
            order.action_mark_ready_for_pickup()

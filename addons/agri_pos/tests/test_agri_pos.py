from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriPos(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _create_region(self, prefix="POSREG"):
        return self.env["agri.region"].create({
            "name": f"POS Region {uuid4().hex[:6]}",
            "code": self._unique_code(prefix),
        })

    def _create_duka(self, region, status="active"):
        return self.env["agri.duka"].create({
            "name": f"POS Duka {uuid4().hex[:6]}",
            "code": self._unique_code("POSDUKA"),
            "region_id": region.id,
            "status": status,
        })

    def _create_farmer(self, region, duka=None, status="active"):
        partner = self.env["res.partner"].create({
            "name": f"POS Farmer Partner {uuid4().hex[:6]}",
        })
        return self.env["agri.farmer"].create({
            "name": f"POS Farmer {uuid4().hex[:6]}",
            "farmer_code": self._unique_code("POSFARM"),
            "phone": "0700000004",
            "region_id": region.id,
            "preferred_duka_id": duka.id if duka else False,
            "partner_id": partner.id,
            "status": status,
            "credit_status": "eligible",
        })

    def test_pos_config_can_link_active_duka(self):
        region = self._create_region()
        duka = self._create_duka(region)

        config = self.env["pos.config"].create({
            "name": f"Agri POS {uuid4().hex[:6]}",
            "agri_duka_id": duka.id,
        })

        self.assertEqual(config.agri_duka_id, duka)
        self.assertEqual(config.agri_region_id, region)
        self.assertEqual(config.agri_duka_status, "active")
        self.assertTrue(config.agri_enable_farmer_context)
        self.assertTrue(config.agri_allow_mobile_reference)

    def test_pos_config_rejects_suspended_duka_when_required(self):
        region = self._create_region()
        duka = self._create_duka(region, status="suspended")

        with self.assertRaises(ValidationError):
            self.env["pos.config"].create({
                "name": f"Suspended Agri POS {uuid4().hex[:6]}",
                "agri_duka_id": duka.id,
                "agri_require_active_duka": True,
            })

    def test_pos_config_can_allow_suspended_duka_when_requirement_disabled(self):
        region = self._create_region()
        duka = self._create_duka(region, status="suspended")

        config = self.env["pos.config"].create({
            "name": f"Suspended Allowed POS {uuid4().hex[:6]}",
            "agri_duka_id": duka.id,
            "agri_require_active_duka": False,
        })

        self.assertEqual(config.agri_duka_id, duka)

    def test_pos_order_agri_fields_are_registered(self):
        PosOrder = self.env["pos.order"]

        self.assertIn("agri_duka_id", PosOrder._fields)
        self.assertIn("agri_region_id", PosOrder._fields)
        self.assertIn("agri_farmer_id", PosOrder._fields)
        self.assertIn("agri_order_mode", PosOrder._fields)
        self.assertIn("agri_mobile_reference", PosOrder._fields)

    def test_pos_order_rejects_farmer_duka_region_mismatch(self):
        region_a = self._create_region("POSA")
        region_b = self._create_region("POSB")
        duka = self._create_duka(region_a)
        farmer = self._create_farmer(region_b)

        order = self.env["pos.order"].new({
            "agri_duka_id": duka.id,
            "agri_farmer_id": farmer.id,
        })

        with self.assertRaises(ValidationError):
            order._check_agri_farmer_duka_alignment()

    def test_pos_order_rejects_mobile_money_without_reference(self):
        order = self.env["pos.order"].new({
            "agri_order_mode": "mobile_money",
        })

        with self.assertRaises(ValidationError):
            order._check_agri_mobile_reference()

    def test_pos_order_accepts_and_normalizes_mobile_reference(self):
        order = self.env["pos.order"].new({
            "agri_order_mode": "mobile_money",
            "agri_mobile_reference": "  mpesa-pos-001  ",
        })

        order._check_agri_mobile_reference()

        self.assertEqual(order.agri_mobile_reference, "MPESA-POS-001")

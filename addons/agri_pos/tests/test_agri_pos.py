from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriPos(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _unique_phone(self):
        return "+2547%08d" % (uuid4().int % 100000000)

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
            "phone": self._unique_phone(),
            "region_id": region.id,
            "preferred_duka_id": duka.id if duka else False,
            "partner_id": partner.id,
            "status": status,
            "credit_status": "eligible",
        })

    def _existing_odoo_product(self, exclude_ids=None):
        exclude_ids = exclude_ids or []
        domain = [("active", "=", True), ("sale_ok", "=", True)]
        if exclude_ids:
            domain.append(("id", "not in", exclude_ids))

        product = self.env["product.product"].search(domain, limit=1)
        if not product:
            self.fail("Expected at least one active saleable Odoo product fixture.")
        return product

    def _create_input_category(self):
        Category = self.env["agri.input.category"]

        vals = {
            "name": f"POS Input Category {uuid4().hex[:6]}",
            "code": self._unique_code("POSCAT"),
        }

        if "input_type" in Category._fields:
            selection = Category._fields["input_type"].selection
            vals["input_type"] = selection[0][0] if selection else "seed"

        return Category.create(vals)

    def _create_input_product(self, product=None, price=250.0):
        Product = self.env["agri.input.product"]
        uom = self.env.ref("uom.product_uom_unit", raise_if_not_found=False)

        vals = {
            "name": f"POS Input Product {uuid4().hex[:6]}",
            "code": self._unique_code("POSINP"),
            "category_id": self._create_input_category().id,
        }

        if product:
            vals["product_id"] = product.id
        if "default_uom_id" in Product._fields and uom:
            vals["default_uom_id"] = uom.id
        if "package_uom_id" in Product._fields and uom:
            vals["package_uom_id"] = uom.id
        if "package_size" in Product._fields:
            vals["package_size"] = 1.0
        if "recommended_retail_price" in Product._fields:
            vals["recommended_retail_price"] = price
        if "seasonality" in Product._fields:
            selection = Product._fields["seasonality"].selection
            vals["seasonality"] = "all_year" if any(item[0] == "all_year" for item in selection) else selection[0][0]
        if "sale_ok" in Product._fields:
            vals["sale_ok"] = True
        if "inventory_tracking" in Product._fields:
            vals["inventory_tracking"] = True

        return Product.create(vals)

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
        self.assertIn("agri_input_line_count", PosOrder._fields)
        self.assertIn("agri_input_total_amount", PosOrder._fields)

    def test_pos_order_line_agri_fields_are_registered(self):
        PosLine = self.env["pos.order.line"]

        self.assertIn("agri_input_product_id", PosLine._fields)
        self.assertIn("agri_is_input_product", PosLine._fields)
        self.assertIn("agri_recommended_retail_price", PosLine._fields)
        self.assertIn("agri_duka_id", PosLine._fields)
        self.assertIn("agri_farmer_id", PosLine._fields)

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

    def test_pos_order_line_maps_odoo_product_to_agri_input_product(self):
        product = self._existing_odoo_product()
        agri_input = self._create_input_product(product=product, price=300.0)

        line = self.env["pos.order.line"].new({
            "product_id": product.id,
            "qty": 2.0,
            "price_unit": 300.0,
        })

        line._onchange_product_id_agri_input_product()

        self.assertEqual(line.agri_input_product_id, agri_input)
        self.assertTrue(line.agri_is_input_product)

    def test_pos_order_line_applies_agri_input_product_defaults(self):
        product = self._existing_odoo_product()
        agri_input = self._create_input_product(product=product, price=450.0)

        line = self.env["pos.order.line"].new({
            "agri_input_product_id": agri_input.id,
            "qty": 1.0,
            "price_unit": 0.0,
        })

        line._onchange_agri_input_product_id()

        self.assertEqual(line.product_id, product)
        self.assertEqual(line.price_unit, 450.0)

    def test_pos_order_line_rejects_mismatched_odoo_product(self):
        product = self._existing_odoo_product()
        other_product = self._existing_odoo_product(exclude_ids=[product.id])
        agri_input = self._create_input_product(product=product, price=300.0)

        line = self.env["pos.order.line"].new({
            "product_id": other_product.id,
            "agri_input_product_id": agri_input.id,
            "qty": 1.0,
            "price_unit": 300.0,
        })

        with self.assertRaises(ValidationError):
            line._check_agri_input_product_alignment()

from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriInputCatalog(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _unit(self):
        unit = self.env.ref("uom.product_uom_unit")
        self.assertTrue(unit)
        return unit

    def _create_category(self, input_type="seed"):
        return self.env["agri.input.category"].create({
            "name": "Catalog Test Category",
            "code": self._unique_code("CAT"),
            "input_type": input_type,
        })

    def _create_product(self, category, **extra):
        vals = {
            "name": "Catalog Test Product",
            "code": self._unique_code("PROD"),
            "category_id": category.id,
            "default_uom_id": self._unit().id,
            "package_size": 1.0,
            "package_uom_id": self._unit().id,
            "recommended_retail_price": 100.0,
        }
        vals.update(extra)
        return self.env["agri.input.product"].create(vals)

    def test_category_code_is_normalized(self):
        category = self.env["agri.input.category"].create({
            "name": "Seed Category",
            "code": f" seed{uuid4().hex[:6]} ",
            "input_type": "seed",
        })

        self.assertEqual(category.code, category.code.upper())
        self.assertFalse(category.code.startswith(" "))
        self.assertFalse(category.code.endswith(" "))

    def test_product_code_is_normalized(self):
        category = self._create_category()
        product = self.env["agri.input.product"].create({
            "name": "Hybrid Maize Seed",
            "code": f" maize{uuid4().hex[:6]} ",
            "category_id": category.id,
            "default_uom_id": self._unit().id,
            "package_size": 2.0,
            "package_uom_id": self._unit().id,
        })

        self.assertEqual(product.code, product.code.upper())
        self.assertFalse(product.code.startswith(" "))
        self.assertFalse(product.code.endswith(" "))

    def test_product_rejects_zero_package_size(self):
        category = self._create_category()

        with self.assertRaises(ValidationError):
            self._create_product(category, package_size=0.0)

    def test_product_rejects_negative_price(self):
        category = self._create_category()

        with self.assertRaises(ValidationError):
            self._create_product(category, recommended_retail_price=-1.0)

    def test_category_tracks_product_count(self):
        category = self._create_category()
        self._create_product(category)
        self._create_product(category)

        self.assertEqual(category.product_count, 2)

    def test_odoo_product_link_is_optional(self):
        category = self._create_category()
        product = self._create_product(category)

        self.assertFalse(product.product_id)
        self.assertFalse(product.has_odoo_product)
        self.assertIn(product.product_sync_status, ["ready_to_create", "blocked"])

    def test_product_sync_status_exposes_schema_readiness(self):
        category = self._create_category()
        agri_product = self._create_product(category)

        missing_columns = agri_product._missing_unmapped_required_product_template_columns()

        if missing_columns:
            self.assertEqual(agri_product.product_sync_status, "blocked")
            self.assertIn("Cannot safely create", agri_product.product_sync_message)
            self.assertIn("product_template", agri_product.product_sync_message)
        else:
            self.assertEqual(agri_product.product_sync_status, "ready_to_create")
            self.assertIn("Ready to create", agri_product.product_sync_message)

    def test_product_sync_status_detects_existing_product_match(self):
        category = self._create_category()
        agri_product = self._create_product(category)
        existing_product = self.env["product.product"].search([], limit=1)

        self.assertTrue(existing_product, "Expected at least one existing Odoo product fixture.")
        existing_product.default_code = agri_product.code

        agri_product.invalidate_recordset(["product_sync_status", "product_sync_message"])

        self.assertEqual(agri_product.product_sync_status, "ready_to_link")
        self.assertIn("existing Odoo product", agri_product.product_sync_message)

        agri_product.action_create_odoo_product()

        self.assertEqual(agri_product.product_id, existing_product)
        self.assertTrue(agri_product.has_odoo_product)
        self.assertEqual(agri_product.product_sync_status, "linked")
        self.assertIn("Linked to Odoo product", agri_product.product_sync_message)

    def test_action_create_odoo_product_links_existing_product(self):
        category = self._create_category()
        agri_product = self._create_product(category)
        existing_product = self.env["product.product"].search([], limit=1)

        self.assertTrue(existing_product, "Expected at least one existing Odoo product fixture.")
        existing_product.default_code = agri_product.code

        agri_product.action_create_odoo_product()

        self.assertEqual(agri_product.product_id, existing_product)
        self.assertTrue(agri_product.has_odoo_product)
        self.assertEqual(agri_product.product_sync_status, "linked")

    def test_action_create_odoo_product_creates_when_schema_is_safe_or_blocks_cleanly(self):
        category = self._create_category()
        agri_product = self._create_product(
            category,
            name="Hybrid Maize Seed Sync Test",
            recommended_retail_price=650.0,
        )

        missing_columns = agri_product._missing_unmapped_required_product_template_columns()

        if missing_columns:
            self.assertEqual(agri_product.product_sync_status, "blocked")
            with self.assertRaises(ValidationError):
                agri_product.action_create_odoo_product()
            self.assertFalse(agri_product.product_id)
            return

        self.assertEqual(agri_product.product_sync_status, "ready_to_create")

        agri_product.action_create_odoo_product()

        self.assertTrue(agri_product.product_id)
        self.assertTrue(agri_product.has_odoo_product)
        self.assertEqual(agri_product.product_sync_status, "linked")
        self.assertEqual(agri_product.product_id.default_code, agri_product.code)
        self.assertEqual(agri_product.product_id.name, agri_product.name)
        self.assertEqual(agri_product.product_id.list_price, agri_product.recommended_retail_price)

    def test_action_create_odoo_product_is_idempotent(self):
        category = self._create_category()
        agri_product = self._create_product(category)
        existing_product = self.env["product.product"].search([], limit=1)

        if agri_product._missing_unmapped_required_product_template_columns():
            self.assertTrue(existing_product, "Expected at least one existing Odoo product fixture.")
            existing_product.default_code = agri_product.code

        agri_product.action_create_odoo_product()
        first_product = agri_product.product_id

        agri_product.action_create_odoo_product()
        second_product = agri_product.product_id

        self.assertTrue(first_product)
        self.assertEqual(first_product, second_product)
        self.assertEqual(agri_product.product_sync_status, "linked")

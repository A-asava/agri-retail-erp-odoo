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

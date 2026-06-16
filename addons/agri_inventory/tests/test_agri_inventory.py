from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriInventory(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _get_test_product(self):
        product = self.env["product.product"].search([], limit=1)
        self.assertTrue(product, "Expected at least one product fixture in the Odoo database.")
        return product

    def _create_region(self):
        return self.env["agri.region"].create({
            "name": "Inventory Test Region",
            "code": self._unique_code("INVREG"),
        })

    def _create_duka(self, region):
        return self.env["agri.duka"].create({
            "name": "Inventory Test Duka",
            "code": self._unique_code("INVDUKA"),
            "region_id": region.id,
            "status": "active",
        })

    def _create_policy(self, duka, product, min_qty=10.0, max_qty=100.0, reorder_qty=25.0):
        return self.env["agri.stock.policy"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "min_qty": min_qty,
            "max_qty": max_qty,
            "reorder_qty": reorder_qty,
        })

    def test_stock_policy_rejects_negative_quantities(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()

        with self.assertRaises(ValidationError):
            self.env["agri.stock.policy"].create({
                "duka_id": duka.id,
                "product_id": product.id,
                "min_qty": -1,
            })

    def test_stock_policy_rejects_max_below_min(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()

        with self.assertRaises(ValidationError):
            self._create_policy(duka, product, min_qty=50.0, max_qty=10.0, reorder_qty=5.0)

    def test_stock_policy_rejects_reorder_above_max(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()

        with self.assertRaises(ValidationError):
            self._create_policy(duka, product, min_qty=10.0, max_qty=20.0, reorder_qty=30.0)

    def test_stock_observation_state_transitions(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()
        self._create_policy(duka, product, min_qty=10.0, max_qty=100.0, reorder_qty=25.0)

        stockout = self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 0.0,
        })
        low = self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 5.0,
        })
        normal = self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 50.0,
        })
        excess = self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 120.0,
        })

        self.assertEqual(stockout.state, "stockout")
        self.assertEqual(low.state, "low")
        self.assertEqual(normal.state, "normal")
        self.assertEqual(excess.state, "excess")

    def test_stock_observation_suggests_reorder_for_low_stock(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()
        self._create_policy(duka, product, min_qty=10.0, max_qty=100.0, reorder_qty=25.0)

        observation = self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 3.0,
        })

        self.assertEqual(observation.state, "low")
        self.assertEqual(observation.suggested_reorder_qty, 25.0)
        self.assertEqual(observation.variance_from_min_qty, -7.0)

    def test_stock_observation_rejects_negative_quantity(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()

        with self.assertRaises(ValidationError):
            self.env["agri.duka.stock.observation"].create({
                "duka_id": duka.id,
                "product_id": product.id,
                "observed_qty": -1.0,
            })

    def test_policy_tracks_latest_observation(self):
        region = self._create_region()
        duka = self._create_duka(region)
        product = self._get_test_product()
        policy = self._create_policy(duka, product, min_qty=10.0, max_qty=100.0, reorder_qty=25.0)

        self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 5.0,
        })
        self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "product_id": product.id,
            "observed_qty": 60.0,
        })

        self.assertEqual(policy.observation_count, 2)
        self.assertEqual(policy.last_observed_qty, 60.0)
        self.assertEqual(policy.last_observed_state, "normal")

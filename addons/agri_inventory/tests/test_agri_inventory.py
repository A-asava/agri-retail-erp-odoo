from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriInventory(TransactionCase):
    def _get_test_product(self):
        """Return an existing product fixture for inventory policy tests.

        This test validates Agri Retail inventory rules, not Odoo's product
        creation internals. Some development databases may contain product_template
        columns from sale/purchase/account modules that are not active in the
        current product.template registry, so creating a fresh product can fail
        before our custom logic is reached.
        """
        product = self.env["product.product"].search([], limit=1)
        self.assertTrue(product, "Expected at least one product fixture in the Odoo database.")
        return product

    def test_stock_policy_rejects_negative_quantities(self):
        region = self.env["agri.region"].create({
            "name": "Inventory Region",
            "code": "INVREG",
        })

        duka = self.env["agri.duka"].create({
            "name": "Inventory Duka",
            "code": "INVDUKA",
            "region_id": region.id,
        })

        product = self._get_test_product()

        with self.assertRaises(ValidationError):
            self.env["agri.stock.policy"].create({
                "duka_id": duka.id,
                "product_id": product.id,
                "min_qty": -1,
            })

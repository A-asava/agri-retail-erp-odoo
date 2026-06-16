from odoo.tests.common import TransactionCase


class TestAgriSales(TransactionCase):
    def test_sale_order_can_reference_farmer_and_duka(self):
        region = self.env["agri.region"].create({"name": "Sales Region", "code": "SALREG"})
        duka = self.env["agri.duka"].create({"name": "Sales Duka", "code": "SALDUKA", "region_id": region.id})
        farmer = self.env["agri.farmer"].create({"name": "Sales Farmer", "farmer_code": "SALFARM", "phone": "0700000002", "region_id": region.id})
        partner = self.env["res.partner"].create({"name": "Sales Customer"})
        order = self.env["sale.order"].create({"partner_id": partner.id, "agri_farmer_id": farmer.id, "agri_duka_id": duka.id})
        order.action_mark_ready_for_pickup()
        self.assertEqual(order.agri_fulfillment_state, "ready_for_pickup")

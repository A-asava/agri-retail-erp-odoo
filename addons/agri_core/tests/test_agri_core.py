from odoo.tests.common import TransactionCase


class TestAgriCore(TransactionCase):
    def test_create_core_records(self):
        region = self.env["agri.region"].create({"name": "Test Region", "code": "TREG"})
        duka = self.env["agri.duka"].create({"name": "Test Duka", "code": "TDK", "region_id": region.id})
        agent = self.env["agri.field.agent"].create({"name": "Agent A", "code": "TAG", "region_id": region.id, "duka_id": duka.id})
        farmer = self.env["agri.farmer"].create({
            "name": "Farmer A",
            "farmer_code": "TFARM",
            "phone": "0700000000",
            "region_id": region.id,
            "preferred_duka_id": duka.id,
            "field_agent_id": agent.id,
        })
        farmer.action_activate()
        self.assertEqual(farmer.status, "active")

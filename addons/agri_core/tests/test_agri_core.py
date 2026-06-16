from uuid import uuid4

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriCore(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _create_region(self, name="Test Region", code=None):
        return self.env["agri.region"].create({
            "name": name,
            "code": code or self._unique_code("REG"),
        })

    def _create_duka(self, region, name="Test Duka", code=None):
        return self.env["agri.duka"].create({
            "name": name,
            "code": code or self._unique_code("DUK"),
            "region_id": region.id,
        })

    def _create_agent(self, region, duka, name="Agent A", code=None):
        return self.env["agri.field.agent"].create({
            "name": name,
            "code": code or self._unique_code("AGT"),
            "region_id": region.id,
            "duka_id": duka.id,
            "phone": "0700000002",
        })

    def test_create_core_records(self):
        region = self._create_region()
        duka = self._create_duka(region)
        agent = self._create_agent(region, duka)

        farmer = self.env["agri.farmer"].create({
            "name": "Farmer A",
            "farmer_code": self._unique_code("FARM"),
            "phone": "0700000000",
            "region_id": region.id,
            "preferred_duka_id": duka.id,
            "field_agent_id": agent.id,
        })

        farmer.action_activate()

        self.assertEqual(farmer.status, "active")
        self.assertEqual(farmer.preferred_duka_id, duka)

    def test_codes_are_normalized(self):
        region_code = f" normreg{uuid4().hex[:6]} "
        duka_code = f" normduka{uuid4().hex[:6]} "

        region = self._create_region(code=region_code)
        duka = self._create_duka(region, code=duka_code)

        self.assertEqual(region.code, region_code.strip().upper())
        self.assertEqual(duka.code, duka_code.strip().upper())

    def test_farmer_phone_validation(self):
        region = self._create_region()
        with self.assertRaises(ValidationError):
            self.env["agri.farmer"].create({
                "name": "Bad Phone Farmer",
                "farmer_code": self._unique_code("BADPHONE"),
                "phone": "abc",
                "region_id": region.id,
            })

    def test_farmer_rejects_duka_from_different_region(self):
        region_a = self._create_region(name="Region A")
        region_b = self._create_region(name="Region B")
        duka_b = self._create_duka(region_b, name="Duka B")

        with self.assertRaises(ValidationError):
            self.env["agri.farmer"].create({
                "name": "Misaligned Farmer",
                "farmer_code": self._unique_code("MISALIGN"),
                "phone": "0700000003",
                "region_id": region_a.id,
                "preferred_duka_id": duka_b.id,
            })

    def test_agent_rejects_duka_from_different_region(self):
        region_a = self._create_region(name="Region Agent A")
        region_b = self._create_region(name="Region Agent B")
        duka_b = self._create_duka(region_b, name="Agent Duka B")

        with self.assertRaises(ValidationError):
            self.env["agri.field.agent"].create({
                "name": "Misaligned Agent",
                "code": self._unique_code("AGMIS"),
                "region_id": region_a.id,
                "duka_id": duka_b.id,
            })

    def test_blocked_farmer_cannot_be_activated(self):
        region = self._create_region(name="Blocked Region")
        farmer = self.env["agri.farmer"].create({
            "name": "Blocked Farmer",
            "farmer_code": self._unique_code("BLKFARM"),
            "phone": "0700000004",
            "region_id": region.id,
            "status": "blocked",
        })

        with self.assertRaises(ValidationError):
            farmer.action_activate()

from odoo.tests.common import TransactionCase


class TestAgriPos(TransactionCase):
    def test_pos_config_can_link_duka(self):
        region = self.env["agri.region"].create({"name": "POS Region", "code": "POSREG"})
        duka = self.env["agri.duka"].create({"name": "POS Duka", "code": "POSDUKA", "region_id": region.id})
        config = self.env["pos.config"].create({"name": "Agri POS", "agri_duka_id": duka.id})
        self.assertEqual(config.agri_duka_id, duka)

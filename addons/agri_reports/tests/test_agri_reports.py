from odoo.tests.common import TransactionCase


class TestAgriReports(TransactionCase):
    def test_report_template_exists(self):
        template = self.env.ref("agri_reports.report_farmer_purchase_history_document", raise_if_not_found=False)
        self.assertTrue(template)

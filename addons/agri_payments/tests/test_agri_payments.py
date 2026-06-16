from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError


class TestAgriPayments(TransactionCase):
    def test_mobile_payment_rejects_zero_amount(self):
        region = self.env["agri.region"].create({"name": "Payment Region", "code": "PAYREG"})
        farmer = self.env["agri.farmer"].create({"name": "Payment Farmer", "farmer_code": "PAYFARM", "phone": "0700000003", "region_id": region.id})
        with self.assertRaises(ValidationError):
            self.env["agri.mobile.payment"].create({"farmer_id": farmer.id, "provider": "mpesa", "reference": "PAYREF", "amount": 0})

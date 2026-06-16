from datetime import timedelta
from uuid import uuid4

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestAgriPayments(TransactionCase):
    def _unique_code(self, prefix):
        return f"{prefix}{uuid4().hex[:8]}".upper()

    def _create_region(self, prefix="PAYREG"):
        return self.env["agri.region"].create({
            "name": f"Payment Region {uuid4().hex[:6]}",
            "code": self._unique_code(prefix),
        })

    def _create_duka(self, region):
        return self.env["agri.duka"].create({
            "name": f"Payment Duka {uuid4().hex[:6]}",
            "code": self._unique_code("PAYDUKA"),
            "region_id": region.id,
            "status": "active",
        })

    def _create_farmer(self, region, duka=None):
        partner = self.env["res.partner"].create({
            "name": f"Payment Farmer Partner {uuid4().hex[:6]}",
        })
        return self.env["agri.farmer"].create({
            "name": f"Payment Farmer {uuid4().hex[:6]}",
            "farmer_code": self._unique_code("PAYFARM"),
            "phone": "0700000003",
            "region_id": region.id,
            "preferred_duka_id": duka.id if duka else False,
            "partner_id": partner.id,
            "status": "active",
            "credit_status": "eligible",
        })

    def _create_order(self, farmer, duka, amount_free=True):
        order = self.env["sale.order"].create({
            "partner_id": farmer.partner_id.id,
            "agri_farmer_id": farmer.id,
            "agri_duka_id": duka.id,
        })
        if amount_free:
            self.assertEqual(order.amount_total, 0.0)
        return order

    def _create_payment(self, farmer, sale_order=None, amount=100.0, reference=None, provider="mpesa"):
        return self.env["agri.mobile.payment"].create({
            "farmer_id": farmer.id,
            "sale_order_id": sale_order.id if sale_order else False,
            "provider": provider,
            "reference": reference or self._unique_code("PAYREF"),
            "amount": amount,
        })

    def _create_ledger(self, farmer, sale_order=None, mobile_payment=None, debit=100.0, credit=0.0, due_date=False):
        return self.env["agri.credit.ledger"].create({
            "farmer_id": farmer.id,
            "sale_order_id": sale_order.id if sale_order else False,
            "mobile_payment_id": mobile_payment.id if mobile_payment else False,
            "debit_amount": debit,
            "credit_amount": credit,
            "due_date": due_date,
        })

    def test_mobile_payment_rejects_zero_amount(self):
        region = self._create_region()
        farmer = self._create_farmer(region)

        with self.assertRaises(ValidationError):
            self._create_payment(farmer, amount=0.0)

    def test_mobile_payment_normalizes_reference(self):
        region = self._create_region()
        farmer = self._create_farmer(region)

        payment = self._create_payment(farmer, reference="  mpesa123abc  ")

        self.assertEqual(payment.reference, "MPESA123ABC")

    def test_mobile_payment_rejects_duplicate_reference_per_provider(self):
        region = self._create_region()
        farmer = self._create_farmer(region)
        reference = self._unique_code("DUPPAY")

        self._create_payment(farmer, reference=reference, provider="mpesa")

        with self.assertRaises(Exception):
            self._create_payment(farmer, reference=reference.lower(), provider="mpesa")

        other_provider_payment = self._create_payment(farmer, reference=reference, provider="airtel")
        self.assertEqual(other_provider_payment.provider, "airtel")

    def test_mobile_payment_requires_farmer_to_match_sale_order(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        other_farmer = self._create_farmer(region, duka=duka)
        order = self._create_order(farmer, duka)

        with self.assertRaises(ValidationError):
            self._create_payment(other_farmer, sale_order=order)

    def test_mobile_payment_confirm_updates_state_and_sale_order_reference(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        order = self._create_order(farmer, duka)
        payment = self._create_payment(farmer, sale_order=order, reference="mpesa-confirm-001")

        payment.action_confirm()

        self.assertEqual(payment.state, "confirmed")
        self.assertTrue(payment.confirmed_at)
        self.assertEqual(order.agri_mobile_reference, "MPESA-CONFIRM-001")

    def test_mobile_payment_reconcile_requires_confirmed(self):
        region = self._create_region()
        farmer = self._create_farmer(region)
        payment = self._create_payment(farmer)

        with self.assertRaises(ValidationError):
            payment.action_reconcile()

        payment.action_confirm()
        payment.action_reconcile()

        self.assertEqual(payment.state, "reconciled")
        self.assertTrue(payment.reconciled_at)

    def test_credit_ledger_rejects_negative_amounts(self):
        region = self._create_region()
        farmer = self._create_farmer(region)

        with self.assertRaises(ValidationError):
            self._create_ledger(farmer, debit=-1.0)

        with self.assertRaises(ValidationError):
            self._create_ledger(farmer, debit=0.0, credit=-1.0)

    def test_credit_ledger_requires_non_zero_entry(self):
        region = self._create_region()
        farmer = self._create_farmer(region)

        with self.assertRaises(ValidationError):
            self._create_ledger(farmer, debit=0.0, credit=0.0)

    def test_credit_ledger_computes_balance(self):
        region = self._create_region()
        farmer = self._create_farmer(region)

        ledger = self._create_ledger(farmer, debit=1000.0, credit=250.0)

        self.assertEqual(ledger.balance_amount, 750.0)

    def test_credit_ledger_requires_farmer_to_match_sale_order(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        other_farmer = self._create_farmer(region, duka=duka)
        order = self._create_order(farmer, duka)

        with self.assertRaises(ValidationError):
            self._create_ledger(other_farmer, sale_order=order)

    def test_credit_ledger_requires_farmer_to_match_mobile_payment(self):
        region = self._create_region()
        farmer = self._create_farmer(region)
        other_farmer = self._create_farmer(region)
        payment = self._create_payment(farmer)

        with self.assertRaises(ValidationError):
            self._create_ledger(other_farmer, mobile_payment=payment, debit=0.0, credit=payment.amount)

    def test_credit_ledger_updates_state_from_balance(self):
        region = self._create_region()
        farmer = self._create_farmer(region)

        overdue_date = fields.Date.context_today(self.env["agri.credit.ledger"]) - timedelta(days=1)

        open_ledger = self._create_ledger(farmer, debit=1000.0, credit=0.0)
        open_ledger.action_update_state_from_balance()
        self.assertEqual(open_ledger.state, "open")

        partial_ledger = self._create_ledger(farmer, debit=1000.0, credit=250.0)
        partial_ledger.action_update_state_from_balance()
        self.assertEqual(partial_ledger.state, "partially_paid")

        paid_ledger = self._create_ledger(farmer, debit=1000.0, credit=1000.0)
        paid_ledger.action_update_state_from_balance()
        self.assertEqual(paid_ledger.state, "paid")

        overdue_ledger = self._create_ledger(farmer, debit=1000.0, credit=0.0, due_date=overdue_date)
        overdue_ledger.action_update_state_from_balance()
        self.assertEqual(overdue_ledger.state, "overdue")

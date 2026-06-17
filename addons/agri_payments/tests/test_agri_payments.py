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

    def _create_provider_config(self, provider="mpesa", ready=True):
        vals = {
            "name": f"{provider.title()} Test Provider {uuid4().hex[:6]}",
            "code": self._unique_code("PROV"),
            "provider": provider,
            "environment": "sandbox",
        }
        if ready:
            vals.update({
                "merchant_identifier": "174379" if provider == "mpesa" else "AIRTEL-DEMO",
                "callback_url": "https://example.com/agri/payment/callback",
                "consumer_key_reference": f"env:{provider.upper()}_KEY",
                "consumer_secret_reference": f"env:{provider.upper()}_SECRET",
            })
        return self.env["agri.payment.provider.config"].create(vals)

    def _create_gateway_event(
        self,
        provider_config,
        farmer=None,
        sale_order=None,
        amount=100.0,
        reference=None,
        phone="0712345678",
    ):
        return self.env["agri.payment.gateway.event"].create({
            "provider_config_id": provider_config.id,
            "event_type": "c2b_confirmation",
            "external_reference": reference or self._unique_code("GATEPAY"),
            "phone": phone,
            "farmer_id": farmer.id if farmer else False,
            "sale_order_id": sale_order.id if sale_order else False,
            "amount": amount,
            "raw_payload": '{"source": "test"}',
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

        with self.assertRaises(ValidationError):
            self._create_payment(farmer, reference=reference.lower(), provider="mpesa")

        other_provider_payment = self._create_payment(farmer, reference=reference, provider="airtel")
        self.assertEqual(other_provider_payment.provider, "airtel")

    def test_provider_config_reports_sandbox_readiness(self):
        provider = self._create_provider_config(provider="mpesa", ready=True)

        self.assertEqual(provider.code, provider.code.upper())
        self.assertEqual(provider.readiness_state, "ready_for_sandbox")
        self.assertIn("sandbox", provider.readiness_message.lower())

    def test_provider_config_reports_missing_configuration(self):
        provider = self._create_provider_config(provider="airtel", ready=False)

        self.assertEqual(provider.readiness_state, "missing_config")
        self.assertIn("Missing", provider.readiness_message)

    def test_gateway_event_creates_confirmed_mobile_payment(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        order = self._create_order(farmer, duka)
        provider_config = self._create_provider_config(provider="mpesa")
        event = self._create_gateway_event(
            provider_config,
            farmer=farmer,
            sale_order=order,
            reference="mpesa-gateway-001",
            amount=250.0,
        )

        event.action_process_event()

        self.assertEqual(event.processing_state, "payment_created")
        self.assertTrue(event.mobile_payment_id)
        self.assertEqual(event.mobile_payment_id.state, "confirmed")
        self.assertEqual(event.mobile_payment_id.source, "gateway")
        self.assertEqual(event.mobile_payment_id.reference, "MPESA-GATEWAY-001")
        self.assertEqual(event.mobile_payment_id.provider_config_id, provider_config)
        self.assertEqual(event.mobile_payment_id.gateway_event_id, event)
        self.assertEqual(order.agri_mobile_reference, "MPESA-GATEWAY-001")

    def test_gateway_event_requires_farmer_before_payment_creation(self):
        provider_config = self._create_provider_config(provider="airtel")
        event = self._create_gateway_event(provider_config, farmer=False, amount=100.0)

        event.action_process_event()

        self.assertEqual(event.processing_state, "failed")
        self.assertIn("farmer", event.error_message.lower())
        self.assertFalse(event.mobile_payment_id)

    def test_gateway_event_matches_existing_mobile_payment_reference(self):
        region = self._create_region()
        farmer = self._create_farmer(region)
        provider_config = self._create_provider_config(provider="mpesa")
        payment = self._create_payment(farmer, reference="gateway-existing-001", provider="mpesa")
        event = self._create_gateway_event(
            provider_config,
            farmer=farmer,
            reference="gateway-existing-001",
            amount=payment.amount,
        )

        event.action_process_event()

        self.assertEqual(event.processing_state, "matched")
        self.assertEqual(event.mobile_payment_id, payment)

    def test_gateway_event_normalizes_reference_and_phone(self):
        region = self._create_region()
        farmer = self._create_farmer(region)
        provider_config = self._create_provider_config(provider="mpesa")
        event = self._create_gateway_event(
            provider_config,
            farmer=farmer,
            reference="  abc123  ",
            phone="0712 345 678",
        )

        self.assertEqual(event.external_reference, "ABC123")
        self.assertEqual(event.normalized_phone, "254712345678")
        self.assertIn("ABC123", event.idempotency_key)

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

    def _existing_odoo_product(self):
        product = self.env["product.product"].search([("sale_ok", "=", True)], limit=1)
        self.assertTrue(product, "Expected at least one saleable Odoo product fixture.")
        return product

    def _create_input_category(self):
        return self.env["agri.input.category"].create({
            "name": f"Payment Input Category {uuid4().hex[:6]}",
            "code": self._unique_code("PAYCAT"),
            "input_type": "seed",
        })

    def _create_input_product(self, product, price=500.0):
        category = self._create_input_category()
        return self.env["agri.input.product"].create({
            "name": f"Payment Input Product {uuid4().hex[:6]}",
            "code": self._unique_code("PAYPROD"),
            "category_id": category.id,
            "default_uom_id": self.env.ref("uom.product_uom_unit").id,
            "package_size": 1.0,
            "package_uom_id": self.env.ref("uom.product_uom_unit").id,
            "recommended_retail_price": price,
            "sale_ok": True,
            "product_id": product.id,
        })

    def _create_stock_policy(self, duka, agri_product):
        return self.env["agri.stock.policy"].create({
            "duka_id": duka.id,
            "input_product_id": agri_product.id,
            "min_qty": 1.0,
            "max_qty": 100.0,
            "reorder_qty": 10.0,
        })

    def _create_stock_observation(self, duka, agri_product, observed_qty=50.0):
        return self.env["agri.duka.stock.observation"].create({
            "duka_id": duka.id,
            "input_product_id": agri_product.id,
            "observed_qty": observed_qty,
        })

    def _create_confirmable_sale_order(self, farmer, duka, order_mode="credit", price=500.0, qty=1.0):
        odoo_product = self._existing_odoo_product()
        agri_product = self._create_input_product(odoo_product, price=price)

        order = self.env["sale.order"].create({
            "partner_id": farmer.partner_id.id,
            "agri_farmer_id": farmer.id,
            "agri_duka_id": duka.id,
            "agri_order_mode": order_mode,
        })

        self._create_stock_policy(duka, agri_product)
        self._create_stock_observation(duka, agri_product, observed_qty=100.0)

        self.env["sale.order.line"].create({
            "order_id": order.id,
            "agri_input_product_id": agri_product.id,
            "product_uom_qty": qty,
        })

        self.assertGreater(order.amount_total, 0.0)
        return order

    def test_credit_sale_confirmation_creates_debit_ledger(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        order = self._create_confirmable_sale_order(farmer, duka, order_mode="credit", price=500.0)

        order.action_confirm()

        ledger = self.env["agri.credit.ledger"].search([
            ("sale_order_id", "=", order.id),
            ("debit_amount", ">", 0),
        ], limit=1)

        self.assertTrue(ledger)
        self.assertEqual(ledger.farmer_id, farmer)
        self.assertEqual(ledger.debit_amount, order.amount_total)
        self.assertEqual(ledger.balance_amount, order.amount_total)
        self.assertEqual(ledger.state, "open")

    def test_cash_sale_confirmation_does_not_create_credit_debit_ledger(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        order = self._create_confirmable_sale_order(farmer, duka, order_mode="cash", price=300.0)

        order.action_confirm()

        debit_ledgers = self.env["agri.credit.ledger"].search([
            ("sale_order_id", "=", order.id),
            ("debit_amount", ">", 0),
        ])

        self.assertFalse(debit_ledgers)

    def test_reconciled_mobile_payment_creates_credit_ledger_entry(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        order = self._create_confirmable_sale_order(farmer, duka, order_mode="credit", price=450.0)

        order.action_confirm()

        payment = self._create_payment(
            farmer,
            sale_order=order,
            amount=order.amount_total,
            reference="mpesa-credit-001",
        )
        payment.action_confirm()
        payment.action_reconcile()

        credit_ledger = self.env["agri.credit.ledger"].search([
            ("sale_order_id", "=", order.id),
            ("mobile_payment_id", "=", payment.id),
            ("credit_amount", "=", payment.amount),
        ], limit=1)

        self.assertTrue(credit_ledger)
        self.assertEqual(credit_ledger.farmer_id, farmer)

        ledgers = self.env["agri.credit.ledger"].search([("sale_order_id", "=", order.id)])
        self.assertEqual(sum(ledgers.mapped("balance_amount")), 0.0)

    def test_sale_order_payment_status_tracks_reconciled_payment(self):
        region = self._create_region()
        duka = self._create_duka(region)
        farmer = self._create_farmer(region, duka=duka)
        order = self._create_confirmable_sale_order(farmer, duka, order_mode="credit", price=600.0)

        order.action_confirm()
        self.assertEqual(order.agri_payment_status, "credit_open")

        partial_payment = self._create_payment(
            farmer,
            sale_order=order,
            amount=order.amount_total / 2,
            reference="mpesa-partial-001",
        )
        partial_payment.action_confirm()
        partial_payment.action_reconcile()

        self.assertEqual(order.agri_payment_status, "partially_paid")

        final_payment = self._create_payment(
            farmer,
            sale_order=order,
            amount=order.amount_total / 2,
            reference="mpesa-final-001",
        )
        final_payment.action_confirm()
        final_payment.action_reconcile()

        self.assertEqual(order.agri_payment_status, "paid")

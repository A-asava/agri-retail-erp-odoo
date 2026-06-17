from odoo import fields, models
from odoo.exceptions import ValidationError


class AgriAccountingPostingPlan(models.Model):
    _inherit = "agri.accounting.posting.plan"

    native_posting_message = fields.Text(readonly=True)
    native_posting_ready = fields.Boolean(
        compute="_compute_native_posting_ready",
        string="Native Posting Ready",
    )

    def _compute_native_posting_ready(self):
        for plan in self:
            rule = plan.rule_id
            profile = rule.adapter_profile_id if rule else False
            plan.native_posting_ready = bool(
                plan.state == "ready_for_posting"
                and not plan.account_move_id
                and rule
                and rule.allow_auto_post
                and profile
                and profile.posting_mode == "formal_account_move"
                and profile.adapter_state == "posting_ready"
                and profile.candidate_id.engine_key == "native_account_move"
            )

    def _native_account_available_for_company(self, account):
        self.ensure_one()
        if not account:
            return False
        if "company_ids" in account._fields and account.company_ids:
            return self.company_id in account.company_ids
        if "company_id" in account._fields and account.company_id:
            return account.company_id == self.company_id
        return True

    def _get_native_partner(self):
        self.ensure_one()
        event = self.event_id
        if event.sale_order_id and event.sale_order_id.partner_id:
            return event.sale_order_id.partner_id
        if event.mobile_payment_id:
            payment = event.mobile_payment_id
            if payment.sale_order_id and payment.sale_order_id.partner_id:
                return payment.sale_order_id.partner_id
            if payment.farmer_id and payment.farmer_id.partner_id:
                return payment.farmer_id.partner_id
        return self.env["res.partner"]

    def _ensure_native_posting_allowed(self):
        for plan in self:
            if plan.account_move_id:
                continue
            if plan.state != "ready_for_posting":
                raise ValidationError("Only plans in Ready for Posting state can create native account moves.")
            if not plan.rule_id:
                raise ValidationError("A posting rule is required before native account.move posting.")
            if not plan.rule_id.allow_auto_post:
                raise ValidationError("Native account.move posting is disabled on this posting rule.")
            profile = plan.rule_id.adapter_profile_id
            if not profile:
                raise ValidationError("A native account.move adapter profile is required before posting.")
            if profile.candidate_id.engine_key != "native_account_move":
                raise ValidationError("This action only supports the selected Native account.move Bridge engine.")
            if profile.posting_mode != "formal_account_move":
                raise ValidationError("The adapter profile must be in Formal account.move Posting mode.")
            if profile.adapter_state != "posting_ready":
                raise ValidationError(profile.readiness_message or "The native account.move adapter is not ready for posting.")
            if plan.journal_id.company_id != plan.company_id:
                raise ValidationError("The target journal must belong to the posting plan company.")
            if not plan._native_account_available_for_company(plan.debit_account_id):
                raise ValidationError("The debit account is not available for the posting plan company.")
            if not plan._native_account_available_for_company(plan.credit_account_id):
                raise ValidationError("The credit account is not available for the posting plan company.")
            if plan.debit_account_id == plan.credit_account_id:
                raise ValidationError("Debit and credit accounts must be different before posting.")
            if plan.amount <= 0:
                raise ValidationError("Posting amount must be greater than zero.")

    def _prepare_native_account_move_vals(self):
        self.ensure_one()
        partner = self._get_native_partner()
        amount = self.currency_id.round(self.amount)
        debit_line = {
            "name": self.rule_id.debit_label or "Agri debit line",
            "account_id": self.debit_account_id.id,
            "debit": amount,
            "credit": 0.0,
        }
        credit_line = {
            "name": self.rule_id.credit_label or "Agri credit line",
            "account_id": self.credit_account_id.id,
            "debit": 0.0,
            "credit": amount,
        }
        if partner:
            debit_line["partner_id"] = partner.id
            credit_line["partner_id"] = partner.id

        return {
            "move_type": "entry",
            "journal_id": self.journal_id.id,
            "company_id": self.company_id.id,
            "date": fields.Date.context_today(self),
            "ref": self.idempotency_key or self.event_id.name,
            "line_ids": [
                (0, 0, debit_line),
                (0, 0, credit_line),
            ],
        }

    def action_post_native_account_move(self):
        AccountMove = self.env["account.move"]

        for plan in self:
            if plan.account_move_id:
                plan.native_posting_message = "Native account.move already exists: %s." % plan.account_move_id.name
                continue

            plan._ensure_native_posting_allowed()
            move = AccountMove.with_company(plan.company_id).create(plan._prepare_native_account_move_vals())
            move.action_post()

            plan.write({
                "account_move_id": move.id,
                "state": "posted",
                "processing_message": "Posted through selected native account.move engine.",
                "native_posting_message": "Created and posted native account.move %s." % move.name,
            })
            plan.event_id.write({
                "account_move_id": move.id,
                "processing_state": "posted",
                "readiness_message": "Accounting event posted through native account.move bridge.",
            })

        return True

    def action_open_native_account_move(self):
        self.ensure_one()
        if not self.account_move_id:
            raise ValidationError("No native account.move has been created for this plan.")
        return {
            "type": "ir.actions.act_window",
            "name": "Native Accounting Move",
            "res_model": "account.move",
            "res_id": self.account_move_id.id,
            "view_mode": "form",
            "target": "current",
        }

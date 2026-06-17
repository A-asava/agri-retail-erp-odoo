from odoo import api, fields, models


class AgriAccountingEvent(models.Model):
    _name = "agri.accounting.event"
    _description = "Agri Accounting Bridge Event"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "event_date desc, id desc"

    name = fields.Char(compute="_compute_name", store=True)
    event_type = fields.Selection(
        [
            ("sale_invoice_candidate", "Sale Invoice Candidate"),
            ("mobile_payment_reconciliation", "Mobile Payment Reconciliation"),
            ("credit_receivable_signal", "Credit Receivable Signal"),
            ("manual_review", "Manual Review"),
        ],
        required=True,
        default="manual_review",
        tracking=True,
    )
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    config_id = fields.Many2one(
        "agri.accounting.config",
        string="Accounting Configuration",
        ondelete="set null",
        tracking=True,
    )
    sale_order_id = fields.Many2one("sale.order", ondelete="set null", tracking=True)
    mobile_payment_id = fields.Many2one("agri.mobile.payment", ondelete="set null", tracking=True)
    credit_ledger_id = fields.Many2one("agri.credit.ledger", ondelete="set null", tracking=True)
    account_move_id = fields.Many2one(
        "account.move",
        string="Posted Accounting Move",
        readonly=True,
        ondelete="set null",
        help="Reserved for the future formal posting milestone.",
    )
    amount = fields.Monetary(currency_field="currency_id")
    currency_id = fields.Many2one(
        "res.currency",
        default=lambda self: self.env.company.currency_id.id,
        required=True,
    )
    event_date = fields.Datetime(default=fields.Datetime.now, required=True)
    idempotency_key = fields.Char(index=True, readonly=True)
    processing_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("ready", "Ready for Posting"),
            ("blocked", "Blocked"),
            ("posted", "Posted"),
            ("ignored", "Ignored"),
        ],
        required=True,
        default="draft",
        tracking=True,
    )
    readiness_message = fields.Text()
    notes = fields.Text()

    _sql_constraints = [
        (
            "agri_accounting_event_idempotency_unique",
            "unique(idempotency_key)",
            "Accounting bridge event idempotency key must be unique.",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._set_idempotency_keys()
        return records

    def write(self, vals):
        result = super().write(vals)
        self._set_idempotency_keys()
        return result

    @api.depends("event_type", "sale_order_id", "mobile_payment_id", "credit_ledger_id")
    def _compute_name(self):
        for event in self:
            reference = "manual"
            if event.sale_order_id:
                reference = event.sale_order_id.name
            elif event.mobile_payment_id:
                reference = event.mobile_payment_id.reference
            elif event.credit_ledger_id:
                reference = event.credit_ledger_id.display_name
            event.name = "%s / %s" % (dict(event._fields["event_type"].selection).get(event.event_type), reference)

    def _set_idempotency_keys(self):
        for event in self:
            if event.idempotency_key:
                continue

            if event.sale_order_id and event.event_type == "sale_invoice_candidate":
                event.idempotency_key = "SALE:%s:INVOICE-CANDIDATE" % event.sale_order_id.id
            elif event.mobile_payment_id and event.event_type == "mobile_payment_reconciliation":
                event.idempotency_key = "MOBILE-PAYMENT:%s:RECONCILIATION" % event.mobile_payment_id.id
            elif event.credit_ledger_id and event.event_type == "credit_receivable_signal":
                event.idempotency_key = "CREDIT-LEDGER:%s:RECEIVABLE" % event.credit_ledger_id.id

    def action_evaluate_readiness(self):
        Config = self.env["agri.accounting.config"]

        for event in self:
            config = event.config_id or Config.get_default_config(event.company_id)
            if config and not event.config_id:
                event.config_id = config

            if not config:
                event.processing_state = "blocked"
                event.readiness_message = "No active agri accounting configuration exists for this company."
                continue

            if config.readiness_state != "ready_for_posting":
                event.processing_state = "blocked"
                event.readiness_message = config.readiness_message
                continue

            event.processing_state = "ready"
            event.readiness_message = "Accounting event is ready for the future formal posting step."

    def action_mark_ignored(self):
        for event in self:
            event.processing_state = "ignored"

    def action_reset_to_draft(self):
        for event in self:
            if event.account_move_id:
                continue
            event.processing_state = "draft"
            event.readiness_message = False

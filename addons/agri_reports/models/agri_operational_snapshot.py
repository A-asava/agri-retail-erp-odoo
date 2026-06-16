from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriOperationalSnapshot(models.Model):
    _name = "agri.operational.snapshot"
    _description = "Agri Operational Snapshot"
    _order = "report_date desc, id desc"

    name = fields.Char(default="Operational Snapshot", required=True)
    report_date = fields.Date(default=fields.Date.context_today, required=True)
    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        required=True,
        readonly=True,
    )
    currency_id = fields.Many2one(
        "res.currency",
        related="company_id.currency_id",
        readonly=True,
    )

    region_id = fields.Many2one("agri.region", string="Region")
    duka_id = fields.Many2one("agri.duka", string="Duka")
    prepared_by_id = fields.Many2one(
        "res.users",
        string="Prepared By",
        default=lambda self: self.env.user,
        readonly=True,
    )
    scope_summary = fields.Char(
        string="Scope",
        compute="_compute_scope_summary",
    )
    stock_health_status = fields.Selection(
        [
            ("healthy", "Healthy"),
            ("watch", "Watch"),
            ("critical", "Critical"),
        ],
        string="Stock Health",
        compute="_compute_health_status",
    )
    credit_health_status = fields.Selection(
        [
            ("clear", "Clear"),
            ("open", "Open Balance"),
        ],
        string="Credit Health",
        compute="_compute_health_status",
    )
    attention_required = fields.Boolean(
        string="Attention Required",
        compute="_compute_health_status",
    )
    total_commercial_amount = fields.Monetary(
        string="Total Commercial Amount",
        compute="_compute_health_status",
        currency_field="currency_id",
    )

    farmer_count = fields.Integer(compute="_compute_metrics")
    active_farmer_count = fields.Integer(compute="_compute_metrics")
    blocked_farmer_count = fields.Integer(compute="_compute_metrics")

    duka_count = fields.Integer(compute="_compute_metrics")
    active_duka_count = fields.Integer(compute="_compute_metrics")

    input_product_count = fields.Integer(compute="_compute_metrics")
    stock_policy_count = fields.Integer(compute="_compute_metrics")
    stock_observation_count = fields.Integer(compute="_compute_metrics")
    stockout_observation_count = fields.Integer(compute="_compute_metrics")
    reorder_observation_count = fields.Integer(compute="_compute_metrics")

    sale_order_count = fields.Integer(compute="_compute_metrics")
    sale_amount_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")

    pos_order_count = fields.Integer(compute="_compute_metrics")
    pos_amount_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")
    pos_input_line_count = fields.Integer(compute="_compute_metrics")
    pos_input_qty_total = fields.Float(compute="_compute_metrics")
    pos_input_amount_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")

    mobile_payment_count = fields.Integer(compute="_compute_metrics")
    mobile_payment_amount_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")
    reconciled_mobile_payment_amount_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")

    credit_ledger_count = fields.Integer(compute="_compute_metrics")
    credit_debit_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")
    credit_paid_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")
    credit_balance_total = fields.Monetary(compute="_compute_metrics", currency_field="currency_id")

    @api.depends("region_id", "duka_id")
    def _compute_scope_summary(self):
        for snapshot in self:
            region_name = snapshot.region_id.display_name if snapshot.region_id else "All regions"
            duka_name = snapshot.duka_id.display_name if snapshot.duka_id else "all dukas"
            snapshot.scope_summary = f"{region_name} / {duka_name}"

    @api.depends(
        "stockout_observation_count",
        "reorder_observation_count",
        "credit_balance_total",
        "sale_amount_total",
        "pos_amount_total",
        "mobile_payment_amount_total",
    )
    def _compute_health_status(self):
        for snapshot in self:
            if snapshot.stockout_observation_count:
                snapshot.stock_health_status = "critical"
            elif snapshot.reorder_observation_count:
                snapshot.stock_health_status = "watch"
            else:
                snapshot.stock_health_status = "healthy"

            snapshot.credit_health_status = "open" if snapshot.credit_balance_total else "clear"
            snapshot.attention_required = bool(
                snapshot.stockout_observation_count
                or snapshot.reorder_observation_count
                or snapshot.credit_balance_total
            )
            snapshot.total_commercial_amount = (
                snapshot.sale_amount_total
                + snapshot.pos_amount_total
                + snapshot.mobile_payment_amount_total
            )

    @api.constrains("region_id", "duka_id")
    def _check_duka_region_alignment(self):
        for snapshot in self:
            if (
                snapshot.region_id
                and snapshot.duka_id
                and snapshot.duka_id.region_id
                and snapshot.duka_id.region_id != snapshot.region_id
            ):
                raise ValidationError("The selected duka must belong to the selected report region.")

    @api.onchange("region_id", "duka_id")
    def _onchange_scope_alignment(self):
        for snapshot in self:
            if snapshot.duka_id and not snapshot.region_id:
                snapshot.region_id = snapshot.duka_id.region_id
            elif (
                snapshot.region_id
                and snapshot.duka_id
                and snapshot.duka_id.region_id
                and snapshot.duka_id.region_id != snapshot.region_id
            ):
                snapshot.duka_id = False

    def action_duplicate_for_today(self):
        self.ensure_one()
        duplicate = self.copy({
            "name": f"{self.name} - Today",
            "report_date": fields.Date.context_today(self),
        })
        return {
            "type": "ir.actions.act_window",
            "name": "Today's Operational Snapshot",
            "res_model": self._name,
            "res_id": duplicate.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_refresh(self):
        self.invalidate_recordset()
        return {
            "type": "ir.actions.client",
            "tag": "reload",
        }

    @api.depends("report_date", "region_id", "duka_id")
    def _compute_metrics(self):
        for snapshot in self:
            snapshot._assign_core_metrics()
            snapshot._assign_inventory_metrics()
            snapshot._assign_sales_metrics()
            snapshot._assign_pos_metrics()
            snapshot._assign_payment_metrics()
            snapshot._assign_credit_metrics()


    def _action_open_records(self, name, model_name, domain, view_mode="list,form"):
        return {
            "type": "ir.actions.act_window",
            "name": name,
            "res_model": model_name,
            "view_mode": view_mode,
            "domain": domain,
            "context": {"create": False},
        }

    def action_view_farmers(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Farmers",
            "agri.farmer",
            self._scope_domain("agri.farmer"),
        )

    def action_view_dukas(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Dukas",
            "agri.duka",
            self._scope_domain("agri.duka"),
        )

    def action_view_stock_policies(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Stock Policies",
            "agri.stock.policy",
            self._scope_domain("agri.stock.policy"),
        )

    def action_view_stock_observations(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Stock Observations",
            "agri.duka.stock.observation",
            self._scope_domain("agri.duka.stock.observation", date_field="create_date"),
        )

    def action_view_stockouts(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Stockouts",
            "agri.duka.stock.observation",
            self._scope_domain("agri.duka.stock.observation", date_field="create_date")
            + [("observed_qty", "<=", 0)],
        )

    def action_view_reorders(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Reorder Signals",
            "agri.duka.stock.observation",
            self._scope_domain("agri.duka.stock.observation", date_field="create_date")
            + [("suggested_reorder_qty", ">", 0)],
        )

    def action_view_sale_orders(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Sales Orders",
            "sale.order",
            self._scope_domain("sale.order", date_field="date_order")
            + [("state", "!=", "cancel")],
        )

    def action_view_pos_orders(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot POS Orders",
            "pos.order",
            self._scope_domain("pos.order", date_field="date_order")
            + [("state", "!=", "cancel")],
        )

    def action_view_pos_input_lines(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot POS Input Lines",
            "pos.order.line",
            self._scope_domain("pos.order.line", date_field="create_date")
            + [("agri_input_product_id", "!=", False)],
        )

    def action_view_mobile_payments(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Mobile Payments",
            "agri.mobile.payment",
            self._scope_domain("agri.mobile.payment", date_field="payment_date"),
        )

    def action_view_reconciled_mobile_payments(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Reconciled Mobile Payments",
            "agri.mobile.payment",
            self._scope_domain("agri.mobile.payment", date_field="payment_date")
            + [("state", "=", "reconciled")],
        )

    def action_view_credit_ledger(self):
        self.ensure_one()
        return self._action_open_records(
            "Snapshot Credit Ledger",
            "agri.credit.ledger",
            self._scope_domain("agri.credit.ledger", date_field="create_date"),
        )

    def _date_domain(self, field_name):
        self.ensure_one()

        if not self.report_date:
            return []

        start = fields.Datetime.to_datetime(self.report_date)
        end = start + timedelta(days=1)

        return [
            (field_name, ">=", start),
            (field_name, "<", end),
        ]

    def _scope_domain(self, model_name, date_field=None):
        self.ensure_one()

        model = self.env[model_name]
        domain = []

        if self.region_id:
            if "region_id" in model._fields:
                domain.append(("region_id", "=", self.region_id.id))
            elif "agri_region_id" in model._fields:
                domain.append(("agri_region_id", "=", self.region_id.id))
            elif "farmer_id" in model._fields:
                domain.append(("farmer_id.region_id", "=", self.region_id.id))
            elif "agri_farmer_id" in model._fields:
                domain.append(("agri_farmer_id.region_id", "=", self.region_id.id))

        if self.duka_id:
            if "duka_id" in model._fields:
                domain.append(("duka_id", "=", self.duka_id.id))
            elif "agri_duka_id" in model._fields:
                domain.append(("agri_duka_id", "=", self.duka_id.id))
            elif "sale_order_id" in model._fields:
                domain.append(("sale_order_id.agri_duka_id", "=", self.duka_id.id))

        if date_field and date_field in model._fields:
            domain += self._date_domain(date_field)

        return domain

    def _count(self, model_name, domain):
        return self.env[model_name].search_count(domain)

    def _sum(self, model_name, domain, field_name):
        records = self.env[model_name].search(domain)
        return sum(records.mapped(field_name))

    def _assign_core_metrics(self):
        self.ensure_one()

        farmer_domain = self._scope_domain("agri.farmer")
        duka_domain = self._scope_domain("agri.duka")

        self.farmer_count = self._count("agri.farmer", farmer_domain)
        self.active_farmer_count = self._count("agri.farmer", farmer_domain + [("status", "=", "active")])
        self.blocked_farmer_count = self._count("agri.farmer", farmer_domain + [("status", "=", "blocked")])

        self.duka_count = self._count("agri.duka", duka_domain)
        self.active_duka_count = self._count("agri.duka", duka_domain + [("status", "=", "active")])

        self.input_product_count = self._count("agri.input.product", [])

    def _assign_inventory_metrics(self):
        self.ensure_one()

        policy_domain = self._scope_domain("agri.stock.policy")
        observation_domain = self._scope_domain("agri.duka.stock.observation", date_field="create_date")

        self.stock_policy_count = self._count("agri.stock.policy", policy_domain)
        self.stock_observation_count = self._count("agri.duka.stock.observation", observation_domain)
        self.stockout_observation_count = self._count(
            "agri.duka.stock.observation",
            observation_domain + [("observed_qty", "<=", 0)],
        )
        self.reorder_observation_count = self._count(
            "agri.duka.stock.observation",
            observation_domain + [("suggested_reorder_qty", ">", 0)],
        )

    def _assign_sales_metrics(self):
        self.ensure_one()

        sale_domain = self._scope_domain("sale.order", date_field="date_order")
        sale_domain += [("state", "!=", "cancel")]

        self.sale_order_count = self._count("sale.order", sale_domain)
        self.sale_amount_total = self._sum("sale.order", sale_domain, "amount_total")

    def _assign_pos_metrics(self):
        self.ensure_one()

        pos_domain = self._scope_domain("pos.order", date_field="date_order")
        pos_domain += [("state", "!=", "cancel")]

        pos_line_domain = self._scope_domain("pos.order.line", date_field="create_date")
        pos_line_domain += [("agri_input_product_id", "!=", False)]

        self.pos_order_count = self._count("pos.order", pos_domain)
        self.pos_amount_total = self._sum("pos.order", pos_domain, "amount_total")
        self.pos_input_line_count = self._count("pos.order.line", pos_line_domain)
        self.pos_input_qty_total = self._sum("pos.order.line", pos_line_domain, "qty")
        self.pos_input_amount_total = self._sum("pos.order.line", pos_line_domain, "price_subtotal_incl")

    def _assign_payment_metrics(self):
        self.ensure_one()

        payment_domain = self._scope_domain("agri.mobile.payment", date_field="payment_date")

        self.mobile_payment_count = self._count("agri.mobile.payment", payment_domain)
        self.mobile_payment_amount_total = self._sum("agri.mobile.payment", payment_domain, "amount")
        self.reconciled_mobile_payment_amount_total = self._sum(
            "agri.mobile.payment",
            payment_domain + [("state", "=", "reconciled")],
            "amount",
        )

    def _assign_credit_metrics(self):
        self.ensure_one()

        ledger_domain = self._scope_domain("agri.credit.ledger", date_field="create_date")

        self.credit_ledger_count = self._count("agri.credit.ledger", ledger_domain)
        self.credit_debit_total = self._sum("agri.credit.ledger", ledger_domain, "debit_amount")
        self.credit_paid_total = self._sum("agri.credit.ledger", ledger_domain, "credit_amount")
        self.credit_balance_total = self._sum("agri.credit.ledger", ledger_domain, "balance_amount")

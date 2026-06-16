from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    agri_farmer_id = fields.Many2one("agri.farmer", string="Farmer", tracking=True)
    agri_duka_id = fields.Many2one("agri.duka", string="Duka", tracking=True)
    agri_region_id = fields.Many2one(
        "agri.region",
        string="Agri Region",
        related="agri_duka_id.region_id",
        store=True,
        readonly=True,
    )
    agri_field_agent_id = fields.Many2one("agri.field.agent", string="Field Agent", tracking=True)

    agri_farmer_status = fields.Selection(
        related="agri_farmer_id.status",
        store=True,
        readonly=True,
    )
    agri_farmer_credit_status = fields.Selection(
        related="agri_farmer_id.credit_status",
        store=True,
        readonly=True,
    )

    agri_sale_channel = fields.Selection(
        [
            ("duka", "Duka Walk-in"),
            ("field_agent", "Field Agent"),
            ("pos", "Point of Sale"),
            ("digital", "Digital/Remote"),
        ],
        string="Rural Sale Channel",
        default="duka",
        required=True,
        tracking=True,
    )
    agri_order_mode = fields.Selection(
        [
            ("cash", "Cash"),
            ("credit", "Credit"),
            ("mixed", "Mixed"),
        ],
        string="Order Mode",
        default="cash",
        required=True,
        tracking=True,
    )
    agri_fulfillment_state = fields.Selection(
        [
            ("awaiting_stock", "Awaiting Stock"),
            ("ready_for_pickup", "Ready for Pickup"),
            ("collected", "Collected"),
            ("delivery_planned", "Delivery Planned"),
            ("delivered", "Delivered"),
            ("cancelled", "Cancelled"),
        ],
        string="Fulfillment State",
        default="awaiting_stock",
        required=True,
        tracking=True,
    )
    agri_mobile_reference = fields.Char(string="Mobile Money Reference", tracking=True)
    agri_notes = fields.Text(string="Agri Sales Notes")
    agri_input_line_count = fields.Integer(compute="_compute_agri_input_line_count")

    @api.depends("order_line.agri_input_product_id")
    def _compute_agri_input_line_count(self):
        for order in self:
            order.agri_input_line_count = len(order.order_line.filtered("agri_input_product_id"))

    @api.onchange("agri_farmer_id")
    def _onchange_agri_farmer_id(self):
        for order in self:
            farmer = order.agri_farmer_id
            if not farmer:
                continue

            if farmer.partner_id:
                order.partner_id = farmer.partner_id

            if farmer.preferred_duka_id and not order.agri_duka_id:
                order.agri_duka_id = farmer.preferred_duka_id

            if farmer.field_agent_id and not order.agri_field_agent_id:
                order.agri_field_agent_id = farmer.field_agent_id

    @api.constrains("agri_farmer_id", "agri_duka_id", "agri_field_agent_id")
    def _check_agri_operational_alignment(self):
        for order in self:
            farmer = order.agri_farmer_id
            duka = order.agri_duka_id
            field_agent = order.agri_field_agent_id

            if farmer and duka and farmer.region_id != duka.region_id:
                raise ValidationError("The farmer and duka must belong to the same agri region.")

            if farmer and field_agent and farmer.region_id != field_agent.region_id:
                raise ValidationError("The farmer and field agent must belong to the same agri region.")

            if duka and field_agent and field_agent.duka_id and field_agent.duka_id != duka:
                raise ValidationError("The selected field agent is assigned to a different duka.")

            if duka and field_agent and field_agent.region_id != duka.region_id:
                raise ValidationError("The field agent and duka must belong to the same agri region.")

    @api.constrains("agri_farmer_id", "agri_order_mode")
    def _check_credit_sale_allowed(self):
        for order in self:
            farmer = order.agri_farmer_id
            if not farmer:
                continue

            if order.agri_order_mode in ("credit", "mixed") and farmer.credit_status == "blocked":
                raise ValidationError("Credit or mixed sales are not allowed for farmers with blocked credit status.")

            if order.agri_order_mode == "credit" and farmer.credit_status not in ("eligible", "limited"):
                raise ValidationError("Credit sales require the farmer credit status to be eligible or limited.")

    def _ensure_fulfillment_not_cancelled(self):
        for order in self:
            if order.agri_fulfillment_state == "cancelled":
                raise ValidationError("Cancelled agri fulfillment cannot be progressed.")

    def _ensure_active_agri_duka(self):
        for order in self:
            if order.agri_duka_id and order.agri_duka_id.status != "active":
                raise ValidationError("The selected duka must be active before this agri sale can progress.")

    def _ensure_active_agri_farmer(self):
        for order in self:
            if order.agri_farmer_id and order.agri_farmer_id.status == "blocked":
                raise ValidationError("Blocked farmers cannot proceed through agri sales.")

    def _ensure_agri_lines_are_sale_ready(self):
        for order in self:
            for line in order.order_line.filtered("agri_input_product_id"):
                line._ensure_agri_input_product_sale_ready()

    def _ensure_agri_inventory_available(self):
        for order in self:
            agri_lines = order.order_line.filtered("agri_input_product_id")
            if not agri_lines:
                continue

            if not order.agri_duka_id:
                raise ValidationError("A duka is required before confirming an agri sale with input products.")

            for line in agri_lines:
                line._ensure_agri_input_inventory_available(order.agri_duka_id)

    def action_confirm(self):
        self._ensure_active_agri_duka()
        self._ensure_active_agri_farmer()
        self._ensure_agri_lines_are_sale_ready()
        self._ensure_agri_inventory_available()
        return super().action_confirm()

    def action_mark_awaiting_stock(self):
        for order in self:
            order.agri_fulfillment_state = "awaiting_stock"

    def action_mark_ready_for_pickup(self):
        self._ensure_fulfillment_not_cancelled()
        self._ensure_active_agri_duka()
        for order in self:
            order.agri_fulfillment_state = "ready_for_pickup"

    def action_mark_collected(self):
        self._ensure_fulfillment_not_cancelled()
        for order in self:
            if order.agri_fulfillment_state != "ready_for_pickup":
                raise ValidationError("Only orders ready for pickup can be marked as collected.")
            order.agri_fulfillment_state = "collected"

    def action_mark_delivery_planned(self):
        self._ensure_fulfillment_not_cancelled()
        self._ensure_active_agri_duka()
        for order in self:
            order.agri_fulfillment_state = "delivery_planned"

    def action_mark_delivered(self):
        self._ensure_fulfillment_not_cancelled()
        for order in self:
            if order.agri_fulfillment_state not in ("delivery_planned", "ready_for_pickup"):
                raise ValidationError("Only delivery-planned or ready-for-pickup orders can be marked as delivered.")
            order.agri_fulfillment_state = "delivered"

    def action_cancel_agri_fulfillment(self):
        for order in self:
            order.agri_fulfillment_state = "cancelled"


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    agri_input_product_id = fields.Many2one(
        "agri.input.product",
        string="Agri Input Product",
        ondelete="restrict",
        help="Farm input catalog item represented by this sale line.",
    )
    agri_input_category_id = fields.Many2one(
        "agri.input.category",
        string="Agri Input Category",
        related="agri_input_product_id.category_id",
        store=True,
        readonly=True,
    )
    agri_input_type = fields.Selection(
        related="agri_input_product_id.input_type",
        store=True,
        readonly=True,
    )
    agri_has_odoo_product = fields.Boolean(
        related="agri_input_product_id.has_odoo_product",
        store=True,
        readonly=True,
    )

    @api.onchange("agri_input_product_id")
    def _onchange_agri_input_product_id(self):
        for line in self:
            line._apply_agri_input_product_defaults()

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._apply_agri_input_product_vals(vals)

        records = super().create(vals_list)
        return records

    def write(self, vals):
        vals = dict(vals)
        if "agri_input_product_id" in vals:
            self._apply_agri_input_product_vals(vals)

        return super().write(vals)

    @api.model
    def _apply_agri_input_product_vals(self, vals):
        agri_product_id = vals.get("agri_input_product_id")
        if not agri_product_id:
            return vals

        agri_product = self.env["agri.input.product"].browse(agri_product_id).exists()
        if not agri_product:
            return vals

        if agri_product.product_id and not vals.get("product_id"):
            vals["product_id"] = agri_product.product_id.id

        if not vals.get("name"):
            vals["name"] = agri_product.name

        if "price_unit" not in vals:
            vals["price_unit"] = agri_product.recommended_retail_price

        if agri_product.default_uom_id and not vals.get("product_uom"):
            vals["product_uom"] = agri_product.default_uom_id.id

        return vals

    def _apply_agri_input_product_defaults(self):
        for line in self:
            agri_product = line.agri_input_product_id
            if not agri_product:
                continue

            if agri_product.product_id:
                line.product_id = agri_product.product_id

            line.name = agri_product.name
            line.price_unit = agri_product.recommended_retail_price

            if agri_product.default_uom_id:
                line.product_uom = agri_product.default_uom_id

    def _ensure_agri_input_product_sale_ready(self):
        for line in self:
            agri_product = line.agri_input_product_id
            if not agri_product:
                continue

            if not agri_product.sale_ok:
                raise ValidationError("%s is not marked as saleable in the agri input catalog." % agri_product.display_name)

            if not agri_product.product_id:
                raise ValidationError(
                    "%s is not linked to an Odoo product. Link or sync the catalog item before confirming the sale order."
                    % agri_product.display_name
                )

    def _agri_stock_policy_domain(self, duka):
        self.ensure_one()
        agri_product = self.agri_input_product_id

        if not agri_product:
            return [("id", "=", 0)]

        return [
            ("duka_id", "=", duka.id),
            ("input_product_id", "=", agri_product.id),
            ("active", "=", True),
        ]

    def _latest_agri_stock_observation(self, duka):
        self.ensure_one()
        agri_product = self.agri_input_product_id

        if not agri_product:
            return self.env["agri.duka.stock.observation"]

        return self.env["agri.duka.stock.observation"].search(
            [
                ("duka_id", "=", duka.id),
                ("input_product_id", "=", agri_product.id),
            ],
            order="observed_at desc, id desc",
            limit=1,
        )

    def _ensure_agri_input_inventory_available(self, duka):
        StockPolicy = self.env["agri.stock.policy"]

        for line in self:
            agri_product = line.agri_input_product_id
            if not agri_product or not agri_product.inventory_tracking:
                continue

            policy = StockPolicy.search(line._agri_stock_policy_domain(duka), limit=1)
            if not policy:
                raise ValidationError(
                    "No active stock policy exists for %s at %s."
                    % (agri_product.display_name, duka.display_name)
                )

            latest = line._latest_agri_stock_observation(duka)
            if not latest:
                raise ValidationError(
                    "No stock observation exists for %s at %s."
                    % (agri_product.display_name, duka.display_name)
                )

            if latest.state == "stockout" or latest.observed_qty <= 0:
                raise ValidationError(
                    "%s is currently stocked out at %s."
                    % (agri_product.display_name, duka.display_name)
                )

            if latest.observed_qty < line.product_uom_qty:
                raise ValidationError(
                    "Insufficient stock for %s at %s. Available: %.2f, requested: %.2f."
                    % (
                        agri_product.display_name,
                        duka.display_name,
                        latest.observed_qty,
                        line.product_uom_qty,
                    )
                )

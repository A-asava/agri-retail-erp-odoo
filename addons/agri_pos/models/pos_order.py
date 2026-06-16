from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PosOrder(models.Model):
    _inherit = "pos.order"

    agri_duka_id = fields.Many2one(
        "agri.duka",
        string="Duka",
        tracking=True,
        help="Duka associated with this POS order.",
    )
    agri_region_id = fields.Many2one(
        "agri.region",
        related="agri_duka_id.region_id",
        string="Agri Region",
        store=True,
        readonly=True,
    )
    agri_farmer_id = fields.Many2one(
        "agri.farmer",
        string="Farmer",
        tracking=True,
    )
    agri_farmer_status = fields.Selection(
        related="agri_farmer_id.status",
        string="Farmer Status",
        store=True,
        readonly=True,
    )
    agri_farmer_credit_status = fields.Selection(
        related="agri_farmer_id.credit_status",
        string="Farmer Credit Status",
        store=True,
        readonly=True,
    )
    agri_order_mode = fields.Selection(
        [
            ("cash", "Cash"),
            ("mobile_money", "Mobile Money"),
            ("credit", "Credit"),
            ("mixed", "Mixed"),
        ],
        string="Agri Order Mode",
        default="cash",
        tracking=True,
    )
    agri_mobile_reference = fields.Char(
        string="Mobile Money Reference",
        tracking=True,
    )
    agri_notes = fields.Text(string="Agri Notes")

    agri_input_line_count = fields.Integer(
        string="Agri Input Lines",
        compute="_compute_agri_input_summary",
        store=True,
    )
    agri_input_item_qty = fields.Float(
        string="Agri Input Quantity",
        compute="_compute_agri_input_summary",
        store=True,
    )
    agri_input_total_amount = fields.Monetary(
        string="Agri Input Amount",
        compute="_compute_agri_input_summary",
        store=True,
        currency_field="currency_id",
    )
    agri_is_credit_mode = fields.Boolean(
        string="Agri Credit Mode",
        compute="_compute_agri_payment_flags",
        store=True,
    )
    agri_is_mobile_mode = fields.Boolean(
        string="Agri Mobile Mode",
        compute="_compute_agri_payment_flags",
        store=True,
    )

    @api.depends("lines.agri_input_product_id", "lines.qty", "lines.price_subtotal_incl")
    def _compute_agri_input_summary(self):
        for order in self:
            input_lines = order.lines.filtered(lambda line: line.agri_input_product_id)
            order.agri_input_line_count = len(input_lines)
            order.agri_input_item_qty = sum(input_lines.mapped("qty"))
            order.agri_input_total_amount = sum(input_lines.mapped("price_subtotal_incl"))

    @api.depends("agri_order_mode")
    def _compute_agri_payment_flags(self):
        for order in self:
            order.agri_is_credit_mode = order.agri_order_mode in ("credit", "mixed")
            order.agri_is_mobile_mode = order.agri_order_mode in ("mobile_money", "mixed")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._prepare_agri_pos_order_vals(vals)

        orders = super().create(vals_list)
        orders._ensure_agri_pos_order_ready()
        return orders

    def write(self, vals):
        vals = dict(vals)
        self._prepare_agri_pos_order_vals(vals)

        result = super().write(vals)
        self._ensure_agri_pos_order_ready()
        return result

    @api.model
    def _prepare_agri_pos_order_vals(self, vals):
        if vals.get("agri_mobile_reference"):
            vals["agri_mobile_reference"] = vals["agri_mobile_reference"].strip().upper()

        config_id = vals.get("config_id")
        if config_id and not vals.get("agri_duka_id"):
            config = self.env["pos.config"].browse(config_id)
            if config.exists() and config.agri_duka_id:
                vals["agri_duka_id"] = config.agri_duka_id.id

        return vals

    @api.model
    def _order_fields(self, ui_order):
        vals = super()._order_fields(ui_order)

        data = ui_order.get("data", ui_order)

        agri_farmer_id = data.get("agri_farmer_id")
        agri_duka_id = data.get("agri_duka_id")
        agri_order_mode = data.get("agri_order_mode")
        agri_mobile_reference = data.get("agri_mobile_reference")
        agri_notes = data.get("agri_notes")

        if agri_farmer_id:
            vals["agri_farmer_id"] = agri_farmer_id
        if agri_duka_id:
            vals["agri_duka_id"] = agri_duka_id
        if agri_order_mode:
            vals["agri_order_mode"] = agri_order_mode
        if agri_mobile_reference:
            vals["agri_mobile_reference"] = agri_mobile_reference.strip().upper()
        if agri_notes:
            vals["agri_notes"] = agri_notes

        return vals

    @api.onchange("config_id")
    def _onchange_agri_config_id(self):
        for order in self:
            if order.config_id and order.config_id.agri_duka_id and not order.agri_duka_id:
                order.agri_duka_id = order.config_id.agri_duka_id

    @api.onchange("agri_farmer_id")
    def _onchange_agri_farmer_id(self):
        for order in self:
            farmer = order.agri_farmer_id
            if not farmer:
                continue

            if farmer.preferred_duka_id and not order.agri_duka_id:
                order.agri_duka_id = farmer.preferred_duka_id

    def _agri_credit_modes(self):
        return ("credit", "mixed")

    def _agri_mobile_modes(self):
        return ("mobile_money", "mixed")

    def _ensure_agri_pos_order_ready(self):
        self._check_agri_duka_active()
        self._check_agri_farmer_active()
        self._check_agri_farmer_duka_alignment()
        self._check_agri_mobile_reference()
        self._check_agri_credit_rules()
        self._check_agri_input_lines_require_duka()
        self._ensure_agri_pos_inventory_available()

    @api.constrains("agri_duka_id")
    def _check_agri_duka_active(self):
        for order in self:
            if order.agri_duka_id and order.agri_duka_id.status != "active":
                raise ValidationError("POS orders can only be linked to active dukas.")

    @api.constrains("agri_farmer_id")
    def _check_agri_farmer_active(self):
        for order in self:
            if order.agri_farmer_id and order.agri_farmer_id.status == "blocked":
                raise ValidationError("Blocked farmers cannot be linked to POS orders.")

    @api.constrains("agri_farmer_id", "agri_duka_id")
    def _check_agri_farmer_duka_alignment(self):
        for order in self:
            farmer = order.agri_farmer_id
            duka = order.agri_duka_id

            if farmer and duka and farmer.region_id and duka.region_id and farmer.region_id != duka.region_id:
                raise ValidationError("The POS order farmer and duka must belong to the same agri region.")

    @api.constrains("agri_order_mode", "agri_mobile_reference")
    def _check_agri_mobile_reference(self):
        for order in self:
            if order.agri_order_mode in order._agri_mobile_modes() and not order.agri_mobile_reference:
                raise ValidationError("A mobile money reference is required for mobile or mixed POS orders.")

            if order.agri_mobile_reference:
                normalized_reference = order.agri_mobile_reference.strip().upper()
                if order.agri_mobile_reference != normalized_reference:
                    order.agri_mobile_reference = normalized_reference

    @api.constrains("agri_order_mode", "agri_farmer_id")
    def _check_agri_credit_rules(self):
        for order in self:
            if order.agri_order_mode not in order._agri_credit_modes():
                continue

            farmer = order.agri_farmer_id
            if not farmer:
                raise ValidationError("Credit and mixed POS orders must be linked to a farmer.")

            if farmer.credit_status == "blocked":
                raise ValidationError("This farmer is blocked from credit POS purchases.")

            if order.agri_order_mode == "credit" and farmer.credit_status not in ("eligible", "limited"):
                raise ValidationError("This farmer is not eligible for credit POS purchases.")

    @api.constrains("lines", "agri_duka_id")
    def _check_agri_input_lines_require_duka(self):
        for order in self:
            if order.lines.filtered(lambda line: line.agri_input_product_id) and not order.agri_duka_id:
                raise ValidationError("POS orders containing agri input products must be linked to a duka.")

    def _ensure_agri_pos_inventory_available(self):
        for order in self:
            input_lines = order.lines.filtered(lambda line: line.agri_input_product_id)
            if not input_lines:
                continue

            input_lines._ensure_agri_input_inventory_available(order.agri_duka_id)

    def action_view_agri_input_lines(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Agri Input POS Lines",
            "res_model": "pos.order.line",
            "view_mode": "list,form",
            "domain": [
                ("order_id", "=", self.id),
                ("agri_input_product_id", "!=", False),
            ],
            "context": {
                "default_order_id": self.id,
            },
        }

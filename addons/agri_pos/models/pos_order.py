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
            if order.agri_order_mode == "mobile_money" and not order.agri_mobile_reference:
                raise ValidationError("A mobile money reference is required for mobile-money POS orders.")

            if order.agri_mobile_reference:
                order.agri_mobile_reference = order.agri_mobile_reference.strip().upper()

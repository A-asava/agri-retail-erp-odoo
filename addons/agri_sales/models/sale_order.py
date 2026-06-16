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

    def action_confirm(self):
        self._ensure_active_agri_duka()
        self._ensure_active_agri_farmer()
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

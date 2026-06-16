from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    agri_farmer_id = fields.Many2one("agri.farmer", string="Farmer", tracking=True)
    agri_duka_id = fields.Many2one("agri.duka", string="Duka", tracking=True)
    agri_field_agent_id = fields.Many2one("agri.field.agent", string="Field Agent", tracking=True)
    agri_sale_channel = fields.Selection(
        [
            ("duka", "Duka Walk-in"),
            ("field_agent", "Field Agent"),
            ("pos", "Point of Sale"),
            ("digital", "Digital/Remote"),
        ],
        string="Rural Sale Channel",
        default="duka",
        tracking=True,
    )
    agri_order_mode = fields.Selection(
        [("cash", "Cash"), ("credit", "Credit"), ("mixed", "Mixed")],
        string="Order Mode",
        default="cash",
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
        tracking=True,
    )
    agri_mobile_reference = fields.Char(string="Mobile Money Reference")

    def action_mark_ready_for_pickup(self):
        for order in self:
            order.agri_fulfillment_state = "ready_for_pickup"

    def action_mark_collected(self):
        for order in self:
            order.agri_fulfillment_state = "collected"

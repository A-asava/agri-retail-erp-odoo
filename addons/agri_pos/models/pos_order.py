from odoo import fields, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    agri_farmer_id = fields.Many2one("agri.farmer", string="Farmer")
    agri_mobile_reference = fields.Char(string="Mobile Money Reference")

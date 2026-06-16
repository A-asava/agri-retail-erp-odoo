from odoo import fields, models


class AgriDuka(models.Model):
    _name = "agri.duka"
    _description = "Rural Retail Duka"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True, index=True)
    partner_id = fields.Many2one("res.partner", string="Related Partner", ondelete="restrict")
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict", tracking=True)
    manager_user_id = fields.Many2one("res.users", string="Duka Manager")
    phone = fields.Char()
    location_description = fields.Char()
    latitude = fields.Float(digits=(10, 6))
    longitude = fields.Float(digits=(10, 6))
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_duka_code_unique", "unique(code)", "Duka code must be unique."),
    ]

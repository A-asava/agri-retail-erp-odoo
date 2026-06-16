from odoo import fields, models


class AgriFarmerGroup(models.Model):
    _name = "agri.farmer.group"
    _description = "Farmer Group"
    _order = "name"

    name = fields.Char(required=True, index=True)
    code = fields.Char(required=True, index=True)
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict")
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_farmer_group_code_unique", "unique(code)", "Farmer group code must be unique."),
    ]

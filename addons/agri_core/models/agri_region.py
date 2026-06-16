from odoo import fields, models


class AgriRegion(models.Model):
    _name = "agri.region"
    _description = "Agricultural Operating Region"
    _order = "name"

    name = fields.Char(required=True, index=True)
    code = fields.Char(required=True, index=True)
    country_id = fields.Many2one("res.country", string="Country")
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_region_code_unique", "unique(code)", "Region code must be unique."),
    ]

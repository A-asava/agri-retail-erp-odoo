from odoo import fields, models


class AgriFieldAgent(models.Model):
    _name = "agri.field.agent"
    _description = "Field Agent"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True, index=True)
    user_id = fields.Many2one("res.users", string="User Account")
    partner_id = fields.Many2one("res.partner", string="Related Partner", ondelete="restrict")
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict", tracking=True)
    duka_id = fields.Many2one("agri.duka", string="Primary Duka", ondelete="restrict")
    phone = fields.Char()
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_field_agent_code_unique", "unique(code)", "Field agent code must be unique."),
    ]

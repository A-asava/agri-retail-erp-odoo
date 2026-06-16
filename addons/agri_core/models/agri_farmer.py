from odoo import fields, models


class AgriFarmer(models.Model):
    _name = "agri.farmer"
    _description = "Farmer"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    farmer_code = fields.Char(required=True, tracking=True, index=True)
    partner_id = fields.Many2one("res.partner", string="Related Customer", ondelete="restrict")
    phone = fields.Char(required=True, tracking=True)
    national_identifier = fields.Char(string="National/External Identifier")
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict", tracking=True)
    farmer_group_id = fields.Many2one("agri.farmer.group", string="Farmer Group", ondelete="restrict")
    preferred_duka_id = fields.Many2one("agri.duka", string="Preferred Duka", ondelete="restrict")
    field_agent_id = fields.Many2one("agri.field.agent", string="Assigned Field Agent", ondelete="restrict")
    latitude = fields.Float(digits=(10, 6))
    longitude = fields.Float(digits=(10, 6))
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("inactive", "Inactive"),
            ("blocked", "Blocked"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    credit_status = fields.Selection(
        [
            ("not_assessed", "Not Assessed"),
            ("eligible", "Eligible"),
            ("limited", "Limited"),
            ("blocked", "Blocked"),
        ],
        default="not_assessed",
        required=True,
        tracking=True,
    )
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_farmer_code_unique", "unique(farmer_code)", "Farmer code must be unique."),
    ]

    def action_activate(self):
        for farmer in self:
            farmer.status = "active"

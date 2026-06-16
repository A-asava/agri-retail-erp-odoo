from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriFarmerGroup(models.Model):
    _name = "agri.farmer.group"
    _description = "Farmer Group"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "region_id, name"

    name = fields.Char(required=True, index=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict", tracking=True)
    field_agent_id = fields.Many2one("agri.field.agent", string="Primary Field Agent", ondelete="restrict")
    active = fields.Boolean(default=True)
    notes = fields.Text()

    farmer_ids = fields.One2many("agri.farmer", "farmer_group_id", string="Farmers")
    farmer_count = fields.Integer(compute="_compute_farmer_count")

    _sql_constraints = [
        ("agri_farmer_group_code_unique", "unique(code)", "Farmer group code must be unique."),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._normalize_vals(vals)
        return super().create(vals_list)

    def write(self, vals):
        self._normalize_vals(vals)
        return super().write(vals)

    @api.model
    def _normalize_vals(self, vals):
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()

    @api.constrains("code")
    def _check_code(self):
        for group in self:
            if not group.code or not group.code.strip():
                raise ValidationError("Farmer group code is required.")

    @api.constrains("region_id", "field_agent_id")
    def _check_agent_region(self):
        for group in self:
            if group.field_agent_id and group.field_agent_id.region_id != group.region_id:
                raise ValidationError("The group's primary field agent must belong to the same region as the group.")

    def _compute_farmer_count(self):
        for group in self:
            group.farmer_count = len(group.farmer_ids)

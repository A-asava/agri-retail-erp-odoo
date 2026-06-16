import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")


class AgriFieldAgent(models.Model):
    _name = "agri.field.agent"
    _description = "Field Agent"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "region_id, name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True, index=True)
    user_id = fields.Many2one("res.users", string="User Account")
    partner_id = fields.Many2one("res.partner", string="Related Partner", ondelete="restrict")
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict", tracking=True)
    duka_id = fields.Many2one("agri.duka", string="Primary Duka", ondelete="restrict", tracking=True)
    phone = fields.Char(tracking=True)
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("inactive", "Inactive"),
            ("suspended", "Suspended"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    active = fields.Boolean(default=True)
    notes = fields.Text()

    farmer_count = fields.Integer(compute="_compute_farmer_count")

    _sql_constraints = [
        ("agri_field_agent_code_unique", "unique(code)", "Field agent code must be unique."),
        ("agri_field_agent_user_unique", "unique(user_id)", "A user account can only be linked to one field agent."),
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
        if vals.get("phone"):
            vals["phone"] = vals["phone"].replace(" ", "").replace("-", "").strip()

    @api.constrains("code")
    def _check_code(self):
        for agent in self:
            if not agent.code or not agent.code.strip():
                raise ValidationError("Field agent code is required.")

    @api.constrains("phone")
    def _check_phone(self):
        for agent in self:
            if agent.phone and not PHONE_PATTERN.match(agent.phone):
                raise ValidationError("Field agent phone number must contain 7 to 15 digits and may start with +.")

    @api.constrains("region_id", "duka_id")
    def _check_duka_region(self):
        for agent in self:
            if agent.duka_id and agent.duka_id.region_id != agent.region_id:
                raise ValidationError("The field agent's primary duka must belong to the same region as the agent.")

    def _compute_farmer_count(self):
        Farmer = self.env["agri.farmer"]
        for agent in self:
            agent.farmer_count = Farmer.search_count([("field_agent_id", "=", agent.id)])

    def action_activate(self):
        for agent in self:
            agent.status = "active"

    def action_suspend(self):
        for agent in self:
            agent.status = "suspended"

    def action_deactivate(self):
        for agent in self:
            agent.status = "inactive"
            agent.active = False

    def action_create_partner(self):
        for agent in self:
            if not agent.partner_id:
                agent.partner_id = self.env["res.partner"].create({
                    "name": agent.name,
                    "phone": agent.phone,
                    "is_company": False,
                })
        return True

import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")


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
    preferred_duka_id = fields.Many2one("agri.duka", string="Preferred Duka", ondelete="restrict", tracking=True)
    field_agent_id = fields.Many2one("agri.field.agent", string="Assigned Field Agent", ondelete="restrict", tracking=True)
    latitude = fields.Float(digits=(10, 6))
    longitude = fields.Float(digits=(10, 6))
    enrollment_date = fields.Date(default=fields.Date.context_today, tracking=True)
    last_engagement_date = fields.Date()
    external_reference = fields.Char(index=True)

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
        ("agri_farmer_external_reference_unique", "unique(external_reference)", "External reference must be unique."),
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
        if vals.get("farmer_code"):
            vals["farmer_code"] = vals["farmer_code"].strip().upper()
        if vals.get("external_reference"):
            vals["external_reference"] = vals["external_reference"].strip()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()
        if vals.get("phone"):
            vals["phone"] = vals["phone"].replace(" ", "").replace("-", "").strip()

    @api.constrains("farmer_code")
    def _check_farmer_code(self):
        for farmer in self:
            if not farmer.farmer_code or not farmer.farmer_code.strip():
                raise ValidationError("Farmer code is required.")

    @api.constrains("phone")
    def _check_phone(self):
        for farmer in self:
            if farmer.phone and not PHONE_PATTERN.match(farmer.phone):
                raise ValidationError("Farmer phone number must contain 7 to 15 digits and may start with +.")

    @api.constrains("latitude", "longitude")
    def _check_coordinates(self):
        for farmer in self:
            if farmer.latitude and not -90 <= farmer.latitude <= 90:
                raise ValidationError("Latitude must be between -90 and 90.")
            if farmer.longitude and not -180 <= farmer.longitude <= 180:
                raise ValidationError("Longitude must be between -180 and 180.")

    @api.constrains("region_id", "preferred_duka_id", "field_agent_id", "farmer_group_id")
    def _check_operational_alignment(self):
        for farmer in self:
            if farmer.preferred_duka_id and farmer.preferred_duka_id.region_id != farmer.region_id:
                raise ValidationError("The farmer's preferred duka must belong to the farmer's region.")
            if farmer.field_agent_id and farmer.field_agent_id.region_id != farmer.region_id:
                raise ValidationError("The assigned field agent must belong to the farmer's region.")
            if farmer.farmer_group_id and farmer.farmer_group_id.region_id != farmer.region_id:
                raise ValidationError("The farmer group must belong to the farmer's region.")

    def action_activate(self):
        for farmer in self:
            if farmer.status == "blocked":
                raise ValidationError("Blocked farmers cannot be activated until they are unblocked.")
            farmer.status = "active"
            farmer.active = True

    def action_deactivate(self):
        for farmer in self:
            farmer.status = "inactive"
            farmer.active = False

    def action_block(self):
        for farmer in self:
            farmer.status = "blocked"
            farmer.credit_status = "blocked"

    def action_reset_to_draft(self):
        for farmer in self:
            farmer.status = "draft"
            farmer.active = True

    def action_create_partner(self):
        for farmer in self:
            if not farmer.partner_id:
                farmer.partner_id = self.env["res.partner"].create({
                    "name": farmer.name,
                    "phone": farmer.phone,
                    "is_company": False,
                })
        return True

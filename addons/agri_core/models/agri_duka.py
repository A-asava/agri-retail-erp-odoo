import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


PHONE_PATTERN = re.compile(r"^\+?[0-9]{7,15}$")


class AgriDuka(models.Model):
    _name = "agri.duka"
    _description = "Rural Retail Duka"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "region_id, name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True, index=True)
    partner_id = fields.Many2one("res.partner", string="Related Partner", ondelete="restrict")
    region_id = fields.Many2one("agri.region", required=True, ondelete="restrict", tracking=True)
    manager_user_id = fields.Many2one("res.users", string="Duka Manager")
    phone = fields.Char(tracking=True)
    location_description = fields.Char()
    latitude = fields.Float(digits=(10, 6))
    longitude = fields.Float(digits=(10, 6))
    status = fields.Selection(
        [
            ("draft", "Draft"),
            ("active", "Active"),
            ("suspended", "Suspended"),
            ("closed", "Closed"),
        ],
        default="draft",
        required=True,
        tracking=True,
    )
    active = fields.Boolean(default=True)
    notes = fields.Text()

    farmer_count = fields.Integer(compute="_compute_counts")
    field_agent_count = fields.Integer(compute="_compute_counts")

    _sql_constraints = [
        ("agri_duka_code_unique", "unique(code)", "Duka code must be unique."),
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
            vals["phone"] = self._normalize_phone(vals["phone"])

    @api.model
    def _normalize_phone(self, phone):
        return phone.replace(" ", "").replace("-", "").strip()

    @api.constrains("code")
    def _check_code(self):
        for duka in self:
            if not duka.code or not duka.code.strip():
                raise ValidationError("Duka code is required.")

    @api.constrains("phone")
    def _check_phone(self):
        for duka in self:
            if duka.phone and not PHONE_PATTERN.match(duka.phone):
                raise ValidationError("Duka phone number must contain 7 to 15 digits and may start with +.")

    @api.constrains("latitude", "longitude")
    def _check_coordinates(self):
        for duka in self:
            if duka.latitude and not -90 <= duka.latitude <= 90:
                raise ValidationError("Latitude must be between -90 and 90.")
            if duka.longitude and not -180 <= duka.longitude <= 180:
                raise ValidationError("Longitude must be between -180 and 180.")

    def _compute_counts(self):
        Farmer = self.env["agri.farmer"]
        FieldAgent = self.env["agri.field.agent"]
        for duka in self:
            duka.farmer_count = Farmer.search_count([("preferred_duka_id", "=", duka.id)])
            duka.field_agent_count = FieldAgent.search_count([("duka_id", "=", duka.id)])

    def action_activate(self):
        for duka in self:
            duka.status = "active"

    def action_suspend(self):
        for duka in self:
            duka.status = "suspended"

    def action_close(self):
        for duka in self:
            duka.status = "closed"
            duka.active = False

    def action_create_partner(self):
        for duka in self:
            if not duka.partner_id:
                duka.partner_id = self.env["res.partner"].create({
                    "name": duka.name,
                    "phone": duka.phone,
                    "is_company": True,
                })
        return True

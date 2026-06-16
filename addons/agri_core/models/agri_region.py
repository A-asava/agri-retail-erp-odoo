from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriRegion(models.Model):
    _name = "agri.region"
    _description = "Agricultural Operating Region"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "country_id, name"

    name = fields.Char(required=True, index=True, tracking=True)
    code = fields.Char(required=True, index=True, tracking=True)
    country_id = fields.Many2one("res.country", string="Country", tracking=True)
    parent_id = fields.Many2one("agri.region", string="Parent Region", ondelete="restrict")
    child_ids = fields.One2many("agri.region", "parent_id", string="Sub-regions")
    manager_user_id = fields.Many2one("res.users", string="Regional Manager")
    region_type = fields.Selection(
        [
            ("country", "Country"),
            ("zone", "Zone"),
            ("county", "County"),
            ("subcounty", "Sub-county"),
            ("territory", "Territory"),
        ],
        default="county",
        required=True,
        tracking=True,
    )
    active = fields.Boolean(default=True)
    notes = fields.Text()

    duka_count = fields.Integer(compute="_compute_counts")
    farmer_count = fields.Integer(compute="_compute_counts")
    field_agent_count = fields.Integer(compute="_compute_counts")

    _sql_constraints = [
        ("agri_region_code_unique", "unique(code)", "Region code must be unique."),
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
        for region in self:
            if not region.code or not region.code.strip():
                raise ValidationError("Region code is required.")

    @api.constrains("parent_id")
    def _check_parent_not_self(self):
        for region in self:
            if region.parent_id and region.parent_id == region:
                raise ValidationError("A region cannot be its own parent.")

    def _compute_counts(self):
        Duka = self.env["agri.duka"]
        Farmer = self.env["agri.farmer"]
        FieldAgent = self.env["agri.field.agent"]
        for region in self:
            region.duka_count = Duka.search_count([("region_id", "=", region.id)])
            region.farmer_count = Farmer.search_count([("region_id", "=", region.id)])
            region.field_agent_count = FieldAgent.search_count([("region_id", "=", region.id)])

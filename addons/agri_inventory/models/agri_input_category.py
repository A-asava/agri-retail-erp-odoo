from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriInputCategory(models.Model):
    _name = "agri.input.category"
    _description = "Agricultural Input Category"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True)
    active = fields.Boolean(default=True)

    parent_id = fields.Many2one("agri.input.category", string="Parent Category", ondelete="restrict")
    child_ids = fields.One2many("agri.input.category", "parent_id", string="Child Categories")

    input_type = fields.Selection(
        [
            ("seed", "Seed"),
            ("fertilizer", "Fertilizer"),
            ("crop_protection", "Crop Protection"),
            ("tool", "Tool"),
            ("animal_feed", "Animal Feed"),
            ("other", "Other"),
        ],
        default="other",
        required=True,
        tracking=True,
    )

    product_count = fields.Integer(compute="_compute_product_count")
    notes = fields.Text()

    _sql_constraints = [
        (
            "agri_input_category_code_unique",
            "unique(code)",
            "Input category code must be unique.",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("code"):
                vals["code"] = vals["code"].strip().upper()
        return super().create(vals_list)

    def write(self, vals):
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        return super().write(vals)

    @api.constrains("code")
    def _check_code(self):
        for rec in self:
            if not rec.code or not rec.code.strip():
                raise ValidationError("Input category code is required.")

    @api.constrains("parent_id")
    def _check_parent_not_self(self):
        for rec in self:
            if rec.parent_id and rec.parent_id == rec:
                raise ValidationError("An input category cannot be its own parent.")

    def _compute_product_count(self):
        Product = self.env["agri.input.product"]
        for rec in self:
            rec.product_count = Product.search_count([("category_id", "=", rec.id)])

    def action_archive_category(self):
        for rec in self:
            rec.active = False

    def action_reactivate_category(self):
        for rec in self:
            rec.active = True

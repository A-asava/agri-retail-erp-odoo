from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriInputProduct(models.Model):
    _name = "agri.input.product"
    _description = "Agricultural Input Product"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "category_id, name"

    name = fields.Char(required=True, tracking=True)
    code = fields.Char(required=True, tracking=True)
    active = fields.Boolean(default=True)

    category_id = fields.Many2one("agri.input.category", required=True, ondelete="restrict", tracking=True)
    input_type = fields.Selection(related="category_id.input_type", store=True, readonly=True)

    product_id = fields.Many2one(
        "product.product",
        string="Linked Odoo Product",
        ondelete="restrict",
        help="Optional link to an official Odoo product. This is kept optional to avoid fragile product creation during early catalog hardening.",
    )
    has_odoo_product = fields.Boolean(compute="_compute_has_odoo_product", store=True)

    default_uom_id = fields.Many2one(
        "uom.uom",
        string="Default Unit of Measure",
        required=True,
        default=lambda self: self._default_uom(),
    )

    package_size = fields.Float(default=1.0, required=True)
    package_uom_id = fields.Many2one(
        "uom.uom",
        string="Package Unit",
        required=True,
        default=lambda self: self._default_uom(),
    )

    target_crop = fields.Char(help="Example: maize, beans, vegetables, dairy, poultry.")
    seasonality = fields.Selection(
        [
            ("all_year", "All Year"),
            ("planting", "Planting Season"),
            ("top_dressing", "Top Dressing"),
            ("harvest", "Harvest Season"),
            ("other", "Other"),
        ],
        default="all_year",
        required=True,
    )

    recommended_retail_price = fields.Float(default=0.0)
    sale_ok = fields.Boolean(default=True)
    inventory_tracking = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        (
            "agri_input_product_code_unique",
            "unique(code)",
            "Input product code must be unique.",
        ),
    ]

    @api.model
    def _default_uom(self):
        return self.env.ref("uom.product_uom_unit", raise_if_not_found=False)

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

    @api.depends("product_id")
    def _compute_has_odoo_product(self):
        for rec in self:
            rec.has_odoo_product = bool(rec.product_id)

    @api.constrains("code")
    def _check_code(self):
        for rec in self:
            if not rec.code or not rec.code.strip():
                raise ValidationError("Input product code is required.")

    @api.constrains("package_size")
    def _check_package_size(self):
        for rec in self:
            if rec.package_size <= 0:
                raise ValidationError("Package size must be greater than zero.")

    @api.constrains("recommended_retail_price")
    def _check_recommended_retail_price(self):
        for rec in self:
            if rec.recommended_retail_price < 0:
                raise ValidationError("Recommended retail price cannot be negative.")

    def action_archive_product(self):
        for rec in self:
            rec.active = False

    def action_reactivate_product(self):
        for rec in self:
            rec.active = True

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
        help="Optional link to an official Odoo product. Created only when the Odoo product schema is safe for ORM creation.",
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

    def _default_product_category(self):
        category = self.env.ref("product.product_category_all", raise_if_not_found=False)
        if not category:
            category = self.env["product.category"].search([], limit=1)
        return category

    def _missing_unmapped_required_product_template_columns(self):
        ProductTemplate = self.env["product.template"]

        self.env.cr.execute(
            """
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = current_schema()
              AND table_name = 'product_template'
              AND is_nullable = 'NO'
              AND column_default IS NULL
            ORDER BY column_name
            """
        )

        required_columns = {row[0] for row in self.env.cr.fetchall()}
        orm_columns = {
            name
            for name, field in ProductTemplate._fields.items()
            if getattr(field, "store", False)
        }

        orm_managed_columns = {
            "id",
            "create_uid",
            "create_date",
            "write_uid",
            "write_date",
        }

        return sorted(required_columns - orm_columns - orm_managed_columns)

    def _ensure_product_creation_schema_is_safe(self):
        missing_columns = self._missing_unmapped_required_product_template_columns()
        if missing_columns:
            raise ValidationError(
                "Cannot create an Odoo product safely because product_template has required "
                "database columns that are not loaded as ORM fields: %s. "
                "Link an existing Odoo product for now, or fix the Odoo product schema/module state before syncing."
                % ", ".join(missing_columns)
            )

    def _prepare_odoo_product_vals(self):
        self.ensure_one()

        Product = self.env["product.product"]
        ProductTemplate = self.env["product.template"]
        product_category = self._default_product_category()
        uom = self.default_uom_id or self._default_uom()

        product_fields = Product._fields
        template_fields = ProductTemplate._fields

        vals = {
            "name": self.name,
            "default_code": self.code,
            "uom_id": uom.id,
            "uom_po_id": uom.id,
            "list_price": self.recommended_retail_price,
            "sale_ok": self.sale_ok,
            "purchase_ok": True,
        }

        if product_category:
            vals["categ_id"] = product_category.id

        if "type" in template_fields or "type" in product_fields:
            vals["type"] = "consu"

        if "is_storable" in template_fields or "is_storable" in product_fields:
            vals["is_storable"] = bool(self.inventory_tracking)

        if "tracking" in template_fields or "tracking" in product_fields:
            vals["tracking"] = "none"

        if "service_tracking" in template_fields or "service_tracking" in product_fields:
            vals["service_tracking"] = "no"

        if "sale_line_warn" in template_fields or "sale_line_warn" in product_fields:
            vals["sale_line_warn"] = "no-message"

        if "purchase_line_warn" in template_fields or "purchase_line_warn" in product_fields:
            vals["purchase_line_warn"] = "no-message"

        if "invoice_policy" in template_fields or "invoice_policy" in product_fields:
            vals["invoice_policy"] = "order"

        return vals

    def action_create_odoo_product(self):
        Product = self.env["product.product"]

        for rec in self:
            if rec.product_id:
                continue

            existing = Product.search([("default_code", "=", rec.code)], limit=1)
            if existing:
                rec.product_id = existing
                continue

            rec._ensure_product_creation_schema_is_safe()
            rec.product_id = Product.create(rec._prepare_odoo_product_vals())

        return True

    def action_archive_product(self):
        for rec in self:
            rec.active = False

    def action_reactivate_product(self):
        for rec in self:
            rec.active = True

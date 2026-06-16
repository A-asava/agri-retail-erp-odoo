from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    agri_input_product_id = fields.Many2one(
        "agri.input.product",
        string="Agri Input Product",
        ondelete="restrict",
        help="Agri input catalog item represented by this POS line.",
    )
    agri_is_input_product = fields.Boolean(
        string="Is Agri Input",
        compute="_compute_agri_input_flags",
        store=True,
    )
    agri_duka_id = fields.Many2one(
        "agri.duka",
        related="order_id.agri_duka_id",
        string="Agri Duka",
        store=True,
        readonly=True,
    )
    agri_farmer_id = fields.Many2one(
        "agri.farmer",
        related="order_id.agri_farmer_id",
        string="Agri Farmer",
        store=True,
        readonly=True,
    )
    agri_recommended_retail_price = fields.Float(
        related="agri_input_product_id.recommended_retail_price",
        string="Recommended Retail Price",
        store=True,
        readonly=True,
    )
    agri_has_odoo_product = fields.Boolean(
        related="agri_input_product_id.has_odoo_product",
        string="Has Linked Odoo Product",
        store=True,
        readonly=True,
    )

    @api.depends("agri_input_product_id")
    def _compute_agri_input_flags(self):
        for line in self:
            line.agri_is_input_product = bool(line.agri_input_product_id)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._prepare_agri_input_line_vals(vals)
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        self._prepare_agri_input_line_vals(vals)
        return super().write(vals)

    @api.model
    def _find_agri_input_product_for_odoo_product(self, product_id):
        if not product_id:
            return self.env["agri.input.product"]

        domain = [("product_id", "=", product_id)]
        if "active" in self.env["agri.input.product"]._fields:
            domain.append(("active", "=", True))

        return self.env["agri.input.product"].search(domain, limit=1)

    @api.model
    def _prepare_agri_input_line_vals(self, vals):
        product_id = vals.get("product_id")
        agri_input_product_id = vals.get("agri_input_product_id")

        if product_id and not agri_input_product_id:
            agri_input = self._find_agri_input_product_for_odoo_product(product_id)
            if agri_input:
                vals["agri_input_product_id"] = agri_input.id
                agri_input_product_id = agri_input.id

        if agri_input_product_id:
            agri_input = self.env["agri.input.product"].browse(agri_input_product_id)

            if agri_input.exists() and agri_input.product_id and not vals.get("product_id"):
                vals["product_id"] = agri_input.product_id.id

            if (
                agri_input.exists()
                and agri_input.recommended_retail_price
                and "price_unit" not in vals
            ):
                vals["price_unit"] = agri_input.recommended_retail_price

        return vals

    @api.onchange("product_id")
    def _onchange_product_id_agri_input_product(self):
        for line in self:
            if not line.product_id:
                line.agri_input_product_id = False
                continue

            agri_input = line._find_agri_input_product_for_odoo_product(line.product_id.id)
            line.agri_input_product_id = agri_input

    @api.onchange("agri_input_product_id")
    def _onchange_agri_input_product_id(self):
        for line in self:
            agri_input = line.agri_input_product_id
            if not agri_input:
                continue

            if agri_input.product_id:
                line.product_id = agri_input.product_id

            if agri_input.recommended_retail_price and not line.price_unit:
                line.price_unit = agri_input.recommended_retail_price

    @api.constrains("product_id", "agri_input_product_id")
    def _check_agri_input_product_alignment(self):
        for line in self:
            agri_input = line.agri_input_product_id
            if not agri_input or not agri_input.product_id or not line.product_id:
                continue

            if line.product_id != agri_input.product_id:
                raise ValidationError(
                    "The POS line product must match the linked agri input product's Odoo product."
                )

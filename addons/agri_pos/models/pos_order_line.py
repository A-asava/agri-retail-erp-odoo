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
    agri_latest_observed_qty = fields.Float(
        string="Latest Observed Stock",
        compute="_compute_agri_stock_snapshot",
        store=False,
    )
    agri_stock_policy_id = fields.Many2one(
        "agri.stock.policy",
        string="Agri Stock Policy",
        compute="_compute_agri_stock_snapshot",
        store=False,
    )
    agri_stock_observation_id = fields.Many2one(
        "agri.duka.stock.observation",
        string="Latest Stock Observation",
        compute="_compute_agri_stock_snapshot",
        store=False,
    )

    @api.depends("agri_input_product_id")
    def _compute_agri_input_flags(self):
        for line in self:
            line.agri_is_input_product = bool(line.agri_input_product_id)

    @api.depends("agri_input_product_id", "order_id.agri_duka_id")
    def _compute_agri_stock_snapshot(self):
        for line in self:
            policy = self.env["agri.stock.policy"]
            observation = self.env["agri.duka.stock.observation"]

            if line.agri_input_product_id and line.order_id.agri_duka_id:
                policy = line._latest_agri_stock_policy(line.order_id.agri_duka_id)
                observation = line._latest_agri_stock_observation(line.order_id.agri_duka_id)

            line.agri_stock_policy_id = policy
            line.agri_stock_observation_id = observation
            line.agri_latest_observed_qty = observation.observed_qty if observation else 0.0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._prepare_agri_input_line_vals(vals)

        lines = super().create(vals_list)
        lines._ensure_parent_agri_pos_orders_ready()
        return lines

    def write(self, vals):
        vals = dict(vals)
        self._prepare_agri_input_line_vals(vals)

        result = super().write(vals)
        self._ensure_parent_agri_pos_orders_ready()
        return result

    def _ensure_parent_agri_pos_orders_ready(self):
        orders = self.mapped("order_id")
        if orders:
            orders._ensure_agri_pos_order_ready()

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

    def _agri_stock_policy_domain(self, duka):
        self.ensure_one()

        if not duka or not self.agri_input_product_id:
            return []

        return [
            ("duka_id", "=", duka.id),
            ("input_product_id", "=", self.agri_input_product_id.id),
        ]

    def _agri_stock_observation_domain(self, duka):
        self.ensure_one()

        if not duka or not self.agri_input_product_id:
            return []

        return [
            ("duka_id", "=", duka.id),
            ("input_product_id", "=", self.agri_input_product_id.id),
        ]

    def _latest_agri_stock_policy(self, duka):
        self.ensure_one()

        domain = self._agri_stock_policy_domain(duka)
        if not domain:
            return self.env["agri.stock.policy"]

        return self.env["agri.stock.policy"].search(domain, limit=1)

    def _latest_agri_stock_observation(self, duka):
        self.ensure_one()

        domain = self._agri_stock_observation_domain(duka)
        if not domain:
            return self.env["agri.duka.stock.observation"]

        return self.env["agri.duka.stock.observation"].search(
            domain,
            order="create_date desc, id desc",
            limit=1,
        )

    def _ensure_agri_input_inventory_available(self, duka):
        for line in self:
            agri_input = line.agri_input_product_id
            if not agri_input or line.qty <= 0:
                continue

            if not duka:
                raise ValidationError("POS orders containing agri input products must be linked to a duka.")

            if agri_input.sale_ok is False:
                raise ValidationError("This agri input product is not enabled for sale.")

            policy = line._latest_agri_stock_policy(duka)
            if not policy:
                raise ValidationError(
                    "No stock policy exists for this duka and agri input product."
                )

            latest = line._latest_agri_stock_observation(duka)
            if not latest:
                raise ValidationError(
                    "No stock observation exists for this duka and agri input product."
                )

            if latest.observed_qty <= 0:
                raise ValidationError(
                    "This agri input product is currently out of stock for the selected duka."
                )

            if latest.observed_qty < line.qty:
                raise ValidationError(
                    "Insufficient observed stock for this agri input product in the selected duka."
                )

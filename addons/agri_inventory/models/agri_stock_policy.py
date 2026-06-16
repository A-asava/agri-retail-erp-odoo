from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriStockPolicy(models.Model):
    _name = "agri.stock.policy"
    _description = "Duka Stock Policy"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "duka_id, input_product_id, product_id"

    duka_id = fields.Many2one("agri.duka", required=True, ondelete="cascade", tracking=True)
    region_id = fields.Many2one("agri.region", related="duka_id.region_id", store=True, readonly=True)

    input_product_id = fields.Many2one(
        "agri.input.product",
        string="Agri Input Product",
        ondelete="restrict",
        tracking=True,
        help="Business catalog item used by agri operations.",
    )
    product_id = fields.Many2one(
        "product.product",
        string="Linked Odoo Product",
        ondelete="restrict",
        tracking=True,
        help="Optional technical Odoo product link.",
    )

    product_uom_id = fields.Many2one("uom.uom", compute="_compute_product_uom", store=True, readonly=True)
    business_product_name = fields.Char(compute="_compute_business_product_name", store=True)

    min_qty = fields.Float(default=0.0, required=True, tracking=True)
    max_qty = fields.Float(default=0.0, tracking=True)
    reorder_qty = fields.Float(default=0.0, tracking=True)
    active = fields.Boolean(default=True)
    notes = fields.Text()

    observation_count = fields.Integer(compute="_compute_observation_metrics")
    last_observed_qty = fields.Float(compute="_compute_observation_metrics")
    last_observed_at = fields.Datetime(compute="_compute_observation_metrics")
    last_observed_state = fields.Selection(
        [
            ("normal", "Normal"),
            ("low", "Low"),
            ("stockout", "Stockout"),
            ("excess", "Excess"),
        ],
        compute="_compute_observation_metrics",
    )

    _sql_constraints = [
        (
            "agri_stock_policy_unique",
            "unique(duka_id, product_id)",
            "A stock policy already exists for this duka and Odoo product.",
        ),
        (
            "agri_stock_policy_input_product_unique",
            "unique(duka_id, input_product_id)",
            "A stock policy already exists for this duka and agri input product.",
        ),
    ]

    @api.depends("input_product_id.default_uom_id", "product_id.uom_id")
    def _compute_product_uom(self):
        for rec in self:
            rec.product_uom_id = rec.input_product_id.default_uom_id or rec.product_id.uom_id

    @api.depends("input_product_id.name", "product_id.display_name")
    def _compute_business_product_name(self):
        for rec in self:
            rec.business_product_name = rec.input_product_id.name or rec.product_id.display_name or ""

    @api.constrains("duka_id", "input_product_id", "product_id")
    def _check_product_reference(self):
        for rec in self:
            if not rec.input_product_id and not rec.product_id:
                raise ValidationError("A stock policy must reference either an agri input product or an Odoo product.")

            if (
                rec.input_product_id
                and rec.input_product_id.product_id
                and rec.product_id
                and rec.input_product_id.product_id != rec.product_id
            ):
                raise ValidationError("The linked Odoo product must match the Odoo product configured on the agri input product.")

    @api.constrains("min_qty", "max_qty", "reorder_qty")
    def _check_quantities(self):
        for rec in self:
            if rec.min_qty < 0 or rec.max_qty < 0 or rec.reorder_qty < 0:
                raise ValidationError("Stock policy quantities cannot be negative.")
            if rec.max_qty and rec.max_qty < rec.min_qty:
                raise ValidationError("Maximum quantity cannot be less than minimum quantity.")
            if rec.max_qty and rec.reorder_qty and rec.reorder_qty > rec.max_qty:
                raise ValidationError("Reorder quantity cannot be greater than maximum quantity.")

    def _observation_domain(self):
        self.ensure_one()
        domain = [("duka_id", "=", self.duka_id.id)]

        if self.input_product_id:
            domain.append(("input_product_id", "=", self.input_product_id.id))
        elif self.product_id:
            domain.append(("product_id", "=", self.product_id.id))
        else:
            domain.append(("id", "=", 0))

        return domain

    def _compute_observation_metrics(self):
        Observation = self.env["agri.duka.stock.observation"]

        for policy in self:
            domain = policy._observation_domain()
            latest = Observation.search(domain, order="observed_at desc, id desc", limit=1)

            policy.observation_count = Observation.search_count(domain)
            policy.last_observed_qty = latest.observed_qty if latest else 0.0
            policy.last_observed_at = latest.observed_at if latest else False
            policy.last_observed_state = latest.state if latest else False

    def action_archive_policy(self):
        for policy in self:
            policy.active = False

    def action_reactivate_policy(self):
        for policy in self:
            policy.active = True

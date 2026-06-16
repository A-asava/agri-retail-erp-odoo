from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriDukaStockObservation(models.Model):
    _name = "agri.duka.stock.observation"
    _description = "Duka Stock Observation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "observed_at desc, id desc"

    duka_id = fields.Many2one("agri.duka", required=True, ondelete="cascade", tracking=True)
    region_id = fields.Many2one("agri.region", related="duka_id.region_id", store=True, readonly=True)

    input_product_id = fields.Many2one(
        "agri.input.product",
        string="Agri Input Product",
        ondelete="restrict",
        tracking=True,
        help="Business catalog item counted at the duka.",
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

    observed_qty = fields.Float(required=True, tracking=True)
    observed_at = fields.Datetime(default=fields.Datetime.now, required=True, tracking=True)
    observed_by_id = fields.Many2one("res.users", default=lambda self: self.env.user, required=True)

    source = fields.Selection(
        [
            ("manual_count", "Manual Count"),
            ("cycle_count", "Cycle Count"),
            ("delivery_check", "Delivery Check"),
            ("correction", "Correction"),
        ],
        default="manual_count",
        required=True,
        tracking=True,
    )

    policy_id = fields.Many2one("agri.stock.policy", compute="_compute_policy_metrics")
    state = fields.Selection(
        [
            ("normal", "Normal"),
            ("low", "Low"),
            ("stockout", "Stockout"),
            ("excess", "Excess"),
        ],
        compute="_compute_policy_metrics",
        store=True,
    )
    variance_from_min_qty = fields.Float(compute="_compute_policy_metrics", store=True)
    suggested_reorder_qty = fields.Float(compute="_compute_policy_metrics", store=True)

    reference = fields.Char(string="Reference")
    notes = fields.Text()

    @api.depends("input_product_id.default_uom_id", "product_id.uom_id")
    def _compute_product_uom(self):
        for rec in self:
            rec.product_uom_id = rec.input_product_id.default_uom_id or rec.product_id.uom_id

    @api.depends("input_product_id.name", "product_id.display_name")
    def _compute_business_product_name(self):
        for rec in self:
            rec.business_product_name = rec.input_product_id.name or rec.product_id.display_name or ""

    @api.depends("observed_qty", "duka_id", "input_product_id", "product_id")
    def _compute_policy_metrics(self):
        Policy = self.env["agri.stock.policy"]

        for rec in self:
            policy = False

            if rec.duka_id:
                domain = [
                    ("duka_id", "=", rec.duka_id.id),
                    ("active", "=", True),
                ]

                if rec.input_product_id:
                    domain.append(("input_product_id", "=", rec.input_product_id.id))
                    policy = Policy.search(domain, limit=1)
                elif rec.product_id:
                    domain.append(("product_id", "=", rec.product_id.id))
                    policy = Policy.search(domain, limit=1)

            rec.policy_id = policy
            rec.variance_from_min_qty = 0.0
            rec.suggested_reorder_qty = 0.0

            if rec.observed_qty <= 0:
                rec.state = "stockout"
            elif policy and rec.observed_qty < policy.min_qty:
                rec.state = "low"
            elif policy and policy.max_qty and rec.observed_qty > policy.max_qty:
                rec.state = "excess"
            else:
                rec.state = "normal"

            if policy:
                rec.variance_from_min_qty = rec.observed_qty - policy.min_qty

                if rec.state in ("stockout", "low"):
                    rec.suggested_reorder_qty = policy.reorder_qty or max(policy.min_qty - rec.observed_qty, 0.0)

    @api.constrains("duka_id", "input_product_id", "product_id")
    def _check_product_reference(self):
        for rec in self:
            if not rec.input_product_id and not rec.product_id:
                raise ValidationError("A stock observation must reference either an agri input product or an Odoo product.")

            if (
                rec.input_product_id
                and rec.input_product_id.product_id
                and rec.product_id
                and rec.input_product_id.product_id != rec.product_id
            ):
                raise ValidationError("The linked Odoo product must match the Odoo product configured on the agri input product.")

    @api.constrains("observed_qty")
    def _check_observed_qty(self):
        for rec in self:
            if rec.observed_qty < 0:
                raise ValidationError("Observed quantity cannot be negative.")

    @api.constrains("duka_id")
    def _check_required_links(self):
        for rec in self:
            if not rec.duka_id:
                raise ValidationError("A stock observation must be linked to a duka.")

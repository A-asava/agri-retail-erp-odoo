from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriDukaStockObservation(models.Model):
    _name = "agri.duka.stock.observation"
    _description = "Duka Stock Observation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "observed_at desc, id desc"

    duka_id = fields.Many2one("agri.duka", required=True, ondelete="cascade", tracking=True)
    region_id = fields.Many2one("agri.region", related="duka_id.region_id", store=True, readonly=True)
    product_id = fields.Many2one("product.product", required=True, ondelete="restrict", tracking=True)
    product_uom_id = fields.Many2one("uom.uom", related="product_id.uom_id", store=True, readonly=True)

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

    @api.depends("observed_qty", "duka_id", "product_id")
    def _compute_policy_metrics(self):
        Policy = self.env["agri.stock.policy"]
        for rec in self:
            policy = False
            if rec.duka_id and rec.product_id:
                policy = Policy.search([
                    ("duka_id", "=", rec.duka_id.id),
                    ("product_id", "=", rec.product_id.id),
                    ("active", "=", True),
                ], limit=1)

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

    @api.constrains("observed_qty")
    def _check_observed_qty(self):
        for rec in self:
            if rec.observed_qty < 0:
                raise ValidationError("Observed quantity cannot be negative.")

    @api.constrains("duka_id", "product_id")
    def _check_required_links(self):
        for rec in self:
            if not rec.duka_id:
                raise ValidationError("A stock observation must be linked to a duka.")
            if not rec.product_id:
                raise ValidationError("A stock observation must be linked to a product.")

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriStockPolicy(models.Model):
    _name = "agri.stock.policy"
    _description = "Duka Stock Policy"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "duka_id, product_id"

    duka_id = fields.Many2one("agri.duka", required=True, ondelete="cascade", tracking=True)
    region_id = fields.Many2one("agri.region", related="duka_id.region_id", store=True, readonly=True)
    product_id = fields.Many2one("product.product", required=True, ondelete="restrict", tracking=True)
    product_uom_id = fields.Many2one("uom.uom", related="product_id.uom_id", store=True, readonly=True)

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
            "A stock policy already exists for this duka and product.",
        ),
    ]

    @api.constrains("min_qty", "max_qty", "reorder_qty")
    def _check_quantities(self):
        for rec in self:
            if rec.min_qty < 0 or rec.max_qty < 0 or rec.reorder_qty < 0:
                raise ValidationError("Stock policy quantities cannot be negative.")
            if rec.max_qty and rec.max_qty < rec.min_qty:
                raise ValidationError("Maximum quantity cannot be less than minimum quantity.")
            if rec.max_qty and rec.reorder_qty and rec.reorder_qty > rec.max_qty:
                raise ValidationError("Reorder quantity cannot be greater than maximum quantity.")

    def _compute_observation_metrics(self):
        Observation = self.env["agri.duka.stock.observation"]
        for policy in self:
            domain = [
                ("duka_id", "=", policy.duka_id.id),
                ("product_id", "=", policy.product_id.id),
            ]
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

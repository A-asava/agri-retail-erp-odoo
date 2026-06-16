from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriDukaStockObservation(models.Model):
    _name = "agri.duka.stock.observation"
    _description = "Duka Stock Observation"
    _order = "observed_at desc"

    duka_id = fields.Many2one("agri.duka", required=True, ondelete="cascade")
    product_id = fields.Many2one("product.product", required=True, ondelete="restrict")
    observed_qty = fields.Float(required=True)
    observed_at = fields.Datetime(default=fields.Datetime.now, required=True)
    state = fields.Selection(
        [("normal", "Normal"), ("low", "Low"), ("stockout", "Stockout"), ("excess", "Excess")],
        compute="_compute_state",
        store=True,
    )
    notes = fields.Text()

    @api.depends("observed_qty", "duka_id", "product_id")
    def _compute_state(self):
        Policy = self.env["agri.stock.policy"]
        for rec in self:
            policy = Policy.search([("duka_id", "=", rec.duka_id.id), ("product_id", "=", rec.product_id.id)], limit=1)
            if rec.observed_qty <= 0:
                rec.state = "stockout"
            elif policy and rec.observed_qty < policy.min_qty:
                rec.state = "low"
            elif policy and policy.max_qty and rec.observed_qty > policy.max_qty:
                rec.state = "excess"
            else:
                rec.state = "normal"

    @api.constrains("observed_qty")
    def _check_observed_qty(self):
        for rec in self:
            if rec.observed_qty < 0:
                raise ValidationError("Observed quantity cannot be negative.")

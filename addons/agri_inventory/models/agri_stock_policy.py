from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriStockPolicy(models.Model):
    _name = "agri.stock.policy"
    _description = "Duka Stock Policy"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "duka_id, product_id"

    duka_id = fields.Many2one("agri.duka", required=True, ondelete="cascade", tracking=True)
    product_id = fields.Many2one("product.product", required=True, ondelete="restrict", tracking=True)
    min_qty = fields.Float(default=0.0, required=True)
    max_qty = fields.Float(default=0.0)
    reorder_qty = fields.Float(default=0.0)
    active = fields.Boolean(default=True)
    notes = fields.Text()

    _sql_constraints = [
        ("agri_stock_policy_unique", "unique(duka_id, product_id)", "A stock policy already exists for this duka and product."),
    ]

    @api.constrains("min_qty", "max_qty", "reorder_qty")
    def _check_quantities(self):
        for rec in self:
            if rec.min_qty < 0 or rec.max_qty < 0 or rec.reorder_qty < 0:
                raise ValidationError("Stock policy quantities cannot be negative.")
            if rec.max_qty and rec.max_qty < rec.min_qty:
                raise ValidationError("Maximum quantity cannot be less than minimum quantity.")

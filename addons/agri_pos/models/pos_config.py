from odoo import fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    agri_duka_id = fields.Many2one("agri.duka", string="Linked Duka")

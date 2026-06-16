from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PosConfig(models.Model):
    _inherit = "pos.config"

    agri_duka_id = fields.Many2one(
        "agri.duka",
        string="Linked Duka",
        tracking=True,
        help="Duka represented by this POS configuration.",
    )
    agri_region_id = fields.Many2one(
        "agri.region",
        related="agri_duka_id.region_id",
        string="Agri Region",
        store=True,
        readonly=True,
    )
    agri_duka_status = fields.Selection(
        related="agri_duka_id.status",
        string="Duka Status",
        store=True,
        readonly=True,
    )
    agri_enable_farmer_context = fields.Boolean(
        string="Enable Farmer Context",
        default=True,
        help="Allows POS orders from this configuration to be linked to farmers.",
    )
    agri_allow_mobile_reference = fields.Boolean(
        string="Allow Mobile Money Reference",
        default=True,
        help="Allows POS orders to capture mobile money references.",
    )
    agri_require_active_duka = fields.Boolean(
        string="Require Active Duka",
        default=True,
        help="Blocks use of inactive dukas on this POS configuration.",
    )

    @api.constrains("agri_duka_id", "agri_require_active_duka")
    def _check_agri_duka_is_active(self):
        for config in self:
            if (
                config.agri_duka_id
                and config.agri_require_active_duka
                and config.agri_duka_id.status != "active"
            ):
                raise ValidationError("The linked duka must be active before it can be used for POS operations.")

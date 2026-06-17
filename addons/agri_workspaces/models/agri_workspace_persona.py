from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriWorkspacePersona(models.Model):
    _name = "agri.workspace.persona"
    _description = "Agri Workspace Persona"
    _order = "sequence, name"

    name = fields.Char(required=True)
    code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    persona_type = fields.Selection(
        [
            ("administrator", "Administrator"),
            ("operations_manager", "Operations Manager"),
            ("duka_manager", "Duka Manager"),
            ("field_agent", "Field Agent"),
            ("inventory_officer", "Inventory Officer"),
            ("finance_officer", "Finance Officer"),
            ("pos_cashier", "POS Cashier"),
            ("reporting_user", "Reporting User"),
        ],
        required=True,
    )
    primary_group_id = fields.Many2one("res.groups", string="Primary Security Group", ondelete="restrict")
    menu_summary = fields.Char(help="Human-readable summary of the menu/workspace exposed for this persona.")
    workflow_summary = fields.Text(help="Main operational responsibilities covered by this persona.")
    implementation_notes = fields.Text(help="Current implementation limits and next hardening notes.")
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("agri_workspace_persona_code_unique", "unique(code)", "Persona code must be unique."),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._normalize_vals(vals)
        return super().create(vals_list)

    def write(self, vals):
        vals = dict(vals)
        self._normalize_vals(vals)
        return super().write(vals)

    @api.model
    def _normalize_vals(self, vals):
        if vals.get("code"):
            vals["code"] = vals["code"].strip().upper()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()

    @api.constrains("code")
    def _check_code(self):
        for persona in self:
            if not persona.code or not persona.code.strip():
                raise ValidationError("Persona code is required.")

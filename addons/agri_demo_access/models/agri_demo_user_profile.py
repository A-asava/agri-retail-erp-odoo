from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriDemoUserProfile(models.Model):
    _name = "agri.demo.user.profile"
    _description = "Agri Demo User Profile"
    _order = "sequence, name"

    name = fields.Char(required=True)
    login = fields.Char(required=True, index=True)
    role_code = fields.Char(required=True, index=True)
    sequence = fields.Integer(default=10)
    persona_id = fields.Many2one("agri.workspace.persona", required=True, ondelete="restrict")
    primary_group_id = fields.Many2one("res.groups", required=True, ondelete="restrict")
    group_ids = fields.Many2many(
        "res.groups",
        "agri_demo_user_profile_group_rel",
        "profile_id",
        "group_id",
        string="Assigned Groups",
        help="Groups that should be assigned when the local demo user is created.",
    )
    region_id = fields.Many2one("agri.region", string="Demo Region", ondelete="set null")
    duka_id = fields.Many2one("agri.duka", string="Demo Duka", ondelete="set null")
    field_agent_id = fields.Many2one("agri.field.agent", string="Demo Field Agent", ondelete="set null")
    default_password = fields.Char(
        default="agri-demo-123",
        help="Local demo password only. Never use this value in production.",
    )
    workspace_summary = fields.Char()
    scope_summary = fields.Char()
    provisioning_notes = fields.Text()
    user_id = fields.Many2one("res.users", string="Linked Demo User", readonly=True, copy=False)
    user_state = fields.Selection(
        [
            ("pending", "Pending"),
            ("created", "Created"),
        ],
        compute="_compute_user_state",
        string="User State",
    )
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ("agri_demo_user_profile_login_unique", "unique(login)", "Demo login must be unique."),
        ("agri_demo_user_profile_role_code_unique", "unique(role_code)", "Demo role code must be unique."),
    ]

    @api.depends("login", "user_id")
    def _compute_user_state(self):
        Users = self.env["res.users"].sudo()
        for profile in self:
            linked_user = profile.user_id
            if not linked_user and profile.login:
                linked_user = Users.search([("login", "=", profile.login)], limit=1)
            profile.user_state = "created" if linked_user else "pending"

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
        if vals.get("login"):
            vals["login"] = vals["login"].strip().lower()
        if vals.get("role_code"):
            vals["role_code"] = vals["role_code"].strip().upper()
        if vals.get("name"):
            vals["name"] = vals["name"].strip()

    @api.constrains("login", "role_code")
    def _check_required_codes(self):
        for profile in self:
            if not profile.login or "@" not in profile.login:
                raise ValidationError("Demo login must be an email-style login.")
            if not profile.role_code or not profile.role_code.strip():
                raise ValidationError("Role code is required.")

    @api.constrains("primary_group_id", "group_ids")
    def _check_primary_group_is_assigned(self):
        for profile in self:
            if profile.primary_group_id and profile.primary_group_id not in profile.group_ids:
                raise ValidationError("The primary security group must be included in the assigned groups.")

    @api.constrains("persona_id", "primary_group_id")
    def _check_persona_group_alignment(self):
        for profile in self:
            if profile.persona_id.primary_group_id and profile.primary_group_id != profile.persona_id.primary_group_id:
                raise ValidationError("The profile primary group must match the workspace persona primary group.")

    def action_create_or_update_user(self):
        self.ensure_one()
        self._validate_profile_for_user_creation()

        Users = self.env["res.users"].sudo().with_context(
            no_reset_password=True,
            mail_create_nosubscribe=True,
            tracking_disable=True,
        )
        user = self.user_id.sudo() or Users.search([("login", "=", self.login)], limit=1)

        vals = self._prepare_user_vals()
        if user:
            user.write({
                "name": self.name,
                "email": self.login,
                "groups_id": [(6, 0, self.group_ids.ids)],
                "active": True,
            })
        else:
            partner = self._create_demo_partner()
            vals["partner_id"] = partner.id
            user = Users.create(vals)

        self.user_id = user.id
        self._link_user_to_operational_scope(user)

        return {
            "type": "ir.actions.act_window",
            "name": "Demo User",
            "res_model": "res.users",
            "res_id": user.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_create_or_update_selected_users(self):
        for profile in self:
            profile.action_create_or_update_user()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Demo users prepared",
                "message": "Selected demo user profiles have been created or updated for local demonstration.",
                "type": "success",
                "sticky": False,
            },
        }

    def action_open_user(self):
        self.ensure_one()
        user = self.user_id.sudo() or self.env["res.users"].sudo().search([("login", "=", self.login)], limit=1)
        if not user:
            return self.action_create_or_update_user()
        return {
            "type": "ir.actions.act_window",
            "name": "Demo User",
            "res_model": "res.users",
            "res_id": user.id,
            "view_mode": "form",
            "target": "current",
        }

    def action_open_persona(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Workspace Persona",
            "res_model": "agri.workspace.persona",
            "res_id": self.persona_id.id,
            "view_mode": "form",
            "target": "current",
        }

    def _validate_profile_for_user_creation(self):
        for profile in self:
            if not profile.group_ids:
                raise ValidationError("Assign at least one security group before creating a demo user.")
            if profile.primary_group_id not in profile.group_ids:
                raise ValidationError("The primary security group must be included before creating a demo user.")

    def _prepare_user_vals(self):
        self.ensure_one()
        company = self.env.company
        vals = {
            "name": self.name,
            "login": self.login,
            "email": self.login,
            "company_id": company.id,
            "company_ids": [(6, 0, [company.id])],
            "groups_id": [(6, 0, self.group_ids.ids)],
            "active": True,
            "tz": self.env.context.get("tz") or "Africa/Nairobi",
        }
        if self.default_password:
            vals["password"] = self.default_password
        return vals

    def _create_demo_partner(self):
        self.ensure_one()
        Partner = self.env["res.partner"].sudo().with_context(
            mail_create_nosubscribe=True,
            tracking_disable=True,
        )
        partner_vals = {
            "name": self.name,
            "email": self.login,
            "is_company": False,
            "comment": "Local Agri Retail ERP demo login partner. Do not use as production identity data.",
        }
        self._add_optional_partner_defaults(partner_vals)
        return Partner.create(partner_vals)

    def _add_optional_partner_defaults(self, partner_vals):
        Partner = self.env["res.partner"]
        field = Partner._fields.get("autopost_bills")
        if not field or "autopost_bills" in partner_vals:
            return

        if field.type == "selection":
            selection = field.selection
            if callable(selection):
                selection = selection(Partner)
            keys = [item[0] for item in selection or []]
            for preferred in ("never", "manual", "ask", "no", "none"):
                if preferred in keys:
                    partner_vals["autopost_bills"] = preferred
                    return
            if keys:
                partner_vals["autopost_bills"] = keys[0]
        elif field.type == "boolean":
            partner_vals["autopost_bills"] = False
        elif field.type in ("char", "text"):
            partner_vals["autopost_bills"] = "demo"
        elif field.type in ("integer", "float", "monetary"):
            partner_vals["autopost_bills"] = 0

    def _link_user_to_operational_scope(self, user):
        self.ensure_one()
        if self.region_id and self.role_code in ("ADMIN", "OPS"):
            self.region_id.sudo().write({"manager_user_id": user.id})
        if self.duka_id:
            self.duka_id.sudo().write({"manager_user_id": user.id})
        if self.field_agent_id:
            self.field_agent_id.sudo().write({"user_id": user.id})

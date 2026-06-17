from odoo import api, fields, models
from odoo.exceptions import ValidationError


class AgriAccountingModelBinding(models.Model):
    _name = "agri.accounting.model.binding"
    _description = "Agri Accounting Native Model Binding"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "company_id, name"

    name = fields.Char(required=True, tracking=True)
    active = fields.Boolean(default=True)
    company_id = fields.Many2one(
        "res.company",
        required=True,
        default=lambda self: self.env.company,
        tracking=True,
    )
    adapter_profile_id = fields.Many2one(
        "agri.accounting.adapter.profile",
        string="Native Adapter Profile",
        tracking=True,
        help="Selected adapter profile that should receive the bridge configuration once accounts and journals are mapped.",
    )
    accounting_config_id = fields.Many2one(
        "agri.accounting.config",
        string="Bridge Accounting Configuration",
        tracking=True,
    )
    receivable_account_id = fields.Many2one(
        "account.account",
        string="Farmer Receivable Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    revenue_account_id = fields.Many2one(
        "account.account",
        string="Agri Revenue Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    mpesa_clearing_account_id = fields.Many2one(
        "account.account",
        string="M-Pesa Clearing Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    airtel_clearing_account_id = fields.Many2one(
        "account.account",
        string="Airtel Money Clearing Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    cash_clearing_account_id = fields.Many2one(
        "account.account",
        string="Cash Clearing Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    credit_control_account_id = fields.Many2one(
        "account.account",
        string="Credit Control Account",
        domain="[('deprecated', '=', False)]",
        tracking=True,
    )
    sale_journal_id = fields.Many2one(
        "account.journal",
        string="Agri Sale Journal",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
    )
    cash_journal_id = fields.Many2one(
        "account.journal",
        string="Cash Journal",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
    )
    mpesa_journal_id = fields.Many2one(
        "account.journal",
        string="M-Pesa Journal",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
    )
    airtel_journal_id = fields.Many2one(
        "account.journal",
        string="Airtel Money Journal",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
    )
    credit_journal_id = fields.Many2one(
        "account.journal",
        string="Credit Journal",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
    )
    output_tax_id = fields.Many2one(
        "account.tax",
        string="Optional Output Tax",
        domain="[('company_id', '=', company_id)]",
        tracking=True,
        help="Reserved for the future invoice/tax milestone. Journal-entry posting remains tax-neutral unless finance enables tax mapping.",
    )
    native_account_models_ready = fields.Boolean(compute="_compute_setup_state", store=True)
    setup_state = fields.Selection(
        [
            ("missing_native_models", "Missing Native Models"),
            ("missing_mapping", "Missing Model Mapping"),
            ("ready_for_bridge", "Ready for Bridge"),
        ],
        compute="_compute_setup_state",
        store=True,
        tracking=True,
    )
    readiness_message = fields.Text(compute="_compute_setup_state", store=True)
    required_model_summary = fields.Text(compute="_compute_setup_state", store=True)
    notes = fields.Text()

    def _required_native_models(self):
        return [
            "account.account",
            "account.journal",
            "account.move",
            "account.move.line",
            "account.tax",
            "res.partner",
            "sale.order",
            "agri.accounting.event",
            "agri.accounting.posting.rule",
            "agri.accounting.posting.plan",
        ]

    def _model_exists(self, model_name):
        try:
            self.env[model_name]
            return True
        except KeyError:
            return False

    def _missing_required_components(self):
        self.ensure_one()
        missing = []
        required_fields = [
            ("adapter_profile_id", "native adapter profile"),
            ("receivable_account_id", "farmer receivable account"),
            ("revenue_account_id", "agri revenue account"),
            ("mpesa_clearing_account_id", "M-Pesa clearing account"),
            ("airtel_clearing_account_id", "Airtel Money clearing account"),
            ("cash_clearing_account_id", "cash clearing account"),
            ("credit_control_account_id", "credit control account"),
            ("sale_journal_id", "sale journal"),
            ("cash_journal_id", "cash journal"),
            ("mpesa_journal_id", "M-Pesa journal"),
            ("airtel_journal_id", "Airtel Money journal"),
            ("credit_journal_id", "credit journal"),
        ]
        for field_name, label in required_fields:
            if not self[field_name]:
                missing.append(label)
        return missing

    @api.depends(
        "adapter_profile_id",
        "receivable_account_id",
        "revenue_account_id",
        "mpesa_clearing_account_id",
        "airtel_clearing_account_id",
        "cash_clearing_account_id",
        "credit_control_account_id",
        "sale_journal_id",
        "cash_journal_id",
        "mpesa_journal_id",
        "airtel_journal_id",
        "credit_journal_id",
    )
    def _compute_setup_state(self):
        required_models = self._required_native_models()
        available_models = [model for model in required_models if self._model_exists(model)]
        missing_models = sorted(set(required_models) - set(available_models))
        model_summary = "Available native accounting bridge models: %s." % ", ".join(available_models)

        for binding in self:
            binding.required_model_summary = model_summary
            binding.native_account_models_ready = not missing_models
            if missing_models:
                binding.setup_state = "missing_native_models"
                binding.readiness_message = "Missing required native/accounting models: %s." % ", ".join(missing_models)
                continue

            missing_components = binding._missing_required_components()
            if missing_components:
                binding.setup_state = "missing_mapping"
                binding.readiness_message = "Native models are installed, but mapping is incomplete. Missing: %s." % ", ".join(missing_components)
                continue

            binding.setup_state = "ready_for_bridge"
            binding.readiness_message = "Native Odoo accounting models are mapped to the agri bridge and posting rules can be synchronized."

    def _account_domain(self, code):
        self.ensure_one()
        domain = [("code", "=", code)]
        Account = self.env["account.account"]
        if "company_ids" in Account._fields:
            domain.append(("company_ids", "in", [self.company_id.id]))
        elif "company_id" in Account._fields:
            domain.append(("company_id", "=", self.company_id.id))
        return domain

    def _find_or_create_account(self, code, name, account_type):
        self.ensure_one()
        Account = self.env["account.account"].with_company(self.company_id)
        account = Account.search(self._account_domain(code), limit=1)
        if account:
            return account

        vals = {
            "name": name,
            "code": code,
            "account_type": account_type,
        }
        if "company_ids" in Account._fields:
            vals["company_ids"] = [(6, 0, [self.company_id.id])]
        elif "company_id" in Account._fields:
            vals["company_id"] = self.company_id.id
        return Account.create(vals)

    def _find_or_create_journal(self, code, name, journal_type, default_account=False):
        self.ensure_one()
        Journal = self.env["account.journal"].with_company(self.company_id)
        journal = Journal.search([
            ("code", "=", code),
            ("company_id", "=", self.company_id.id),
        ], limit=1)
        if journal:
            return journal

        vals = {
            "name": name,
            "code": code,
            "type": journal_type,
            "company_id": self.company_id.id,
        }
        if default_account and "default_account_id" in Journal._fields:
            vals["default_account_id"] = default_account.id
        return Journal.create(vals)

    def action_create_demo_native_model_setup(self):
        for binding in self:
            receivable = binding._find_or_create_account("AGRI1100", "Agri Farmer Receivable", "asset_receivable")
            revenue = binding._find_or_create_account("AGRI4100", "Agri Input Sales Revenue", "income")
            mpesa = binding._find_or_create_account("AGRI1201", "M-Pesa Clearing", "asset_current")
            airtel = binding._find_or_create_account("AGRI1202", "Airtel Money Clearing", "asset_current")
            cash = binding._find_or_create_account("AGRI1200", "Agri Cash Clearing", "asset_current")
            credit = binding._find_or_create_account("AGRI1300", "Agri Credit Control", "asset_receivable")

            sale_journal = binding._find_or_create_journal("AGRS", "Agri Sales Journal", "general", revenue)
            cash_journal = binding._find_or_create_journal("AGRC", "Agri Cash Journal", "general", cash)
            mpesa_journal = binding._find_or_create_journal("AGMP", "Agri M-Pesa Journal", "general", mpesa)
            airtel_journal = binding._find_or_create_journal("AGAT", "Agri Airtel Money Journal", "general", airtel)
            credit_journal = binding._find_or_create_journal("AGCR", "Agri Credit Journal", "general", credit)

            binding.write({
                "receivable_account_id": receivable.id,
                "revenue_account_id": revenue.id,
                "mpesa_clearing_account_id": mpesa.id,
                "airtel_clearing_account_id": airtel.id,
                "cash_clearing_account_id": cash.id,
                "credit_control_account_id": credit.id,
                "sale_journal_id": sale_journal.id,
                "cash_journal_id": cash_journal.id,
                "mpesa_journal_id": mpesa_journal.id,
                "airtel_journal_id": airtel_journal.id,
                "credit_journal_id": credit_journal.id,
            })
            binding.action_sync_bridge_configuration()
        return True

    def _get_or_create_bridge_config(self):
        self.ensure_one()
        Config = self.env["agri.accounting.config"].with_company(self.company_id)
        config = self.accounting_config_id or Config.get_default_config(self.company_id)
        if not config:
            config = Config.create({
                "name": "Agri Native Accounting Configuration - %s" % self.company_id.name,
                "company_id": self.company_id.id,
            })
        return config

    def action_sync_bridge_configuration(self):
        for binding in self:
            config = binding._get_or_create_bridge_config()
            config.write({
                "receivable_account_id": binding.receivable_account_id.id,
                "revenue_account_id": binding.revenue_account_id.id,
                "cash_journal_id": binding.cash_journal_id.id,
                "mpesa_journal_id": binding.mpesa_journal_id.id,
                "airtel_journal_id": binding.airtel_journal_id.id,
                "credit_journal_id": binding.credit_journal_id.id,
            })
            vals = {"accounting_config_id": config.id}
            if binding.adapter_profile_id:
                binding.adapter_profile_id.accounting_config_id = config.id
            binding.write(vals)
        return True

    def _xml_ref(self, xmlid):
        return self.env.ref(xmlid, raise_if_not_found=False)

    def action_apply_to_posting_rules(self):
        for binding in self:
            if binding.setup_state != "ready_for_bridge":
                raise ValidationError(binding.readiness_message or "Complete native accounting model setup before applying posting rules.")
            if not binding.accounting_config_id:
                binding.action_sync_bridge_configuration()

            profile = binding.adapter_profile_id
            rule_values = [
                (
                    "agri_accounting_posting.posting_rule_sale_invoice_candidate",
                    binding.sale_journal_id,
                    binding.receivable_account_id,
                    binding.revenue_account_id,
                ),
                (
                    "agri_accounting_posting.posting_rule_mobile_mpesa",
                    binding.mpesa_journal_id,
                    binding.mpesa_clearing_account_id,
                    binding.receivable_account_id,
                ),
                (
                    "agri_accounting_posting.posting_rule_mobile_airtel",
                    binding.airtel_journal_id,
                    binding.airtel_clearing_account_id,
                    binding.receivable_account_id,
                ),
                (
                    "agri_accounting_posting.posting_rule_credit_receivable",
                    binding.credit_journal_id,
                    binding.receivable_account_id,
                    binding.credit_control_account_id,
                ),
            ]
            for xmlid, journal, debit, credit in rule_values:
                rule = binding._xml_ref(xmlid)
                if not rule:
                    continue
                rule.write({
                    "adapter_profile_id": profile.id if profile else False,
                    "journal_id": journal.id,
                    "debit_account_id": debit.id,
                    "credit_account_id": credit.id,
                    "allow_auto_post": False,
                })
        return True

    def action_open_bridge_config(self):
        self.ensure_one()
        if not self.accounting_config_id:
            raise ValidationError("Sync the bridge configuration before opening it.")
        return {
            "type": "ir.actions.act_window",
            "name": "Agri Accounting Configuration",
            "res_model": "agri.accounting.config",
            "res_id": self.accounting_config_id.id,
            "view_mode": "form",
            "target": "current",
        }

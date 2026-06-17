{
    "name": "Agri Retail Accounting Posting Readiness",
    "summary": "Posting-rule and dry-run readiness layer before formal account.move creation.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Accounting",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_accounting", "agri_accounting_engine"],
    "data": [
        "security/ir.model.access.csv",
        "data/agri_accounting_posting_demo.xml",
        "views/agri_accounting_posting_rule_views.xml",
        "views/agri_accounting_posting_plan_views.xml",
        "views/agri_accounting_event_views.xml",
        "views/agri_accounting_posting_menus.xml",
    ],
    "installable": True,
}

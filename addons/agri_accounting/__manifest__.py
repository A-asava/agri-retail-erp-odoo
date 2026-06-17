{
    "name": "Agri Retail Accounting",
    "summary": "Accounting readiness, bridge events, and finance posting preparation for agri retail workflows.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Accounting",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_payments", "account"],
    "data": [
        "security/ir.model.access.csv",
        "data/agri_accounting_demo.xml",
        "views/agri_accounting_config_views.xml",
        "views/agri_accounting_event_views.xml",
        "views/agri_accounting_menus.xml",
    ],
    "installable": True,
}

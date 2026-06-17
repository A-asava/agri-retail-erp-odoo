{
    "name": "Agri Retail Accounting Model Setup",
    "summary": "Binds native Odoo accounting models to agri accounting bridge and posting rules.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Accounting",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": [
        "agri_accounting_native_move",
        "account",
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/agri_accounting_model_setup_demo.xml",
        "views/agri_accounting_model_binding_views.xml",
        "views/agri_accounting_model_setup_menus.xml",
    ],
    "installable": True,
}

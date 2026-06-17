{
    "name": "Agri Retail Workspaces",
    "summary": "Persona-specific menus and workspace actions for agri retail operations.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Retail",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": [
        "agri_core",
        "agri_inventory",
        "agri_sales",
        "agri_payments",
        "agri_pos",
        "agri_reports",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/agri_workspace_persona_views.xml",
        "views/agri_workspace_menus.xml",
        "data/agri_workspace_persona_demo.xml",
    ],
    "installable": True,
}

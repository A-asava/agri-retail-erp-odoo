{
    "name": "Agri Retail Inventory",
    "summary": "Duka stock policy, stock observation, and replenishment support.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Inventory",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_core", "stock", "product", "purchase"],
    "data": [
        "security/ir.model.access.csv",
        "views/agri_inventory_menus.xml",
        "views/agri_input_catalog_views.xml",
        "views/agri_stock_policy_views.xml",
        "views/agri_duka_stock_observation_views.xml",
        "data/agri_inventory_demo.xml",
    ],
    "installable": True,
}

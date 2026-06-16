{
    "name": "Agri Retail Sales",
    "summary": "Farmer order and rural retail sales extensions for Odoo Sales.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Sales",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_core", "agri_inventory", "sale_management", "account", "stock"],
    "data": [
        "security/ir.model.access.csv",
        "views/agri_sales_menus.xml",
        "views/sale_order_views.xml",
    ],
    "installable": True,
}

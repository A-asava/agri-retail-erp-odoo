{
    "name": "Agri Retail POS",
    "summary": "Farmer and duka linkage for Odoo Point of Sale.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Point of Sale",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_sales", "point_of_sale"],
    "data": [
        "security/ir.model.access.csv",
        "views/pos_config_views.xml",
        "views/pos_order_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "agri_pos/static/src/js/agri_pos_placeholder.js",
            "agri_pos/static/src/xml/agri_pos_placeholder.xml",
        ]
    },
    "installable": True,
}

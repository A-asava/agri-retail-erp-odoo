{
    "name": "Agri Retail Reports",
    "summary": "Operational reporting actions for rural retail ERP.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Reporting",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_core", "agri_inventory", "agri_sales", "agri_payments", "agri_pos", "web"],
    "data": [
        "security/ir.model.access.csv",
        "views/agri_operational_snapshot_views.xml",
        "views/agri_reports_menus.xml",
        "reports/farmer_purchase_history_report.xml",
        "data/agri_reports_demo.xml",
    ],
    "installable": True,
}

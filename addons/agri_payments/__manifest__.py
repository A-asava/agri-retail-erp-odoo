{
    "name": "Agri Retail Payments",
    "summary": "Mobile money references, credit ledger, and repayment tracking.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Accounting",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": ["agri_sales", "account"],
    "data": [
        "security/ir.model.access.csv",
        "views/agri_payments_menus.xml",
        "views/agri_mobile_payment_views.xml",
        "views/agri_credit_ledger_views.xml",
        "views/sale_order_payment_views.xml",
    ],
    "installable": True,
}

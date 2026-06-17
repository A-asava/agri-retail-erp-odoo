{
    "name": "Agri Retail Demo Access",
    "summary": "Demo login profile matrix and safe local user provisioning for agri retail personas.",
    "version": "18.0.1.0.0",
    "category": "Agriculture/Administration",
    "author": "Saidi Abdulaziz",
    "license": "LGPL-3",
    "depends": [
        "agri_workspaces",
        "agri_accounting",
        "agri_pos",
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/agri_demo_user_profiles.xml",
        "views/agri_demo_user_profile_views.xml",
    ],
    "installable": True,
}

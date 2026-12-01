# -*- coding: utf-8 -*-
{
    'name': 'Contacts Pro',
    'version': '20.0.1.0.0',
    'sequence': 145,
    'category': 'Sales/CRM',
    'summary': 'Executive Contacts Dashboard, CRM Segmentation, Interaction Logs, and Profile Reports',
    'description': """
Contacts Pro
============

Extends Odoo Contacts with professional CRM & directory capabilities:
- Executive OWL 3 Dashboard with KPIs, Lifecycle Pipeline, Country & Tier analytics
- Auto-sequenced Contact IDs (CNT/00001) & Profile Completeness Score
- Customer / Vendor / Partner / Lead segmentation, Tiers (VIP/Gold/Silver), & Social links
- Multi-channel Interaction Logs & Quick-Log Wizard synced with Chatter
- Printable QWeb PDF Contact Profile Sheet
    """,
    'author': 'Md Al Amin Islam',
    'maintainer': 'Md Al Amin Islam',
    'license': 'LGPL-3',
    'depends': [
        'contacts',
        'mail',
    ],
    'data': [
        'security/contacts_pro_security.xml',
        'security/ir.access.csv',
        'data/ir_sequence_data.xml',
        'wizard/log_interaction_wizard_views.xml',
        'report/contact_profile_report.xml',
        'views/contact_interaction_views.xml',
        'views/res_partner_views.xml',
        'views/contacts_dashboard_views.xml',
        'views/contacts_menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'contacts_pro/static/src/dashboard/contacts_dashboard.scss',
            'contacts_pro/static/src/dashboard/contacts_dashboard.xml',
            'contacts_pro/static/src/dashboard/contacts_dashboard.js',
        ],
    },
    'post_init_hook': '_post_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
}

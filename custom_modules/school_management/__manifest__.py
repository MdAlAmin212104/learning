# -*- coding: utf-8 -*-
{
    'name': 'School Management',
    'version': '20.0.1.0.0',
    'sequence': 10,
    'category': 'Education',
    'summary': 'Comprehensive school operations, student, faculty, and academic management',
    'description': """
School Management System
========================

A complete solution for managing daily school operations and academic workflows.

Key Features:
-------------
    - Student admissions, profiles, and enrollment tracking
    - Teacher and staff directory management
    - Class, section, subject, and timetable organization
    - Attendance tracking and exam/grade management
    - Parent communication and fee administration
    """,
    'author': 'Md Al Amin Islam',
    'maintainer': 'Md Al Amin Islam',
    'contributors': [
        'Md Al Amin Islam',
    ],
    'website': 'https://www.example.com',
    'support': 'support@example.com',
    'live_test_url': '',
    'license': 'LGPL-3',
    'price': 0.0,
    'currency': 'USD',
    'depends': [
        'base',
        'mail',
        'portal',
    ],
    'external_dependencies': {
        'python': [],  # e.g. ['requests']
        'bin': [],     # e.g. ['wkhtmltopdf']
    },
    'data': [
        'security/school_security.xml',
        'security/ir.access.csv',
        'data/ir_sequence_data.xml',
        'data/school_subject_data.xml',
        'wizard/student_enroll_wizard_views.xml',
        'wizard/student_portal_wizard_views.xml',
        'report/school_student_report.xml',
        'views/school_subject_views.xml',
        'views/school_teacher_views.xml',
        'views/school_classroom_views.xml',
        'views/school_student_views.xml',
        'views/school_admission_views.xml',
        'views/school_dashboard_views.xml',
        'views/school_portal_templates.xml',
        'views/school_menus.xml',
    ],
    'demo': [
        'demo/school_demo.xml',
    ],
    'images': [
        # 'static/description/banner.png',
    ],
    'assets': {
        'web.assets_backend': [
            'school_management/static/src/scss/school_management.scss',
            'school_management/static/src/dashboard/school_dashboard.scss',
            'school_management/static/src/dashboard/school_dashboard.xml',
            'school_management/static/src/dashboard/school_dashboard.js',
        ],
    },
    'countries': [],     # Optional ISO country codes, e.g. ['bd']
    'cloc_exclude': [],  # Paths excluded from Odoo cloc count
    'pre_init_hook': '',
    'post_init_hook': '_post_init_hook',
    'uninstall_hook': '',
    'installable': True,
    'application': True,
    'auto_install': False,
}

# -*- coding: utf-8 -*-
{
    'name': "UNA Payroll Reports",
    'summary': "Custom payroll reports with sleek and clean design",
    'description': """
        Custom payroll reporting system with:
        - Employee payroll summary reports
        - Department-wise payroll analysis
        - Tax and deduction breakdowns
        - Clean and modern UI design
    """,
    'author': "UNA",
    'website': "https://www.una.com",
    'category': 'Human Resources/Payroll',
    'version': '1.0.0',
    'depends': [
        'base',
        'hr',
        'hr_payroll',
        'account',
        'web',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/payroll_report_views.xml',
        'views/payroll_dashboard_views.xml',
        'views/menu_views.xml',
        'report/payroll_report_templates.xml',
        'report/payroll_reports.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}


# -*- coding: utf-8 -*-
{
    'name': 'EcoFlow',
    'version': '17.0.1.5.0',
    'category': 'EcoFlow',
    'summary': 'EcoFlow Custom Module with Email Notifications',
    'description': """
        EcoFlow Module
        ===============
        Custom module for EcoFlow business processes with automated email notifications.
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'mrp',
    ],
    'data': [
        # Security
        'security/groups.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/ir_sequence_data.xml',
        
        # Views
        'views/ecoflow_product_views.xml',
        'views/ecoflow_bom_views.xml',
        'views/ecoflow_eco_views.xml',
        'views/ecoflow_reports.xml',
        'views/ecoflow_menus.xml',
        'views/res_users_views.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
}

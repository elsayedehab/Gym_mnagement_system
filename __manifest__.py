{
    'name': 'Gym Management System',
    'version': '1.0',
    'category': 'Health',
    'summary': 'Manage Gym Members, Memberships, and Coaching (Odoo 18 Enterprise)',
    'description': """
Gym Management System for Odoo 18:
----------------------------------
* Member profiles integrated with Contacts.
* Membership plan tracking (Active/Expired).
* Body measurements and progress tracking.
* Fully compatible with Odoo 18 Enterprise UI.
    """,
    'author': 'Elsayed Ehab',
    'website': 'https://www.linkedin.com/in/sayed-ehab-a90178247',
    'depends': [
        'base', 
        'mail', 
        'account'  
    ],
    'data': [
        'security/ir.model.access.csv',     
        'data/subscription_cron.xml',        
        'data/ir_sequence_data.xml',        
        'views/gym_member_views.xml',       
        'views/gym_subscription_views.xml',       
        'views/menus.xml',                  
    ],
    'assets': {
        'web.assets_backend': [
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
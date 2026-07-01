{
    'name': 'HR Expiry Notifications',
    'version': '17.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Automatic notifications for Visa, ID, and Passport expiry',
    'description': """
        This module sends notifications (activities) to HR 1 month before
        the expiry of Employee Visa, ID, and Passport.
    """,
    'author': 'Concept Solutions LLC',
    'company': 'Concept Solutions LLC',
    'maintainer': 'Concept Solutions LLC',
    'website': 'https://www.csloman.com',
    'depends': ['hr', 'hr_employee_tag_tracking', 'hr_employee_passport'],
    'data': [
        'data/ir_cron_data.xml',
        'views/hr_employee_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}

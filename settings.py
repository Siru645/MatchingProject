
from os import environ


SESSION_CONFIGS = [
    dict(
        name='DA_One',
        app_sequence=['instruction', 'preference', 'mechanisms', 'survey_payment'],
        num_demo_participants=12,
        treatment='DA_O' #Treatment identifier stored in 'treatment'
    ),
    dict(
        name='DA_Pairwise',
        app_sequence=['instruction', 'preference', 'mechanisms_p', 'survey_payment'],
        num_demo_participants=12,
        treatment='DA_P'
    ),
    dict(
        name='TTC_One',
        app_sequence=['instruction', 'preference', 'mechanisms', 'survey_payment'],
        num_demo_participants=12,
        treatment='TTC_O'
    ),
    dict(
        name='TTC_Pairwise',
        app_sequence=['instruction', 'preference', 'mechanisms_p', 'survey_payment'],
        num_demo_participants=12,
        treatment='TTC_P'
    )
]

# if you set a property in SESSION_CONFIG_DEFAULTS, it will be inherited by all configs
# in SESSION_CONFIGS, except those that explicitly override it.
# the session config can be accessed from methods in your apps as self.session.config,
# e.g. self.session.config['participation_fee']

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1.00,
    participation_fee=5.00,
    doc=""
)

PARTICIPANT_FIELDS = []
SESSION_FIELDS = []


ROOMS = [
    dict(
        name='econ101',
        display_name='Econ 101 class',
        participant_label_file='_rooms/excenlab.txt',
    ),
    dict(
        name='econ102',
        display_name='Econ 102 class',
        participant_label_file='_rooms/excenlab.txt',
    ),
    dict(name='live_demo', display_name='Room for live demo (no participant labels)'),
]

# ISO-639 code
# for example: de, fr, ja, ko, zh-hans
LANGUAGE_CODE = 'en'

# e.g. EUR, GBP, CNY, JPY
REAL_WORLD_CURRENCY_CODE = 'USD'
USE_POINTS = False

ADMIN_USERNAME = 'admin'
# for security, best to set admin password in an environment variable
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD')

DEMO_PAGE_INTRO_HTML = """ """

SECRET_KEY = '6235384323911'


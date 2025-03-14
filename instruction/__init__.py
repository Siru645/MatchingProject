# instruction/__init__.py
from otree.api import *
import random

doc = """
This file   includes the welcome page, instructions and examples for Part 1, and a comprehension check 
"""

class C(BaseConstants):
    NAME_IN_URL = 'comprehension_check'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    NUM_TYPES = 3
    CORRECT_ANSWERS = {
        'q1': 'School C',
        'q2': 'Some other student’s definitive answer to the same question',
        'q3': 'An urn containing 7 balls labeled $10 and 3 balls labeled $0',
        'q4': 'An urn containing some balls labeled $15 and some labeled $0',
    }

def creating_session(self):
    players = self.get_players()
    players_per_type = len(players) // C.NUM_TYPES
    types = ([1] * players_per_type + [2] * players_per_type + [3] * players_per_type)
    random.shuffle(types)
    for p, type_number in zip(players, types):
        p.participant_type = type_number  # Store in player model for data export
        p.participant.vars['type'] = type_number
        print(f"Player {p.id_in_group} assigned type {type_number}")

class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass


class Player(BasePlayer):
    # Add a field to store participant type
    participant_type = models.IntegerField()  # This will appear in the data

    # Questions remain in fixed order
    q1 = models.StringField(
        choices=['School A', 'School B', 'School C',
                 'Some other student’s definitive answer to the same question'],
        widget=widgets.RadioSelect
    )

    q2 = models.StringField(
        choices=['School A', 'School B', 'School C',
                 'Some other student’s definitive answer to the same question'],
        widget=widgets.RadioSelect
    )

    q3 = models.StringField(
        choices=['An urn containing 4 balls labeled $15 and 6 balls labeled $0',
                 'An urn containing some balls labeled $15 and some labeled $0',
                 'An urn containing 7 balls labeled $10 and 3 balls labeled $0'],
        widget=widgets.RadioSelect
    )

    q4 = models.StringField(
        choices=['An urn containing 4 balls labeled $15 and 6 balls labeled $0',
                 'An urn containing some balls labeled $15 and some labeled $0',
                 'An urn containing 7 balls labeled $10 and 3 balls labeled $0'],
        widget=widgets.RadioSelect
    )



class ComprehensionCheck(Page):
    form_model = 'player'
    form_fields = ['q1', 'q2', 'q3', 'q4']

    def error_message(self, values):
        error_messages = {}
        correct_answers = C.CORRECT_ANSWERS

        for field in ['q1', 'q2', 'q3', 'q4']:
            if values.get(field) != correct_answers[field]:
                error_messages[field] = "The above answer is incorrect - please try again"

        return error_messages


class Welcome(Page):
    pass

class Examples(Page):
    pass

class Break(Page):
    pass

#page_sequence = [Welcome, ComprehensionCheck, Examples, Break]
page_sequence = [Welcome]
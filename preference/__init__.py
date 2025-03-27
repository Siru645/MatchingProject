#preference/__init__.py
from otree.api import *
from .tables import TABLES
import random

doc = """
This file includes Part 1: two rounds of preference elicitation 
"""

class C(BaseConstants):
    NAME_IN_URL = 'preference'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 2  # Two rounds
    TABLE_INSTRUCTIONS = {
        'Table1': {
            'A': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'B': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'C': 'get $15'
        },
        'Table2': {
            'A': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'B': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'C': 'get $15'
        },
        'Table3': {
            'A': 'get $15',
            'B': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'C': 'one ball will be drawn from the container with 7 balls labeled $15 and 3 labeled $8'
        },
        'Table4': {
            'A': 'get $15',
            'B': 'one ball will be drawn from the container with 7 balls labeled $15 and 3 labeled $8',
            'C': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8'
        },
        'Table5': {
            'A': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'B': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'C': 'one ball will be drawn from the container with 7 balls labeled $15 and 3 labeled $8'
        },
        'Table6': {
            'A': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'B': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'C': 'get $15'
        }
    }

class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass

class Player(BasePlayer):

    # Define fields to store answers
    ab = models.StringField(choices=['A is better than B', 'B is better than A', 'Cannot compare A and B'],
                                   widget=widgets.RadioSelect,)
    ac = models.StringField(choices=['A is better than C', 'C is better than A', 'Cannot compare A and C'],
                                   widget=widgets.RadioSelect,)
    bc = models.StringField(choices=['B is better than C', 'C is better than B', 'Cannot compare B and C'],
                                   widget=widgets.RadioSelect,)

    # Add field for irrationality indicator
    irrational_indicator = models.IntegerField(initial=0)  # 0=rational, 1=cyclical, 2=intransitive

    def check_rationality(self):
        # Define cyclical patterns
        cyclical_patterns = [
            ('A is better than B', 'C is better than A', 'B is better than C'),  # Case 4
            ('B is better than A', 'A is better than C', 'C is better than B'),  # Case 11
        ]

        # Define intransitive patterns
        intransitive_patterns = [
            ('A is better than B', 'C is better than A', 'Cannot compare B and C'),  # Case 6
            ('A is better than B', 'Cannot compare A and C', 'B is better than C'),  # Case 7
            ('B is better than A', 'A is better than C', 'Cannot compare B and C'),  # Case 12
            ('B is better than A', 'Cannot compare A and C', 'C is better than B'),  # Case 17
            ('Cannot compare A and B', 'A is better than C', 'C is better than B'),  # Case 20
            ('Cannot compare A and B', 'C is better than A', 'B is better than C'),  # Case 22
        ]

        current_pattern = (self.ab, self.ac, self.bc)

        if current_pattern in cyclical_patterns:
            self.irrational_indicator = 1
        elif current_pattern in intransitive_patterns:
            self.irrational_indicator = 2
        else:
            self.irrational_indicator = 0


class PrefElicitation(Page):
    form_model = 'player'
    form_fields = ['ab', 'ac', 'bc']

    @staticmethod
    def vars_for_template(player: Player):

        participant_type = player.participant.vars.get('type')
        current_round = player.round_number

        # Determine which table to show
        if current_round == 1:
            if participant_type == 1:
                table_name = 'Table1'
            elif participant_type == 2:
                table_name = 'Table2'
            else:
                table_name = 'Table3'
        else:
            if participant_type == 1:
                table_name = 'Table4'
            elif participant_type == 2:
                table_name = 'Table5'
            else:
                table_name = 'Table6'

        table_data = TABLES[table_name]


        return {
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'current_round': current_round,
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
            'page_title': f'Part 1 Round {current_round}',
        }

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # Check rationality after answers are submitted
        player.check_rationality()

        # Store the player's answers in participant.vars
        player.participant.vars[f'preference_{player.round_number}'] = {
            'ab': player.ab,
            'ac': player.ac,
            'bc': player.bc
        }

class WaitPage1(WaitPage):
    title_text = "Please wait"
    body_text = "Waiting for other participants to complete."
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 2

page_sequence = [PrefElicitation, WaitPage1]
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
            'X': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'Y': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'Z': 'get $15'
        },
        'Table2': {
            'X': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'Y': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'Z': 'get $15'
        },
        'Table3': {
            'X': 'get $15',
            'Y': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'Z': 'one ball will be drawn from the container with 7 balls labeled $15 and 3 labeled $8'
        },
        'Table4': {
            'X': 'get $15',
            'Y': 'one ball will be drawn from the container with 7 balls labeled $15 and 3 labeled $8',
            'Z': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8'
        },
        'Table5': {
            'X': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'Y': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'Z': 'one ball will be drawn from the container with 7 balls labeled $15 and 3 labeled $8'
        },
        'Table6': {
            'X': 'one ball will be drawn from the container with some balls labeled $18 and some labeled $8',
            'Y': 'one ball will be drawn from the container with 4 balls labeled $18 and 6 labeled $8',
            'Z': 'get $15'
        }
    }

class Subsession(BaseSubsession):
    pass

class Group(BaseGroup):
    pass

class Player(BasePlayer):

    # Define fields to store answers
    xy = models.StringField(choices=['X is better', 'Y is better', 'Cannot compare the two'],
                                   widget=widgets.RadioSelect,)
    xz = models.StringField(choices=['X is better', 'Z is better', 'Cannot compare the two'],
                                   widget=widgets.RadioSelect,)
    yz = models.StringField(choices=['Y is better', 'Z is better', 'Cannot compare the two'],
                                   widget=widgets.RadioSelect,)

    # Add field for irrationality indicator
    irrational_indicator = models.IntegerField(initial=0)  # 0=rational, 1=cyclical, 2=intransitive

    def check_rationality(self):
        # Define cyclical patterns
        cyclical_patterns = [
            ('X is better', 'Z is better', 'Y is better'),  # Case 4
            ('Y is better', 'X is better', 'Z is better'),  # Case 11
        ]

        # Define intransitive patterns
        intransitive_patterns = [
            ('X is better', 'Z is better', 'Cannot compare the two'),  # Case 6
            ('X is better', 'Cannot compare the two', 'Y is better'),  # Case 7
            ('Y is better', 'X is better', 'Cannot compare the two'),  # Case 12
            ('Y is better', 'Cannot compare the two', 'Z is better'),  # Case 17
            ('Cannot compare the two', 'X is better', 'Z is better'),  # Case 20
            ('Cannot compare the two', 'Z is better', 'Y is better'),  # Case 22
        ]

        current_pattern = (self.xy, self.xz, self.yz)

        if current_pattern in cyclical_patterns:
            self.irrational_indicator = 1
        elif current_pattern in intransitive_patterns:
            self.irrational_indicator = 2
        else:
            self.irrational_indicator = 0


class PrefElicitation(Page):
    form_model = 'player'
    form_fields = ['xy', 'xz', 'yz']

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
            'xy': player.xy,
            'xz': player.xz,
            'yz': player.yz
        }

class WaitPage1(WaitPage):
    title_text = "Please wait"
    body_text = "Waiting for other participants to complete."
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 2

page_sequence = [PrefElicitation, WaitPage1]
# new_preference/__init__.py
from otree.api import *
from .tables import TABLES
import random

doc = """
This file includes Part 1: two rounds of preference elicitation 
"""


class C(BaseConstants):
    NAME_IN_URL = 'new_preference'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 2  # Two rounds
    TABLE_INSTRUCTIONS = {
        'Table1': {
            'X': 'each ball pays $18 or $8, but the mix is not shown',
            'Y': 'each ball pays $15 or $10, but the mix is not shown',
            'Z': '6 balls pay $15 each, 4 balls pay $10 each'
        },
        'Table2': {
            'X': 'each ball pays $15 or $10, but the mix is not shown',
            'Y': 'each ball pays $18 or $8, but the mix is not shown',
            'Z': '6 balls pay $15 each, 4 balls pay $10 each'
        },
        'Table3': {
            'X': '6 balls pay $15 each, 4 balls pay $10 each',
            'Y': 'each ball pays $18 or $8, but the mix is not shown',
            'Z': '5 balls pay $18 each, 5 balls pay $8 each'
        },
        'Table4': {
            'X': '6 balls pay $15 each, 4 balls pay $10 each',
            'Y': '5 balls pay $18 each, 5 balls pay $8 each',
            'Z': 'each ball pays $18 or $8, but the mix is not shown'
        },
        'Table5': {
            'X': 'each ball pays $18 or $8, but the mix is not shown',
            'Y': 'each ball pays $15 or $10, but the mix is not shown',
            'Z': '5 balls pay $18 each, 5 balls pay $8 each'
        },
        'Table6': {
            'X': 'each ball pays $15 or $10, but the mix is not shown',
            'Y': 'each ball pays $18 or $8, but the mix is not shown',
            'Z': '6 balls pay $15 each, 4 balls pay $10 each'
        }
    }

    # Table order mapping based on table_order_group
    # Group 1: Original order
    # Group 2: Reversed order (Round 1 ⟷ Round 2)
    TABLE_ORDER = {
        1: {  # Original order
            1: {  # Round 1
                1: 'Table1',
                2: 'Table2',
                3: 'Table3'
            },
            2: {  # Round 2
                1: 'Table4',
                2: 'Table5',
                3: 'Table6'
            }
        },
        2: {  # Reversed order
            1: {  # Round 1
                1: 'Table4',
                2: 'Table5',
                3: 'Table6'
            },
            2: {  # Round 2
                1: 'Table1',
                2: 'Table2',
                3: 'Table3'
            }
        }
    }


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    # Define fields to store answers
    xy = models.StringField(choices=['X is better', 'Y is better', 'Cannot compare the two'],
                            widget=widgets.RadioSelect, )
    xz = models.StringField(choices=['X is better', 'Z is better', 'Cannot compare the two'],
                            widget=widgets.RadioSelect, )
    yz = models.StringField(choices=['Y is better', 'Z is better', 'Cannot compare the two'],
                            widget=widgets.RadioSelect, )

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
        table_order_group = player.participant.vars.get('table_order_group', 1)  # Default to group 1 if not set
        current_round = player.round_number

        # Determine which table to show based on table_order_group, type, and round
        table_name = C.TABLE_ORDER[table_order_group][current_round][participant_type]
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
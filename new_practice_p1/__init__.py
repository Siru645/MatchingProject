# practice_p1/__init__.py
from otree.api import *

from .practicetables import TABLES
import random

doc = """
Practice rounds for Part 1 (preference elicitation) with images and drawing simulation
"""


class C(BaseConstants):
    NAME_IN_URL = 'new_practice_p1'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 3
    TIMEOUT_SECONDS = 90

    LOTTERY_REALIZATIONS = {
        'pays $10 for sure': 10,
        '7 balls pay $12 each, 3 balls pay $5 each': 12,
        '4 balls pay $15 each, 6 balls pay $5 each': 5,
        'each ball pays $15 or $5 but the mix is not shown': 15
    }

    TABLE_INSTRUCTIONS = {
        'Table1': {
            'X': 'pays $10 for sure',
            'Y': '7 balls pay $12 each, 3 balls pay $5 each',
            'Z': '4 balls pay $15 each, 6 balls pay $5 each'
        },
        'Table2': {
            'X': '4 balls pay $15 each, 6 balls pay $5 each',
            'Y': 'each ball pays $15 or $5 but the mix is not shown',
            'Z': '7 balls pay $12 each, 3 balls pay $5 each'
        },
        'Table3': {
            'X': 'each ball pays $15 or $5 but the mix is not shown',
            'Y': '4 balls pay $15 each, 6 balls pay $5 each',
            'Z': 'pays $10 for sure'
        }
    }


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    xy = models.StringField(
        choices=['X is better', 'Y is better', 'Cannot compare the two'],
        widget=widgets.RadioSelect,
    )
    xz = models.StringField(
        choices=['X is better', 'Z is better', 'Cannot compare the two'],
        widget=widgets.RadioSelect,
    )
    yz = models.StringField(
        choices=['Y is better', 'Z is better', 'Cannot compare the two'],
        widget=widgets.RadioSelect,
    )

    selected_comparison = models.StringField()
    selected_school = models.StringField()
    payment_amount = models.CurrencyField()
    final_payment_made = models.BooleanField(initial=False)
    skip_drawing = models.BooleanField(initial=False)

    def get_table_name(self):
        return f'Table{self.round_number}'

    def select_random_question(self):
        self.selected_comparison = random.choice(['xy', 'xz', 'yz'])
        if self.selected_comparison == 'xy':
            answer = self.xy or self.random_answer('xy')
            schools = ['X', 'Y']
        elif self.selected_comparison == 'xz':
            answer = self.xz or self.random_answer('xz')
            schools = ['X', 'Z']
        else:  # 'yz'
            answer = self.yz or self.random_answer('yz')
            schools = ['Y', 'Z']

        if answer == f"{schools[0]} is better":
            self.selected_school = schools[0]
            self.calculate_payment()
        elif answer == f"{schools[1]} is better":
            self.selected_school = schools[1]
            self.calculate_payment()
        else:
            # If cannot compare, randomly select one of the schools
            self.selected_school = random.choice(schools)
            self.calculate_payment()

        # Check if we should skip the drawing simulation
        table_name = self.get_table_name()
        school_description = C.TABLE_INSTRUCTIONS[table_name][self.selected_school]
        self.skip_drawing = "pays $10 for sure" in school_description

        self.participant.vars[f'practice_p1_round{self.round_number}'] = {
            'selected_comparison': self.selected_comparison,
            'schools': schools,
            'answer': answer,
            'selected_school': self.field_maybe_none('selected_school'),
            'skip_drawing': self.skip_drawing,
            'xy': self.xy,
            'xz': self.xz,
            'yz': self.yz,
            'timeout_happened': False
        }

    def random_answer(self, comparison):
        if comparison == 'xy':
            return random.choice(['X is better', 'Y is better', 'Cannot compare the two'])
        elif comparison == 'xz':
            return random.choice(['X is better', 'Z is better', 'Cannot compare the two'])
        else:  # 'yz'
            return random.choice(['Y is better', 'Z is better', 'Cannot compare the two'])

    def calculate_payment(self):
        if not self.field_maybe_none('selected_school'):
            return

        table_name = self.get_table_name()
        lottery_description = C.TABLE_INSTRUCTIONS[table_name][self.selected_school]

        # Determine the payment amount based on the lottery description
        self.payment_amount = cu(C.LOTTERY_REALIZATIONS.get(lottery_description, 0))
        self.final_payment_made = True

        # Update participant vars with payment results
        round_data = self.participant.vars.get(f'practice_p1_round{self.round_number}', {})
        round_data['payment_amount'] = self.payment_amount
        self.participant.vars[f'practice_p1_round{self.round_number}'] = round_data


class PrefElicitation(Page):
    form_model = 'player'
    form_fields = ['xy', 'xz', 'yz']
    timeout_seconds = C.TIMEOUT_SECONDS

    @staticmethod
    def vars_for_template(player: Player):
        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        return {
            'table_data': table_data,
            'headers': table_data['headers'],
            'subheaders': table_data['subheaders'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'current_round': player.round_number,
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
            'page_title': f'Part 1 Practice Round {player.round_number}',
        }

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        if timeout_happened:
            player.xy = player.random_answer('xy')
            player.xz = player.random_answer('xz')
            player.yz = player.random_answer('yz')
            player.participant.vars[f'practice_p1_round{player.round_number}_answers'] = {
                'xy': player.xy,
                'xz': player.xz,
                'yz': player.yz,
                'timeout_happened': timeout_happened
            }
        player.select_random_question()


class DrawingSimulation(Page):
    @staticmethod
    def is_displayed(player: Player):
        # Skip this page if the selected school pays $10 for sure
        return not player.skip_drawing

    @staticmethod
    def vars_for_template(player: Player):
        round_data = player.participant.vars[f'practice_p1_round{player.round_number}']
        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        selected_school = round_data['selected_school']

        # Get the school description
        school_description = C.TABLE_INSTRUCTIONS[table_name][selected_school]

        return {
            'selected_comparison': round_data['selected_comparison'],
            'answer': round_data['answer'],
            'selected_school': selected_school,
            'school_description': school_description,
            'payment_amount': player.payment_amount,
            'round_number': player.round_number,
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
        }


class Results(Page):
    @staticmethod
    def vars_for_template(player: Player):
        round_data = player.participant.vars[f'practice_p1_round{player.round_number}']
        if player.field_maybe_none('payment_amount') is None:
            if player.field_maybe_none('selected_school') is None:
                player.selected_school = round_data.get('selected_school', 'X')
            player.calculate_payment()

        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        comparison = round_data['selected_comparison']
        comparison_display = {
            'xy': 'School X vs School Y',
            'xz': 'School X vs School Z',
            'yz': 'School Y vs School Z'
        }.get(comparison, 'Unknown comparison')
        selected_school_description = C.TABLE_INSTRUCTIONS[table_name][player.selected_school]
        timeout_happened = player.participant.vars.get(f'practice_p1_round{player.round_number}_answers', {}).get(
            'timeout_happened', False)

        return {
            'comparison_display': comparison_display,
            'selected_comparison': comparison,
            'round_number': player.round_number,
            'selected_school': player.selected_school,
            'payment_amount': player.payment_amount,
            'lottery_description': selected_school_description,
            'answer': round_data['answer'],
            'timeout_happened': timeout_happened,
            'table_data': table_data,
            'headers': table_data['headers'],
            'subheaders': table_data['subheaders'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
        }


class WaitForAllPlayers(WaitPage):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 3


class BreakPage(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 3


# page_sequence = [
#     PrefElicitation,
#     DrawingSimulation,
#     Results,
#     WaitForAllPlayers,
#     BreakPage
# ]

page_sequence = [
    PrefElicitation,
    DrawingSimulation,
    Results,
    WaitForAllPlayers,
    BreakPage
]
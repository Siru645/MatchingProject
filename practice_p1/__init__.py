# practice_p1/__init__.py
from otree.api import *

from instruction import BreakPage
from .practicetables import TABLES
import random

doc = """
Practice rounds for Part 1 (preference elicitation) with feedback after each round
"""

class C(BaseConstants):
    NAME_IN_URL = 'practice_p1'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 3
    TIMEOUT_SECONDS = 90

    LOTTERY_REALIZATIONS = {
        'get $10': 10,
        'one ball will be drawn from the container with 7 balls labeled $12 and 3 labeled $5': 12,
        'one ball will be drawn from the container with 4 balls labeled $15 and 6 labeled $5': 5,
        'one ball will be drawn from the container with some balls labeled $15 and some labeled $5': 15
    }

    TABLE_INSTRUCTIONS = {
        'Table1': {
            'X': 'get $10',
            'Y': 'one ball will be drawn from the container with 7 balls labeled $12 and 3 labeled $5',
            'Z': 'one ball will be drawn from the container with 4 balls labeled $15 and 6 labeled $5'
        },
        'Table2': {
            'X': 'one ball will be drawn from the container with 4 balls labeled $15 and 6 labeled $5',
            'Y': 'one ball will be drawn from the container with some balls labeled $15 and some labeled $5',
            'Z': 'one ball will be drawn from the container with 7 balls labeled $12 and 3 labeled $5'
        },
        'Table3': {
            'X': 'one ball will be drawn from the container with some balls labeled $15 and some labeled $5',
            'Y': 'one ball will be drawn from the container with 4 balls labeled $15 and 6 labeled $5',
            'Z': 'get $10'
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

    proportion_choice = models.StringField(
        choices=[
            ('X', 'School X'),
            ('Y', 'School Y'),
            ('Z', 'School Z')
        ],
        widget=widgets.RadioSelect,
        label="Based on the proportions above, which school would you like to choose for payment?"
    )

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
            self.selected_school = None

        self.participant.vars[f'practice_p1_round{self.round_number}'] = {
            'selected_comparison': self.selected_comparison,
            'schools': schools,
            'answer': answer,
            'selected_school': self.field_maybe_none('selected_school'),
            'needs_proportion_choice': answer == "Cannot compare the two",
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
        self.payment_amount = cu(C.LOTTERY_REALIZATIONS.get(lottery_description, 0))
        self.final_payment_made = True
        round_data = self.participant.vars.get(f'practice_p1_round{self.round_number}', {})
        round_data['payment_amount'] = self.payment_amount
        self.participant.vars[f'practice_p1_round{self.round_number}'] = round_data

    def calculate_proportions(self, schools):
        all_participants = self.session.get_participants()
        first_school_preferred = 0
        second_school_preferred = 0
        total_definitive = 0

        lottery_map = {
            'get $10': 'L1',
            'one ball will be drawn from the container with 7 balls labeled $12 and 3 labeled $5': 'L2',
            'one ball will be drawn from the container with 4 balls labeled $15 and 6 labeled $5': 'L3',
            'one ball will be drawn from the container with some balls labeled $15 and some labeled $5': 'L4'
        }

        table_name = self.get_table_name()
        first_lottery = C.TABLE_INSTRUCTIONS[table_name][schools[0]]
        second_lottery = C.TABLE_INSTRUCTIONS[table_name][schools[1]]
        first_lottery_type = lottery_map.get(first_lottery, first_lottery)
        second_lottery_type = lottery_map.get(second_lottery, second_lottery)

        round_key = f'practice_p1_round{self.round_number}'
        for p in all_participants:
            if round_key not in p.vars:
                continue
            round_data = p.vars[round_key]
            answers = {
                'xy': round_data.get('xy'),
                'xz': round_data.get('xz'),
                'yz': round_data.get('yz')
            }

            for comparison, pair in {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}.items():
                if not answers.get(comparison):
                    continue
                answer = answers[comparison]
                comp_first_lottery = C.TABLE_INSTRUCTIONS[table_name][pair[0]]
                comp_second_lottery = C.TABLE_INSTRUCTIONS[table_name][pair[1]]
                comp_first_lottery_type = lottery_map.get(comp_first_lottery, comp_first_lottery)
                comp_second_lottery_type = lottery_map.get(comp_second_lottery, comp_second_lottery)

                lottery_match = False
                flip_result = False
                if (comp_first_lottery_type == first_lottery_type and
                        comp_second_lottery_type == second_lottery_type):
                    lottery_match = True
                elif (comp_first_lottery_type == second_lottery_type and
                      comp_second_lottery_type == first_lottery_type):
                    lottery_match = True
                    flip_result = True

                if lottery_match and "Cannot compare" not in answer:
                    total_definitive += 1
                    if flip_result:
                        if f"{pair[1]} is better" in answer:
                            first_school_preferred += 1
                        else:
                            second_school_preferred += 1
                    else:
                        if f"{pair[0]} is better" in answer:
                            first_school_preferred += 1
                        else:
                            second_school_preferred += 1

        if total_definitive == 0:
            first_proportion = 50
            second_proportion = 50
        else:
            first_proportion = round((first_school_preferred / total_definitive) * 100)
            second_proportion = 100 - first_proportion

        return {
            'first_school': schools[0],
            'second_school': schools[1],
            'first_proportion': first_proportion,
            'second_proportion': second_proportion,
            'total_definitive': total_definitive
        }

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

class ProportionChoice(Page):
    form_model = 'player'
    form_fields = ['proportion_choice']

    @staticmethod
    def is_displayed(player: Player):
        round_data = player.participant.vars.get(f'practice_p1_round{player.round_number}', {})
        return (round_data.get('selected_comparison') is not None and
                round_data.get('needs_proportion_choice', False))

    @staticmethod
    def vars_for_template(player: Player):
        round_data = player.participant.vars[f'practice_p1_round{player.round_number}']
        schools = round_data['schools']
        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        lottery_descriptions = {
            school: C.TABLE_INSTRUCTIONS[table_name][school] for school in schools
        }
        proportions = player.calculate_proportions(schools)

        return {
            'comparison': round_data['selected_comparison'],
            'first_school': schools[0],
            'second_school': schools[1],
            'first_lottery': lottery_descriptions[schools[0]],
            'second_lottery': lottery_descriptions[schools[1]],
            'first_proportion': proportions['first_proportion'],
            'second_proportion': proportions['second_proportion'],
            'total_definitive': proportions['total_definitive'],
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
            'round_number': player.round_number,
            'valid_choices': schools  # Pass valid choices for template
        }

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        if not timeout_happened and player.proportion_choice:
            player.selected_school = player.proportion_choice
            round_data = player.participant.vars[f'practice_p1_round{player.round_number}']
            round_data['selected_school'] = player.selected_school
            round_data['choice_method'] = 'proportion'
            player.participant.vars[f'practice_p1_round{player.round_number}'] = round_data
            player.calculate_payment()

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
        timeout_happened = player.participant.vars.get(f'practice_p1_round{player.round_number}_answers', {}).get('timeout_happened', False)

        return {
            'comparison_display': comparison_display,
            'selected_comparison': comparison,
            'round_number': player.round_number,
            'selected_school': player.selected_school,
            'payment_amount': player.payment_amount,
            'lottery_description': selected_school_description,
            'answer': round_data['answer'],
            'timeout_happened': timeout_happened,
            'choice_method': round_data.get('choice_method', 'direct'),
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name]
        }

class WaitForAllPlayers(WaitPage):
    title_text = "Please wait"
    body_text = "Waiting for all participants to complete this part before continuing."

class BreakPage(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 3

page_sequence = [
    PrefElicitation,
    WaitForAllPlayers,
    ProportionChoice,
    Results,
    BreakPage
]
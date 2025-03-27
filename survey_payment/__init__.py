from otree.api import *
import random
from preference.tables import TABLES

doc = """
This is the final app for payment calculation and post-task survey
"""


class C(BaseConstants):
    NAME_IN_URL = 'survey_payment'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    ADMIN_PASSWORD = '2025'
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


def creating_session(subsession):
    for player in subsession.get_players():
        for pref_round in range(1, 3):
            if f'preference_{pref_round}' not in player.participant.vars:
                player.participant.vars[f'preference_{pref_round}'] = {'ab': '', 'ac': '', 'bc': ''}
        for mech_round in range(1, 5):
            if f'mechanisms_round{mech_round}' not in player.participant.vars:
                if 'mechanisms_data' in player.participant.vars and mech_round in player.participant.vars[
                    'mechanisms_data']:
                    player.participant.vars[f'mechanisms_round{mech_round}'] = \
                    player.participant.vars['mechanisms_data'][mech_round]
                else:
                    player.participant.vars[f'mechanisms_round{mech_round}'] = {'assigned_school': None}


class Player(BasePlayer):
    # Demographics
    age = models.IntegerField(label='1. How old are you?', min=13, max=125)

    gender = models.StringField(
        choices=[
            ['Male', 'Male'],
            ['Female', 'Female'],
            ['Other', 'Other'],
            ['I prefer not to say.', 'I prefer not to say.'],
        ],
        label='2. What is your gender?',
        widget=widgets.RadioSelect,
    )

    race = models.IntegerField(
        label="3. Which race or ethnicity best describes you? ",
        choices=[
            [1, 'White or Caucasian'],
            [2, 'Black or African-American'],
            [3, 'Hispanic or Latino'],
            [4, 'Asian'],
            [5, 'Native American'],
            [6, 'Mixed Race or Multi-Racial'],
            [7, 'Other'],
        ],
        widget=widgets.RadioSelect,
    )

    # academics
    study_year = models.IntegerField(
        label="4. What year are you?",
        choices=[
            [1, '1st-year undergraduate'],
            [2, '2nd-year undergraduate'],
            [3, '3rd-year undergraduate'],
            [4, '4th-year undergraduate'],
            [5, 'Graduate'],
            [0, 'Other'],
        ],
        widget=widgets.RadioSelect,
    )

    study_field = models.StringField(
        choices=[
            ['Arts and Humanities', 'Arts and Humanities'],
            ['Business', 'Business'],
            ['Economics', 'Economics'],
            ['Engineering', 'Engineering'],
            ['Finance', 'Finance'],
            ['Mathematics', 'Mathematics'],
            ['Medicine', 'Medicine'],
            ['Natural Science', 'Natural Science'],
            ['Psychology', 'Psychology'],
            ['Social Studies', 'Social Studies'],
            ['Other', 'Other'],
        ],
        label='5) What is your field of study',
        widget=widgets.RadioSelect,
    )

    gpa_avg = models.FloatField(
        label="6. What is your average GPA?",
        choices=[
            [0.5, 'Less than 1'],
            [1.5, 'Between 1 and 2'],
            [2.25, 'Between 2 and 2.5'],
            [2.75, 'Between 2.5 and 3'],
            [3.25, 'Between 3 and 3.5'],
            [3.75, 'More than 3.5'],
        ],
        widget=widgets.RadioSelect,
    )

    experience = models.IntegerField(
        label="7. Please indicate how many decision-making experiments you have participated in (including this experiment).",
        choices=[
            [1, 'This is the first time.'],
            [2, '2 - 4'],
            [3, '5 - 7'],
            [4, '8 or more'],
            [0, 'I prefer not to say.']
        ],
        widget=widgets.RadioSelect,
    )

    admin_password = models.StringField(blank=True)
    ambiguous_lottery_result = models.CurrencyField(choices=[cu(8), cu(18)],
                                                    label="Result of draw from the container with some balls $18, some balls $8:",
                                                    widget=widgets.RadioSelectHorizontal)
    risky_lottery46_result = models.CurrencyField(choices=[cu(8), cu(18)],
                                                  label="Result of draw from the container with 4 balls $18, 6 balls $8:",
                                                  widget=widgets.RadioSelectHorizontal)
    risky_lottery73_result = models.CurrencyField(choices=[cu(8), cu(15)],
                                                  label="Result of draw from the container with 7 balls $15, 3 balls $8:",
                                                  widget=widgets.RadioSelectHorizontal)
    understanding = models.IntegerField(label="On a scale from 1-7, how well did you understand the tasks?",
                                        choices=[1, 2, 3, 4, 5, 6, 7], widget=widgets.RadioSelectHorizontal)
    payment_app = models.StringField()
    payment_round = models.IntegerField()
    payment_comparison = models.StringField()
    payment_choice = models.StringField()
    payment_description = models.StringField()
    payment_amount = models.CurrencyField()
    total_payment = models.CurrencyField() # To store payment_amount + participation_fee
    payment_calculation_method = models.StringField()
    payment_source_participant = models.StringField()

    def set_payment_choice(self):
        if not self.participant.vars.get('payment_set', False):
            app_choices = ['preference', 'mechanisms']
            self.payment_app = random.choice(app_choices)
            if self.payment_app == 'preference':
                self.payment_round = random.randint(1, 2)
                pref_answers = self.participant.vars.get(f'preference_{self.payment_round}', {})
                comparison_choices = ['ab', 'ac', 'bc']
                self.payment_comparison = random.choice(comparison_choices)
                chosen_answer = pref_answers.get(self.payment_comparison, '')
                self.process_preference_payment(chosen_answer)
            else:
                self.payment_round = random.randint(1, 4)
                mech_round_data = self.participant.vars.get(f'mechanisms_round{self.payment_round}', {})
                assigned_school = mech_round_data.get('assigned_school', '')
                if not assigned_school and 'mechanisms_data' in self.participant.vars:
                    if self.payment_round in self.participant.vars['mechanisms_data']:
                        assigned_school = self.participant.vars['mechanisms_data'][self.payment_round].get(
                            'assigned_school', '')
                if assigned_school:
                    self.payment_choice = assigned_school
                    self.payment_calculation_method = 'direct'
                    self.payment_source_participant = str(self.participant.id)
                else:
                    self.payment_choice = random.choice(['A', 'B', 'C'])
                    self.payment_calculation_method = 'random_fallback'
                self.set_payment_description()
            self.participant.vars['payment_set'] = True

    def process_preference_payment(self, chosen_answer):
        comparison_map = {'ab': ['A', 'B'], 'ac': ['A', 'C'], 'bc': ['B', 'C']}
        schools = comparison_map.get(self.payment_comparison, ['A', 'B'])
        if "Cannot compare" in chosen_answer:
            self.borrow_definitive_answer(schools)
        else:
            self.payment_calculation_method = 'direct'
            self.payment_source_participant = str(self.participant.id)
            if f"{schools[0]} is better than {schools[1]}" in chosen_answer:
                self.payment_choice = schools[0]
            elif f"{schools[1]} is better than {schools[0]}" in chosen_answer:
                self.payment_choice = schools[1]
            else:
                self.payment_choice = random.choice(schools)
                self.payment_calculation_method = 'random_fallback'
            self.set_payment_description()

    def borrow_definitive_answer(self, schools):
        participant_type = self.participant.vars.get('type')
        same_type_participants = [p for p in self.session.get_participants() if
                                  p.vars.get('type') == participant_type and p.id != self.participant.id]
        borrowed_answer = self.find_definitive_answer(same_type_participants, schools)
        if not borrowed_answer:
            other_participants = [p for p in self.session.get_participants() if
                                  p.id != self.participant.id and p not in same_type_participants]
            borrowed_answer = self.find_definitive_answer(other_participants, schools)
        if not borrowed_answer:
            self.payment_choice = random.choice(schools)
            self.payment_calculation_method = 'random'
            self.payment_source_participant = 'none'
        self.set_payment_description()

    def find_definitive_answer(self, participants, schools):
        comparison = self.payment_comparison
        round_num = self.payment_round
        for p in participants:
            pref_data = p.vars.get(f'preference_{round_num}', {})
            answer = pref_data.get(comparison, '')
            if f"{schools[0]} is better than {schools[1]}" in answer:
                self.payment_choice = schools[0]
                self.payment_calculation_method = 'borrowed'
                self.payment_source_participant = str(p.id)
                return True
            elif f"{schools[1]} is better than {schools[0]}" in answer:
                self.payment_choice = schools[1]
                self.payment_calculation_method = 'borrowed'
                self.payment_source_participant = str(p.id)
                return True
        return False

    def set_payment_description(self):
        participant_type = self.participant.vars.get('type')
        if self.payment_app == 'preference':
            if self.payment_round == 1:
                table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
            else:
                table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
        else:
            if self.payment_round <= 2:
                table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
            else:
                table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
        self.payment_description = C.TABLE_INSTRUCTIONS[table_name].get(self.payment_choice, '')

    def calculate_payment_amount(self):
        session = self.session
        if session.vars.get('lottery_results_submitted', False):
            if 'get $15' in self.payment_description:
                self.payment_amount = cu(15)
            elif 'one ball will be drawn' in self.payment_description:
                if '$18 and 6 labeled $8' in self.payment_description:
                    self.payment_amount = cu(session.vars.get('risky_lottery46_result', 18))
                elif '$15 and 3 labeled $8' in self.payment_description:
                    self.payment_amount = cu(session.vars.get('risky_lottery73_result', 15))
                elif 'some balls labeled $18 and some labeled $8' in self.payment_description:
                    self.payment_amount = cu(session.vars.get('ambiguous_lottery_result', 18))
                else:
                    self.payment_amount = cu(5)
        else:
            if 'get $15' in self.payment_description:
                self.payment_amount = cu(15)
            elif 'one ball will be drawn' in self.payment_description:
                self.payment_amount = cu(18 if '$18' in self.payment_description else 15)
            else:
                self.payment_amount = cu(5)

    def get_payment_table_data(self):
        participant_type = self.participant.vars.get('type') if self.participant else 3
        if not self.payment_app:
            self.payment_app = 'mechanisms'
            self.payment_round = 1
            self.payment_choice = 'C'
            self.set_payment_description()
        if self.payment_app == 'preference':
            if self.payment_round == 1:
                table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
            else:
                table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
        else:
            if self.payment_round <= 2:
                table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
            else:
                table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
        return TABLES[table_name], table_name


class SurveyInstructions(Page):

    pass

class Survey(Page):
    form_model = 'player'
    form_fields = [
        'age',
        'gender',
        'race',
        'study_year',
        'study_field',
        'gpa_avg',
        'experience',
    ]

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.set_payment_choice()

class RoundSelection(Page):
    @staticmethod
    def vars_for_template(player: Player):
        table_data, table_name = player.get_payment_table_data()
        if player.payment_app == 'preference':
            app_display = "Part 1"
            comparison_map = {'ab': ['A', 'B'], 'ac': ['A', 'C'], 'bc': ['B', 'C']}
            schools = comparison_map.get(player.payment_comparison, ['A', 'B'])
            comparison_display = {'ab': 'School A vs School B', 'ac': 'School A vs School C',
                                  'bc': 'School B vs School C'}.get(player.payment_comparison, '')
            pref_answers = player.participant.vars.get(f'preference_{player.payment_round}',
                                                       {}) if player.participant else {}
            original_answer = pref_answers.get(player.payment_comparison, '')
            if player.payment_calculation_method == 'direct':
                if f"{schools[0]} is better than {schools[1]}" in original_answer:
                    choice_explanation = f"Your answer was: {schools[0]} is better than {schools[1]}. Therefore, you'll be paid by School {player.payment_choice}."
                elif f"{schools[1]} is better than {schools[0]}" in original_answer:
                    choice_explanation = f"Your answer was: {schools[1]} is better than {schools[0]}. Therefore, you'll be paid by School {player.payment_choice}."
                else:
                    choice_explanation = f"Paid by School {player.payment_choice}."
            elif player.payment_calculation_method == 'borrowed':
                choice_explanation = f"Your answer was: Cannot compare {schools[0]} and {schools[1]}. Therefore, you'll be paid by student {player.payment_source_participant}'s answer: School {player.payment_choice}."
            elif player.payment_calculation_method == 'random':
                choice_explanation = f"Your answer was: Cannot compare {schools[0]} and {schools[1]}. No definitive answer available: Randomly paid by School {player.payment_choice}."
            else:
                choice_explanation = f"Randomly paid by School {player.payment_choice} due to missing data."
        else:
            app_display = "Part 2"
            comparison_display = "School Matching"
            choice_explanation = f"You were matched with School {player.payment_choice} in Part 2 Round {player.payment_round}. Therefore, you'll be paid by School {player.payment_choice}."
        return {
            'app_display': app_display,
            'round_number': player.payment_round,
            'comparison_display': comparison_display,
            'payment_choice': player.payment_choice,
            'payment_description': player.payment_description,
            'choice_explanation': choice_explanation,
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
            'is_provisional': True
        }


class ExperimenterPage(Page):
    form_model = 'player'
    form_fields = ['admin_password', 'ambiguous_lottery_result', 'risky_lottery46_result', 'risky_lottery73_result']

    @staticmethod
    def is_displayed(player: Player):
        return not player.session.vars.get('lottery_results_submitted', False)

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        if player.admin_password == C.ADMIN_PASSWORD:
            session = player.session
            session.vars['ambiguous_lottery_result'] = int(player.ambiguous_lottery_result)
            session.vars['risky_lottery46_result'] = int(player.risky_lottery46_result)
            session.vars['risky_lottery73_result'] = int(player.risky_lottery73_result)
            session.vars['lottery_results_submitted'] = True

    @staticmethod
    def error_message(player: Player, values):
        if values['admin_password'] != C.ADMIN_PASSWORD:
            return "Invalid password - please try again or leave blank to skip"


class FinalPayment(Page):
    @staticmethod
    def vars_for_template(player: Player):
        # Calculate payment_amount here before using it
        player.calculate_payment_amount()

        table_data, table_name = player.get_payment_table_data()
        if player.payment_app == 'preference':
            app_display = "Part 1"
            comparison_map = {'ab': ['A', 'B'], 'ac': ['A', 'C'], 'bc': ['B', 'C']}
            comparison_display = {'ab': 'School A vs School B', 'ac': 'School A vs School C',
                                  'bc': 'School B vs School C'}.get(player.payment_comparison, '')
        else:
            app_display = "Part 2"
            comparison_display = "School Matching"
        participation_fee = cu(5)
        player.total_payment = player.payment_amount + participation_fee
        is_provisional = not player.session.vars.get('lottery_results_submitted', False)
        lottery_result_details = ""
        if not is_provisional:
            if "some balls labeled $18 and some labeled $8" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('ambiguous_lottery_result', 18)}"
            elif "$18 and 6 labeled $8" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('risky_lottery46_result', 18)}"
            elif "$15 and 3 labeled $8" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('risky_lottery73_result', 15)}"
            elif "get $15" in player.payment_description:
                lottery_result_details = "You receive $15 for sure."
        return {
            'app_display': app_display,
            'round_number': player.payment_round,
            'comparison_display': comparison_display,
            'payment_choice': player.payment_choice,
            'payment_description': player.payment_description,
            'payment_amount': player.payment_amount,
            'lottery_result_details': lottery_result_details,
            'participation_fee': participation_fee,
            'total_payment': player.total_payment,
            'is_provisional': is_provisional
        }


class ThankYou(Page):
    @staticmethod
    def vars_for_template(player: Player):
        participation_fee = cu(5)  # Same as FinalPayment
        return {
            'payment_amount': player.payment_amount,
            'participation_fee': participation_fee,
            'total_payment': player.total_payment
        }


page_sequence = [
    SurveyInstructions,
    Survey,
    RoundSelection,
    ExperimenterPage,
    FinalPayment,
    ThankYou
]
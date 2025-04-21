# new_survey_payment.py
from otree.api import *
import random
from new_preference.tables import TABLES

doc = """
This is the final app for payment calculation and post-task survey
"""

class C(BaseConstants):
    NAME_IN_URL = 'new_survey_payment'
    PLAYERS_PER_GROUP = None
    P1ROUNDS = 2
    P2ROUNDS = 20
    NUM_ROUNDS = 1
    ADMIN_PASSWORD = 'l0.645456'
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


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


def creating_session(subsession):
    for player in subsession.get_players():
        for pref_round in range(1, 3):
            if f'preference_{pref_round}' not in player.participant.vars:
                player.participant.vars[f'preference_{pref_round}'] = {'xy': '', 'xz': '', 'yz': ''}
        for mech_round in range(1, C.P2ROUNDS+1):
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
    ambiguous_18_8_result = models.CurrencyField(choices=[cu(8), cu(18)],
                                                 label="Result of draw from the container with some balls $18, some balls $8:",
                                                 widget=widgets.RadioSelectHorizontal)
    ambiguous_15_10_result = models.CurrencyField(choices=[cu(10), cu(15)],
                                                  label="Result of draw from the container with some balls $15, some balls $10:",
                                                  widget=widgets.RadioSelectHorizontal)
    risky_6_15_4_10_result = models.CurrencyField(choices=[cu(10), cu(15)],
                                                  label="Result of draw from the container with 6 balls $15, 4 balls $10:",
                                                  widget=widgets.RadioSelectHorizontal)
    risky_5_18_5_8_result = models.CurrencyField(choices=[cu(8), cu(18)],
                                                 label="Result of draw from the container with 5 balls $18, 5 balls $8:",
                                                 widget=widgets.RadioSelectHorizontal)
    payment_app = models.StringField()
    payment_round = models.IntegerField()
    payment_comparison = models.StringField()
    payment_choice = models.StringField()
    payment_description = models.StringField()
    payment_amount = models.CurrencyField()
    total_payment = models.CurrencyField()  # To store payment_amount + participation_fee
    payment_calculation_method = models.StringField()
    payment_source_participant = models.StringField()
    first_proportion = models.IntegerField()
    second_proportion = models.IntegerField()
    total_definitive_choices = models.IntegerField()

    proportion_choice = models.StringField(
        choices=[
            ('X', 'School X'),
            ('Y', 'School Y'),
            ('Z', 'School Z')
        ],
        label="Based on the proportions above, which school would you like to choose for payment?",
        widget=widgets.RadioSelect,
    )

    def set_payment_choice(self):
        if not self.participant.vars.get('payment_set', False):
            # Choose from all rounds with equal probability
            total_rounds = C.P1ROUNDS + C.P2ROUNDS
            chosen_round = random.randint(1, total_rounds)
            print(f"Chosen round: {chosen_round} out of {total_rounds}")
            # Determine which app the chosen round belongs to
            if chosen_round <= C.P1ROUNDS:
                self.payment_app = 'new_preference'
                self.payment_round = chosen_round
            else:
                self.payment_app = 'new_mechanisms_p'
                self.payment_round = chosen_round - C.P1ROUNDS
                # In new_survey_payment/__init__.py, in set_payment_choice method when mechanisms round is chosen:
                print(f"App: {self.payment_app}, Round: {self.payment_round}")
                print(f"Payment round: {self.payment_round}")
                print(f"Mech round data: {self.participant.vars.get(f'mechanisms_round{self.payment_round}', {})}")
                print(
                    f"Direct assigned_school: {self.participant.vars.get(f'mechanisms_round{self.payment_round}', {}).get('assigned_school', '')}")
                print(f"mechanisms_data available: {'mechanisms_data' in self.participant.vars}")
                if 'mechanisms_data' in self.participant.vars:
                    print(
                        f"Mechanisms data for round: {self.participant.vars.get('mechanisms_data', {}).get(self.payment_round, {})}")
                    # Print all participant.vars keys related to mechanisms
                mech_keys = [k for k in self.participant.vars.keys() if 'mechanism' in k]
                print(f"Available mechanism keys: {mech_keys}")

                # Print the exact key we're trying to access
                mech_round_key = f'mechanisms_round{self.payment_round}'
                print(f"Looking for key: {mech_round_key}")
                print(f"Value: {self.participant.vars.get(mech_round_key, 'NOT FOUND')}")

            self.participant.vars['payment_app'] = self.payment_app

            if self.payment_app == 'new_preference':
                pref_answers = self.participant.vars.get(f'preference_{self.payment_round}', {})
                comparison_choices = ['xy', 'xz', 'yz']
                self.payment_comparison = random.choice(comparison_choices)
                chosen_answer = pref_answers.get(self.payment_comparison, '')
                self.process_preference_payment(chosen_answer)
            else:
                mech_round_data = self.participant.vars.get(f'mechanisms_round{self.payment_round}', {})
                # Rest of the mechanisms logic remains the same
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
                    self.payment_choice = random.choice(['X', 'Y', 'Z'])
                    self.payment_calculation_method = 'random_fallback'
                self.set_payment_description()
            self.participant.vars['payment_choice'] = self.payment_choice
            self.participant.vars['payment_set'] = True

    def process_preference_payment(self, chosen_answer):
        comparison_map = {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}
        schools = comparison_map.get(self.payment_comparison, ['X', 'Y'])

        # Handle simplified answers format
        if chosen_answer == "Cannot compare the two":
            # For "Cannot compare the two", we'll defer the choice to the ProportionChoice page
            # So we temporarily set a default choice that will be updated later
            self.payment_choice = schools[0]  # Temporarily set first school
            self.payment_calculation_method = 'pending_proportion'
            self.payment_source_participant = str(self.participant.id)
        else:
            self.payment_calculation_method = 'direct'
            self.payment_source_participant = str(self.participant.id)

            # With simplified answers like "X is better", we need to check which school is preferred
            first_school = schools[0]
            second_school = schools[1]

            if chosen_answer == f"{first_school} is better":
                self.payment_choice = first_school
            elif chosen_answer == f"{second_school} is better":
                self.payment_choice = second_school
            else:
                self.payment_choice = random.choice(schools)
                self.payment_calculation_method = 'random_fallback'

        self.set_payment_description()

    def calculate_lottery_proportions(self, first_lottery, second_lottery):
        """
        Calculate the proportions of participants who preferred each lottery
        based on answers from all Part 1 rounds.
        """
        # Initialize counters
        first_preferred = 0
        second_preferred = 0

        # Get all participants
        all_participants = self.session.get_participants()

        # Map each lottery description to a lottery type
        lottery_map = {
            'each ball pays $18 or $8, but the mix is not shown': 'L0',
            'each ball pays $15 or $10, but the mix is not shown': 'L1',
            '6 balls pay $15 each, 4 balls pay $10 each': 'L2',
            '5 balls pay $18 each, 5 balls pay $8 each': 'L3'
        }

        first_lottery_type = lottery_map.get(first_lottery, '')
        second_lottery_type = lottery_map.get(second_lottery, '')

        if not first_lottery_type or not second_lottery_type:
            return {'first_proportion': 50, 'second_proportion': 50, 'total_definitive': 0}

        # Iterate through all participants and both rounds
        for p in all_participants:
            for round_num in range(1, 3):  # Both rounds in Part 1
                participant_type = p.vars.get('type')
                table_order_group = p.vars.get('table_order_group', 1)  # Default to group 1 if not set

                # Determine which table was used based on round, type, and table_order_group
                if table_order_group == 1:  # Original order
                    if round_num == 1:
                        table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
                    else:  # Round 2
                        table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
                else:  # Reversed order (table_order_group == 2)
                    if round_num == 1:
                        table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
                    else:  # Round 2
                        table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')

                # Get preferences for this round
                pref_data = p.vars.get(f'preference_{round_num}', {})

                # We need to check all comparisons (xy, xz, yz) for relevant lottery comparisons
                for comparison, schools in {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}.items():
                    first_school_in_comparison = schools[0]
                    second_school_in_comparison = schools[1]

                    # Get the lottery types for these schools
                    comparison_first_lottery = C.TABLE_INSTRUCTIONS[table_name].get(first_school_in_comparison, '')
                    comparison_second_lottery = C.TABLE_INSTRUCTIONS[table_name].get(second_school_in_comparison, '')

                    comparison_first_lottery_type = lottery_map.get(comparison_first_lottery, '')
                    comparison_second_lottery_type = lottery_map.get(comparison_second_lottery, '')

                    # Check if this comparison involves our target lotteries
                    lottery_match = False

                    # Case 1: Direct match
                    if (comparison_first_lottery_type == first_lottery_type and
                            comparison_second_lottery_type == second_lottery_type):
                        lottery_match = True
                        flip_result = False

                    # Case 2: Reversed match
                    elif (comparison_first_lottery_type == second_lottery_type and
                          comparison_second_lottery_type == first_lottery_type):
                        lottery_match = True
                        flip_result = True

                    if lottery_match:
                        # Get the participant's answer for this comparison
                        answer = pref_data.get(comparison, '')

                        if flip_result:
                            # Need to flip the result since lotteries are reversed
                            if answer == f"{first_school_in_comparison} is better":
                                second_preferred += 1
                            elif answer == f"{second_school_in_comparison} is better":
                                first_preferred += 1
                        else:
                            # Direct interpretation
                            if answer == f"{first_school_in_comparison} is better":
                                first_preferred += 1
                            elif answer == f"{second_school_in_comparison} is better":
                                second_preferred += 1

        # Calculate proportions
        total_definitive = first_preferred + second_preferred

        if total_definitive == 0:
            first_proportion = 50
            second_proportion = 50
        else:
            first_proportion = round((first_preferred / total_definitive) * 100)
            second_proportion = 100 - first_proportion

        return {
            'first_proportion': first_proportion,
            'second_proportion': second_proportion,
            'total_definitive': total_definitive
        }

    def set_payment_description(self):
        participant_type = self.participant.vars.get('type')
        table_order_group = self.participant.vars.get('table_order_group', 1)  # Default to group 1 if not set

        if self.payment_app == 'new_preference':
            # For preference app, determine table based on round number, participant type, and table_order_group
            if table_order_group == 1:  # Original order
                if self.payment_round == 1:
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
                else:  # Round 2
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
            else:  # Reversed order (table_order_group == 2)
                if self.payment_round == 1:
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
                else:  # Round 2
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
        else:  # new_mechanisms app
            student_role = self.participant.vars.get('student_role', 1)  # Default to role 1 if not set
            mechanism_round = self.payment_round

            # Determine which table to use based on the mechanism round, participant type, table_order_group, and student_role
            if table_order_group == 1:  # Original order
                if mechanism_round <= C.P2ROUNDS * 0.5:  # First half of rounds
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
                else:  # Second half of rounds
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
            else:  # Reversed order (table_order_group == 2)
                if mechanism_round <= C.P2ROUNDS * 0.5:  # First half of rounds
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
                else:  # Second half of rounds
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')

        self.payment_description = C.TABLE_INSTRUCTIONS[table_name].get(self.payment_choice, '')

    def calculate_payment_amount(self):
        session = self.session
        if session.vars.get('lottery_results_submitted', False):
            if '6 balls pay $15 each, 4 balls pay $10 each' in self.payment_description:
                self.payment_amount = cu(session.vars.get('risky_6_15_4_10_result', 10))
            elif '5 balls pay $18 each, 5 balls pay $8 each' in self.payment_description:
                self.payment_amount = cu(session.vars.get('risky_5_18_5_8_result', 8))
            elif 'each ball pays $18 or $8, but the mix is not shown' in self.payment_description:
                self.payment_amount = cu(session.vars.get('ambiguous_18_8_result', 8))
            elif 'each ball pays $15 or $10, but the mix is not shown' in self.payment_description:
                self.payment_amount = cu(session.vars.get('ambiguous_15_10_result', 10))
            else:
                self.payment_amount = cu(5)
        else:
            if '6 balls pay $15 each, 4 balls pay $10 each' in self.payment_description:
                self.payment_amount = cu(10)  # Default value when lottery results not submitted
            elif '5 balls pay $18 each, 5 balls pay $8 each' in self.payment_description:
                self.payment_amount = cu(8)  # Default value when lottery results not submitted
            elif 'each ball pays $18 or $8, but the mix is not shown' in self.payment_description:
                self.payment_amount = cu(8)  # Default value when lottery results not submitted
            elif 'each ball pays $15 or $10, but the mix is not shown' in self.payment_description:
                self.payment_amount = cu(10)  # Default value when lottery results not submitted
            else:
                self.payment_amount = cu(5)

    def get_payment_table_data(self):
        participant_type = self.participant.vars.get('type', 3)  # Default to type 3 if not set
        table_order_group = self.participant.vars.get('table_order_group', 1)  # Default to group 1 if not set

        # If payment_app is None, check if payment has been set in participant vars
        if self.field_maybe_none('payment_app') is None:
            # First try to get values from participant vars if payment has been set
            if self.participant.vars.get('payment_set', False):
                # Get these from participant vars instead of setting defaults
                self.payment_app = self.participant.vars.get('payment_app', 'new_mechanisms_p')
                self.payment_round = self.participant.vars.get('payment_round', 1)
                self.payment_choice = self.participant.vars.get('payment_choice', 'Z')
                # Only set description after retrieving existing values
                self.set_payment_description()
            else:
                # If payment hasn't been set yet, call set_payment_choice
                self.set_payment_choice()

        # Determine which table to show based on app, round, participant_type, and table_order_group
        if self.payment_app == 'new_preference':
            if table_order_group == 1:  # Original order
                if self.payment_round == 1:
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
                else:  # Round 2
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
            else:  # Reversed order (table_order_group == 2)
                if self.payment_round == 1:
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
                else:  # Round 2
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
        else:  # new_mechanisms app
            student_role = self.participant.vars.get('student_role', 1)  # Default to role 1 if not set
            mechanism_round = self.payment_round

            # Determine which table to use based on the mechanism round, participant type, and table_order_group
            if table_order_group == 1:  # Original order
                if mechanism_round <= C.P2ROUNDS * 0.5:  # First half of rounds
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
                else:  # Second half of rounds
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
            else:  # Reversed order (table_order_group == 2)
                if mechanism_round <= C.P2ROUNDS * 0.5:  # First half of rounds
                    table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')
                else:  # Second half of rounds
                    table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')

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
        if player.payment_app == 'new_preference':
            app_display = "Part 1"
            comparison_map = {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}
            schools = comparison_map.get(player.payment_comparison, ['X', 'Y'])
            comparison_display = {'xy': 'School X vs School Y', 'xz': 'School X vs School Z',
                                  'yz': 'School Y vs School Z'}.get(player.payment_comparison, '')

            # Get the original question that was asked
            question_display = f"Compare Schools {schools[0]} vs {schools[1]}"

            pref_answers = player.participant.vars.get(f'preference_{player.payment_round}',
                                                       {}) if player.participant else {}
            original_answer = pref_answers.get(player.payment_comparison, '')

            if player.payment_calculation_method == 'direct':
                if original_answer == f"{schools[0]} is better":
                    choice_explanation = f"Your answer was: {schools[0]} is better. Therefore, you'll be paid by School {player.payment_choice}."
                elif original_answer == f"{schools[1]} is better":
                    choice_explanation = f"Your answer was: {schools[1]} is better. Therefore, you'll be paid by School {player.payment_choice}."
                else:
                    choice_explanation = f"Paid by School {player.payment_choice}."
            elif player.payment_calculation_method == 'pending_proportion':
                choice_explanation = f"Your answer was: Cannot compare the two. On the next page, you'll see information about how other participants decided between these options and make your choice."
            else:
                choice_explanation = f"Paid by School {player.payment_choice}."
        else:
            app_display = "Part 2"
            comparison_display = "School Assignment"
            question_display = "School Assignment Decision"
            choice_explanation = f"You were assigned to School {player.payment_choice} in Part 2 Round {player.payment_round}. Therefore, you'll be paid by School {player.payment_choice}."

        return {
            'app_display': app_display,
            'round_number': player.payment_round,
            'comparison_display': comparison_display,
            'question_display': question_display,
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


class ProportionChoice(Page):
    form_model = 'player'
    form_fields = ['proportion_choice']

    @staticmethod
    def is_displayed(player: Player):

        # Only proceed if payment_app is 'preference'
        if player.field_maybe_none('payment_app') != 'new_preference':
            return False

        # Check if necessary fields are available
        if player.field_maybe_none('payment_comparison') is None or player.field_maybe_none('payment_round') is None:
            return False

        # Get the original answer
        comparison = player.payment_comparison
        round_num = player.payment_round
        pref_data = player.participant.vars.get(f'preference_{round_num}', {})
        original_answer = pref_data.get(comparison, '')


        # Check conditions
        should_display = (original_answer == "Cannot compare the two" and
                          not player.participant.vars.get('proportion_choice_made', False))

        return should_display

    @staticmethod
    def vars_for_template(player: Player):
        # Get the comparison schools
        comparison_map = {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}
        schools = comparison_map.get(player.payment_comparison, ['X', 'Y'])
        first_school = schools[0]
        second_school = schools[1]

        # Get the corresponding lotteries
        participant_type = player.participant.vars.get('type')
        if player.payment_round == 1:
            table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
        else:
            table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')

        # Get lottery descriptions
        first_lottery = C.TABLE_INSTRUCTIONS[table_name].get(first_school, '')
        second_lottery = C.TABLE_INSTRUCTIONS[table_name].get(second_school, '')

        # Calculate proportions from all Part 1 participants
        proportions = player.calculate_lottery_proportions(first_lottery, second_lottery)

        table_data, _ = player.get_payment_table_data()

        return {
            'first_school': first_school,
            'second_school': second_school,
            'first_lottery': first_lottery,
            'second_lottery': second_lottery,
            'first_proportion': proportions['first_proportion'],
            'second_proportion': proportions['second_proportion'],
            'total_definitive': proportions['total_definitive'],
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'round_number': player.payment_round,
            'valid_choices': schools,  # Add this to the template context
        }

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        player.participant.vars['proportion_choice_made'] = True
        # Update payment choice based on proportion selection
        player.payment_choice = player.proportion_choice
        player.set_payment_description()  # Update payment description based on new choice
        player.payment_calculation_method = 'proportion_choice'

        # Calculate and store proportions
        comparison_map = {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}
        schools = comparison_map.get(player.payment_comparison, ['X', 'Y'])
        first_school = schools[0]
        second_school = schools[1]

        # Get table name
        participant_type = player.participant.vars.get('type')
        if player.payment_round == 1:
            table_name = {1: 'Table1', 2: 'Table2', 3: 'Table3'}.get(participant_type, 'Table3')
        else:
            table_name = {1: 'Table4', 2: 'Table5', 3: 'Table6'}.get(participant_type, 'Table6')

        # Get lottery descriptions
        first_lottery = C.TABLE_INSTRUCTIONS[table_name].get(first_school, '')
        second_lottery = C.TABLE_INSTRUCTIONS[table_name].get(second_school, '')

        # Calculate proportions and save them
        proportions = player.calculate_lottery_proportions(first_lottery, second_lottery)
        player.first_proportion = proportions['first_proportion']
        player.second_proportion = proportions['second_proportion']
        player.total_definitive_choices = proportions['total_definitive']

class ExperimenterPage(Page):
    form_model = 'player'
    form_fields = ['admin_password', 'ambiguous_18_8_result', 'ambiguous_15_10_result',
                   'risky_6_15_4_10_result', 'risky_5_18_5_8_result']

    @staticmethod
    def is_displayed(player: Player):
        return not player.session.vars.get('lottery_results_submitted', False)

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        if player.admin_password == C.ADMIN_PASSWORD:
            session = player.session
            session.vars['ambiguous_18_8_result'] = int(player.ambiguous_18_8_result)
            session.vars['ambiguous_15_10_result'] = int(player.ambiguous_15_10_result)
            session.vars['risky_6_15_4_10_result'] = int(player.risky_6_15_4_10_result)
            session.vars['risky_5_18_5_8_result'] = int(player.risky_5_18_5_8_result)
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
        if player.payment_app == 'new_preference':
            app_display = "Part 1"
            comparison_map = {'xy': ['X', 'Y'], 'xz': ['X', 'Z'], 'yz': ['Y', 'Z']}
            schools = comparison_map.get(player.payment_comparison, ['X', 'Y'])
            comparison_display = {'xy': 'School X vs School Y', 'xz': 'School X vs School Z',
                                'yz': 'School Y vs School Z'}.get(player.payment_comparison, '')
            question_display = f"Compare Schools {schools[0]} vs {schools[1]}"
        else:
            app_display = "Part 2"
            comparison_display = "School Assignment"
            question_display = "School Assignment Decision"

        participation_fee = cu(5)
        player.total_payment = player.payment_amount + participation_fee
        is_provisional = not player.session.vars.get('lottery_results_submitted', False)
        lottery_result_details = ""
        if not is_provisional:
            if "each ball pays $18 or $8, but the mix is not shown" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('ambiguous_18_8_result', 8)}"
            elif "each ball pays $15 or $10, but the mix is not shown" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('ambiguous_15_10_result', 10)}"
            elif "6 balls pay $15 each, 4 balls pay $10 each" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('risky_6_15_4_10_result', 10)}"
            elif "5 balls pay $18 each, 5 balls pay $8 each" in player.payment_description:
                lottery_result_details = f"${player.session.vars.get('risky_5_18_5_8_result', 8)}"


        return {
            'app_display': app_display,
            'round_number': player.payment_round,
            'comparison_display': comparison_display,
            'question_display': question_display,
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
    ProportionChoice,
    ExperimenterPage,
    FinalPayment,
    ThankYou
]
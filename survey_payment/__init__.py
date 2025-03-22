# survey_payment/__init__.py
from otree.api import *
import random
from preference.tables import TABLES  # Import tables from preference app

doc = """
This is the final app for payment calculation and post-task survey
"""


class C(BaseConstants):
    NAME_IN_URL = 'survey_payment'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    ADMIN_PASSWORD = 'experimenter2024'  # Password for the experimenter
    # Import table instructions from preference app
    TABLE_INSTRUCTIONS = {
        'Table1': {
            'A': 'one ball will be drawn from the urn containing some balls labeled $18 and some labeled $8',
            'B': 'one ball will be drawn from the urn containing 4 balls labeled $18 and 6 labeled $8',
            'C': 'get $15'
        },
        'Table2': {
            'A': 'one ball will be drawn from the urn containing 4 balls labeled $18 and 6 labeled $8',
            'B': 'one ball will be drawn from the urn containing some balls labeled $18 and some labeled $8',
            'C': 'get $15'
        },
        'Table3': {
            'A': 'get $15',
            'B': 'one ball will be drawn from the urn containing 4 balls labeled $18 and 6 labeled $8',
            'C': 'one ball will be drawn from the urn containing 7 balls labeled $15 and 3 labeled $8'
        },
        'Table4': {
            'A': 'get $15',
            'B': 'one ball will be drawn from the urn containing 7 balls labeled $15 and 3 labeled $8',
            'C': 'one ball will be drawn from the urn containing 4 balls labeled $18 and 6 labeled $8'
        },
        'Table5': {
            'A': 'one ball will be drawn from the urn containing 4 balls labeled $18 and 6 labeled $8',
            'B': 'one ball will be drawn from the urn containing some balls labeled $18 and some labeled $8',
            'C': 'one ball will be drawn from the urn containing 7 balls labeled $15 and 3 labeled $8'
        },
        'Table6': {
            'A': 'one ball will be drawn from the urn containing some balls labeled $18 and some labeled $8',
            'B': 'one ball will be drawn from the urn containing 4 balls labeled $18 and 6 labeled $8',
            'C': 'get $15'
        }
    }


class Subsession(BaseSubsession):
    # Store lottery results at subsession level so all players share the same results
    ambiguous_lottery_result = models.CurrencyField(
        choices=[cu(8), cu(18)],
        initial=cu(18)
    )
    risky_lottery46_result = models.CurrencyField(  # 4/10 chance of $18, 6/10 chance of $8
        choices=[cu(8), cu(18)],
        initial=cu(18)
    )
    risky_lottery73_result = models.CurrencyField(  # 7/10 chance of $15, 3/10 chance of $8
        choices=[cu(8), cu(15)],
        initial=cu(15)
    )

    lottery_results_submitted = models.BooleanField(initial=False)


class Group(BaseGroup):
    pass


def creating_session(subsession):
    # Initialize lottery results at the subsession level
    subsession.ambiguous_lottery_result = cu(18)  # Default values
    subsession.risky_lottery46_result = cu(18)
    subsession.risky_lottery73_result = cu(15)
    subsession.lottery_results_submitted = False  # Explicitly set to False

    # Verify that all necessary data is available for payment calculations
    for player in subsession.get_players():
        # The mechanisms data should already be stored in participant.vars by the mechanisms app
        # Just verify that the data exists and create placeholders if not

        # First, check if preference data exists for both rounds
        for pref_round in range(1, 3):  # 2 rounds in preference app
            if f'preference_{pref_round}' not in player.participant.vars:
                player.participant.vars[f'preference_{pref_round}'] = {
                    'ab': '',
                    'ac': '',
                    'bc': ''
                }

        # Then check if mechanisms data exists for all rounds
        for mech_round in range(1, 5):  # 4 rounds in mechanisms app
            if f'mechanisms_round{mech_round}' not in player.participant.vars:
                # If data is missing, check if it's in the mechanisms_data dictionary
                if 'mechanisms_data' in player.participant.vars and mech_round in player.participant.vars[
                    'mechanisms_data']:
                    # Copy from the mechanisms_data dictionary
                    player.participant.vars[f'mechanisms_round{mech_round}'] = \
                    player.participant.vars['mechanisms_data'][mech_round]
                else:
                    # Create empty placeholder if no data exists
                    player.participant.vars[f'mechanisms_round{mech_round}'] = {
                        'assigned_school': None
                    }


class Player(BasePlayer):
    # Admin password verification for the experimenter page
    admin_password = models.StringField(blank=True)

    # Lottery result inputs for the experimenter
    ambiguous_lottery_result = models.CurrencyField(
        choices=[cu(8), cu(18)],
        label="Result of draw from ambiguous urn (some balls $18, some balls $8):",
        widget=widgets.RadioSelectHorizontal
    )

    risky_lottery46_result = models.CurrencyField(
        choices=[cu(8), cu(18)],
        label="Result of draw from risky urn (4 balls $18, 6 balls $8):",
        widget=widgets.RadioSelectHorizontal
    )

    risky_lottery73_result = models.CurrencyField(
        choices=[cu(8), cu(15)],
        label="Result of draw from risky urn (7 balls $15, 3 balls $8):",
        widget=widgets.RadioSelectHorizontal
    )

    # Post-experiment survey fields
    understanding = models.IntegerField(
        label="On a scale from 1-7, how well did you understand the tasks?",
        choices=[1, 2, 3, 4, 5, 6, 7],
        widget=widgets.RadioSelectHorizontal
    )

    payment_app = models.StringField()  # 'preference' or 'mechanisms'
    payment_round = models.IntegerField()  # 1-2 for preference, 1-4 for mechanisms
    payment_comparison = models.StringField()  # 'ab', 'ac', or 'bc' - only for preference app
    payment_choice = models.StringField()  # The final chosen school: 'A', 'B', or 'C'
    payment_description = models.StringField()  # Description of the payment
    payment_amount = models.CurrencyField()  # Final payment amount

    # Fields to log the payment calculation process
    payment_calculation_method = models.StringField()  # direct, borrowed, or random
    payment_source_participant = models.StringField()  # ID of participant whose answer was used (if borrowed)

    def calculate_payment(self):
        # Step 1: Randomly select app and round for payment
        app_choices = ['preference', 'mechanisms']
        self.payment_app = random.choice(app_choices)

        # Step 2: Based on the selected app, determine the payment
        if self.payment_app == 'preference':
            # For preference app: Choose round 1 or 2
            self.payment_round = random.randint(1, 2)
            # Get the participant's answers for that round
            pref_answers = self.participant.vars.get(f'preference_{self.payment_round}', {})

            # Choose one comparison randomly: ab, ac, or bc
            comparison_choices = ['ab', 'ac', 'bc']
            self.payment_comparison = random.choice(comparison_choices)

            # Get the answer for the chosen comparison
            chosen_answer = pref_answers.get(self.payment_comparison, '')

            # Process based on the answer
            self.process_preference_payment(chosen_answer)

        else:  # mechanisms app
            # For mechanisms app: Choose round 1, 2, 3, or 4
            self.payment_round = random.randint(1, 4)

            # Get the assigned school for that round
            # First try the direct round reference
            mech_round_data = self.participant.vars.get(f'mechanisms_round{self.payment_round}', {})
            assigned_school = mech_round_data.get('assigned_school', '')

            # If not found, try the mechanisms_data dictionary
            if not assigned_school and 'mechanisms_data' in self.participant.vars:
                if self.payment_round in self.participant.vars['mechanisms_data']:
                    assigned_school = self.participant.vars['mechanisms_data'][self.payment_round].get(
                        'assigned_school', '')

            # Set payment to the assigned school
            if assigned_school:
                self.payment_choice = assigned_school
                self.payment_calculation_method = 'direct'
                self.payment_source_participant = str(self.participant.id)

                # Calculate the payment amount based on the assigned school
                self.calculate_payment_amount()
            else:
                # Fallback if data is missing
                self.payment_choice = random.choice(['A', 'B', 'C'])
                self.payment_calculation_method = 'random_fallback'
                self.calculate_payment_amount()

    def process_preference_payment(self, chosen_answer):
        # Extract the schools being compared
        comparison_map = {
            'ab': ['A', 'B'],
            'ac': ['A', 'C'],
            'bc': ['B', 'C']
        }
        schools = comparison_map.get(self.payment_comparison, ['A', 'B'])

        # Process based on the answer
        if "Cannot compare" in chosen_answer:
            # Need to borrow an answer from another participant
            self.borrow_definitive_answer(schools)
        else:
            # Direct answer - extract the preferred school
            self.payment_calculation_method = 'direct'
            self.payment_source_participant = str(self.participant.id)

            if f"{schools[0]} is better than {schools[1]}" in chosen_answer:
                self.payment_choice = schools[0]
            elif f"{schools[1]} is better than {schools[0]}" in chosen_answer:
                self.payment_choice = schools[1]
            else:
                # Fallback for unexpected answer format
                self.payment_choice = random.choice(schools)
                self.payment_calculation_method = 'random_fallback'

            # Calculate the payment amount
            self.calculate_payment_amount()

    def borrow_definitive_answer(self, schools):
        # Get participant type
        participant_type = self.participant.vars.get('type')

        # Try to find a participant of the same type with a definitive answer
        same_type_participants = [
            p for p in self.session.get_participants()
            if p.vars.get('type') == participant_type and p.id != self.participant.id
        ]

        # Check same-type participants first
        borrowed_answer = self.find_definitive_answer(same_type_participants, schools)

        # If no definitive answer found, try all other participants
        if not borrowed_answer:
            other_participants = [
                p for p in self.session.get_participants()
                if p.id != self.participant.id and p not in same_type_participants
            ]
            borrowed_answer = self.find_definitive_answer(other_participants, schools)

        # If still no definitive answer, choose randomly
        if not borrowed_answer:
            self.payment_choice = random.choice(schools)
            self.payment_calculation_method = 'random'
            self.payment_source_participant = 'none'

        # Calculate the payment amount
        self.calculate_payment_amount()

    def find_definitive_answer(self, participants, schools):
        comparison = self.payment_comparison
        round_num = self.payment_round

        for p in participants:
            pref_data = p.vars.get(f'preference_{round_num}', {})
            answer = pref_data.get(comparison, '')

            # Check if the answer is definitive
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

    def calculate_payment_amount(self):  # [Updated to use subsession results]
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
        school_description = C.TABLE_INSTRUCTIONS[table_name].get(self.payment_choice, '')
        self.payment_description = school_description
        subsession = self.subsession
        if subsession.lottery_results_submitted:
            if 'get $15' in school_description:
                self.payment_amount = cu(15)
            elif 'one ball will be drawn' in school_description:
                if '$18 and 6 labeled $8' in school_description:
                    self.payment_amount = subsession.risky_lottery46_result
                elif '$15 and 3 labeled $8' in school_description:
                    self.payment_amount = subsession.risky_lottery73_result
                elif 'some balls labeled $18 and some labeled $8' in school_description:
                    self.payment_amount = subsession.ambiguous_lottery_result
                else:
                    self.payment_amount = cu(5)
            else:
                self.payment_amount = cu(5)
        else:
            if 'get $15' in school_description:
                self.payment_amount = cu(15)
            elif 'one ball will be drawn' in school_description:
                self.payment_amount = cu(18 if '$18' in school_description else 15)  # Provisional optimistic default
            else:
                self.payment_amount = cu(5)

    def get_payment_table_data(self):
        """Get the relevant table data for the payment page"""
        # Get participant type and determine which table to show
        participant_type = self.participant.vars.get('type')

        if self.payment_app == 'preference':
            if self.payment_round == 1:
                if participant_type == 1:
                    table_name = 'Table1'
                elif participant_type == 2:
                    table_name = 'Table2'
                else:  # type 3
                    table_name = 'Table3'
            else:  # round 2
                if participant_type == 1:
                    table_name = 'Table4'
                elif participant_type == 2:
                    table_name = 'Table5'
                else:  # type 3
                    table_name = 'Table6'
        else:  # mechanisms app
            if self.payment_round <= 2:
                if participant_type == 1:
                    table_name = 'Table1'
                elif participant_type == 2:
                    table_name = 'Table2'
                else:  # type 3
                    table_name = 'Table3'
            else:  # rounds 3-4
                if participant_type == 1:
                    table_name = 'Table4'
                elif participant_type == 2:
                    table_name = 'Table5'
                else:  # type 3
                    table_name = 'Table6'
        # Return the table data
        return TABLES[table_name], table_name


# Modified page sequence and class to position experimenter input correctly

class Survey(Page):
    form_model = 'player'
    form_fields = ['understanding']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # Calculate the provisional payment after survey is completed
        player.calculate_payment()


class RoundSelection(Page):
    @staticmethod
    def vars_for_template(player: Player):
        # Get the relevant table data
        table_data, table_name = player.get_payment_table_data()

        # Format payment information based on the app
        if player.payment_app == 'preference':
            app_display = "Part 1"
            comparison_map = {
                'ab': ['A', 'B'],
                'ac': ['A', 'C'],
                'bc': ['B', 'C']
            }
            schools = comparison_map.get(player.payment_comparison, ['A', 'B'])
            schools_compared = ' and '.join(schools)
            comparison_display = {
                'ab': 'School A vs School B',
                'ac': 'School A vs School C',
                'bc': 'School B vs School C'
            }.get(player.payment_comparison, '')

            # Get original answer
            pref_answers = player.participant.vars.get(f'preference_{player.payment_round}', {})
            original_answer = pref_answers.get(player.payment_comparison, '')

            # Determine source of payment choice
            if player.payment_calculation_method == 'direct':
                if f"{schools[0]} is better than {schools[1]}" in original_answer:
                    choice_explanation = f"Your answer to this question is: {schools[0]} is better than {schools[1]}. Therefore you will be paid by School {player.payment_choice}."
                elif f"{schools[1]} is better than {schools[0]}" in original_answer:
                    choice_explanation = f"Your answer to this question is: {schools[1]} is better than {schools[0]}. Therefore you will be paid by School {player.payment_choice}."
                else:
                    choice_explanation = f"Therefore you will be paid by School {player.payment_choice}."
            elif player.payment_calculation_method == 'borrowed':
                choice_explanation = f"Your answer to this question is: Cannot compare {schools[0]} and {schools[1]}. You are paid by student {player.payment_source_participant}'s answer: Therefore you will be paid by School {player.payment_choice}."
            elif player.payment_calculation_method == 'random':
                choice_explanation = f"Your answer to this question is: Cannot compare {schools[0]} and {schools[1]}. There is no student providing a definitive answer: You are randomly paid by School {player.payment_choice}."
            else:  # random_fallback
                choice_explanation = f"You are randomly paid by School {player.payment_choice} due to missing or inconsistent data."
        else:  # mechanisms app
            app_display = "Part 2"
            comparison_display = "School Matching"
            original_answer = ""
            schools_compared = ""
            choice_explanation = f"You were matched with School {player.payment_choice} in Part 2 Round {player.payment_round}."

        # Calculate total payment (including participation fee)
        participation_fee = cu(5)
        total_payment = player.payment_amount + participation_fee

        # This is definitely a provisional payment view
        is_provisional = True
        print(player, {player.payment_choice})
        return {
            'app_display': app_display,
            'round_number': player.payment_round,
            'comparison_display': comparison_display,
            'payment_choice': player.payment_choice,
            'payment_description': player.payment_description,
            'payment_amount': player.payment_amount,
            'choice_explanation': choice_explanation,
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
            'participation_fee': participation_fee,
            'total_payment': total_payment,
            'is_provisional': True
        }



class ExperimenterPage(Page):
    form_model = 'player'
    form_fields = ['admin_password', 'ambiguous_lottery_result', 'risky_lottery46_result', 'risky_lottery73_result']

    @staticmethod
    def is_displayed(player: Player):
        request = player.participant._current_request
        result = request and request.GET.get('experimenter_mode') == '1'
        print(f"ExperimenterPage is_displayed: {result}, Request: {request.GET if request else None}")
        return result

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # Verify admin password
        if player.admin_password == C.ADMIN_PASSWORD:
            # Update subsession lottery results
            subsession = player.subsession
            subsession.ambiguous_lottery_result = player.ambiguous_lottery_result
            subsession.risky_lottery46_result = player.risky_lottery46_result
            subsession.risky_lottery73_result = player.risky_lottery73_result
            subsession.lottery_results_submitted = True

            # Recalculate payments for all players
            for p in subsession.get_players():
                p.calculate_payment()


# Update the FinalPayment page to ensure it is displayed
class FinalPayment(Page):
    @staticmethod
    def vars_for_template(player: Player):
        if not player.subsession.lottery_results_submitted:
            player.calculate_payment()
            is_provisional = True
        else:
            player.calculate_payment()  # Recalculate with actual results
            is_provisional = False
        table_data, table_name = player.get_payment_table_data()
        if player.payment_app == 'preference':
            app_display = "Part 1"
            comparison_map = {'ab': ['A', 'B'], 'ac': ['A', 'C'], 'bc': ['B', 'C']}
            comparison_display = {'ab': 'School A vs School B', 'ac': 'School A vs School C', 'bc': 'School B vs School C'}.get(player.payment_comparison, '')
        else:
            app_display = "Part 2"
            comparison_display = "School Matching"
        participation_fee = cu(5)
        total_payment = player.payment_amount + participation_fee
        lottery_result_details = ""
        if not is_provisional:
            if "some balls labeled $18 and some labeled $8" in player.payment_description:
                lottery_result_details = f"Drawing from the urn containing some balls labeled $18 and some labeled $8: ${player.subsession.ambiguous_lottery_result}"
            elif "$18 and 6 labeled $8" in player.payment_description:
                lottery_result_details = f"Drawing from the urn containing 4 balls labeled $18 and 6 labeled $8: ${player.subsession.risky_lottery46_result}"
            elif "$15 and 3 labeled $8" in player.payment_description:
                lottery_result_details = f"Drawing from the urn containing 7 balls labeled $15 and 3 labeled $8: ${player.subsession.risky_lottery73_result}"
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
            'total_payment': total_payment,
            'is_provisional': is_provisional
        }


class ThankYou(Page):
    pass


page_sequence = [
    Survey,                  # First, complete the survey
    RoundSelection,          # Then see provisional payment (participants stay here)
    ExperimenterPage,   # Experimenter input page (only shown if URL has parameter)
    FinalPayment,            # See final payment with actual lottery results (advance via monitor)
    ThankYou                 # Thank you page
]
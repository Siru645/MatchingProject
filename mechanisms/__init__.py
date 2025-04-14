# mechanisms/__init__.py
from otree.api import *
import random
from preference.tables import TABLES
from .TTCMechanism import TTC
from .DAMechanism import DA

doc = """
mechanisms for pairwise comparison submission with one list
"""


class C(BaseConstants):
    NAME_IN_URL = 'mechanisms'
    PLAYERS_PER_GROUP = 3
    NUM_ROUNDS = 20
    TABLE_INSTRUCTIONS = {
        'Table1': {
            'X': 'each ball pays $18 or $8, but the mix is not shown',
            'Y': '4 balls pay $18 each, 6 balls pay $8 each',
            'Z': 'pays $15 for sure'
        },
        'Table2': {
            'X': '4 balls pay $18 each, 6 balls pay $8 each',
            'Y': 'each ball pays $18 or $8, but the mix is not shown',
            'Z': 'pays $15 for sure'
        },
        'Table3': {
            'X': 'pays $15 for sure',
            'Y': '4 balls pay $18 each, 6 balls pay $8 each',
            'Z': '7 balls pay $15 each, 3 balls pay $8 each'
        },
        'Table4': {
            'X': 'pays $15 for sure',
            'Y': '7 balls pay $15 each, 3 balls pay $8 each',
            'Z': '4 balls pay $18 each, 6 balls pay $8 each'
        },
        'Table5': {
            'X': '4 balls pay $18 each, 6 balls pay $8 each',
            'Y': 'each ball pays $18 or $8, but the mix is not shown',
            'Z': '7 balls pay $15 each, 3 balls pay $8 each'
        },
        'Table6': {
            'X': 'each ball pays $18 or $8, but the mix is not shown',
            'Y': '4 balls pay $18 each, 6 balls pay $8 each',
            'Z': 'pays $15 for sure'
        }
    }

    # Table order mapping based on table_order_group
    # Group 1: Original order
    # Group 2: Reversed order (First half ⟷ Second half)
    TABLE_ORDER = {
        1: {  # Original order
            'first_half': {  # Rounds 1-3
                1: 'Table1',
                2: 'Table2',
                3: 'Table3'
            },
            'second_half': {  # Rounds 4-6
                1: 'Table4',
                2: 'Table5',
                3: 'Table6'
            }
        },
        2: {  # Reversed order
            'first_half': {  # Rounds 1-3
                1: 'Table4',
                2: 'Table5',
                3: 'Table6'
            },
            'second_half': {  # Rounds 4-6
                1: 'Table1',
                2: 'Table2',
                3: 'Table3'
            }
        }
    }


def creating_session(self):
    # Get all players
    players = self.get_players()

    # Store types and table order groups from participant vars
    for p in players:
        p.participant_type = p.participant.vars.get('type')
        p.table_order_group = p.participant.vars.get('table_order_group', 1)  # Default to 1 if not set

    # First, organize players by table order group
    players_by_table_order = {1: [], 2: []}

    for p in players:
        table_order = p.table_order_group
        players_by_table_order[table_order].append(p)

    # Group matrix that will hold all groups from both table order groups
    group_matrix = []

    # Process each table order group separately
    for table_order, group_players in players_by_table_order.items():
        # Skip empty groups
        if not group_players:
            continue

        # Create a dictionary to organize players by type within this table order group
        players_by_type = {1: [], 2: [], 3: []}

        # Sort players into buckets by type
        for p in group_players:
            player_type = p.participant_type
            players_by_type[player_type].append(p)

        # Shuffle each type group to randomize grouping each round
        for type_group in players_by_type.values():
            random.shuffle(type_group)

        # Calculate how many complete groups we can form from this table order group
        # (a complete group needs one player of each type)
        group_count = min(len(players_by_type[1]), len(players_by_type[2]), len(players_by_type[3]))

        # Create new groups with one player from each type within this table order group
        for i in range(group_count):
            new_group = [
                players_by_type[1].pop(),
                players_by_type[2].pop(),
                players_by_type[3].pop()
            ]
            group_matrix.append(new_group)

        # Handle any remaining players (there might be some uneven distribution of types)
        # Create groups with as many remaining types as possible
        remaining_players = []
        for type_list in players_by_type.values():
            remaining_players.extend(type_list)

        # If we have enough remaining players to form additional groups
        while len(remaining_players) >= C.PLAYERS_PER_GROUP:
            new_group = [remaining_players.pop() for _ in range(C.PLAYERS_PER_GROUP)]
            group_matrix.append(new_group)

        # Any leftover players are added to existing groups (if any exist)
        if remaining_players and group_matrix:
            for p in remaining_players:
                # Add to smallest existing group
                group_matrix[0].append(p)
                # Sort groups by size for next iteration
                group_matrix.sort(key=len)

    # Set the new group matrix
    self.set_group_matrix(group_matrix)

    # Updated student role assignment with mirrored roles for group 2
    for p in self.get_players():
        # Assign student role based on participant type, table order group, and round
        if p.table_order_group == 1:
            # Original role assignment (group 1)
            if self.round_number <= C.NUM_ROUNDS * 0.5:
                # First half of rounds
                if p.participant_type == 1:
                    p.student_role = 'a'
                elif p.participant_type == 2:
                    p.student_role = 'b'
                else:  # type 3
                    p.student_role = 'c'
            else:
                # Second half of rounds
                if p.participant_type == 1:
                    p.student_role = 'c'
                elif p.participant_type == 2:
                    p.student_role = 'a'
                else:  # type 3
                    p.student_role = 'b'
        else:
            # Mirrored role assignment (group 2)
            if self.round_number <= C.NUM_ROUNDS * 0.5:
                # First half of rounds
                if p.participant_type == 1:
                    p.student_role = 'c'
                elif p.participant_type == 2:
                    p.student_role = 'a'
                else:  # type 3
                    p.student_role = 'b'
            else:
                # Second half of rounds
                if p.participant_type == 1:
                    p.student_role = 'a'
                elif p.participant_type == 2:
                    p.student_role = 'b'
                else:  # type 3
                    p.student_role = 'c'


def run_matching_mechanism(players, mechanism):
    """
    Generic function to run a matching mechanism (TTC or DA)

    Args:
        players: List of player objects
        mechanism: Function reference to TTC or DA algorithm
    """

    # Step 1: Prepare student preferences
    StPrefs = {}
    for player in players:
        # Use student roles as keys
        StPrefs[player.student_role] = player.preference_lists.split(',')

    # Step 2: Prepare school preferences (fixed for all mechanisms)
    SchPrefs = {
        'X': ['a', 'c', 'b'],
        'Y': ['b', 'a', 'c'],
        'Z': ['c', 'b', 'a']
    }

    # Step 3: Run the matching algorithm
    ResStud = mechanism(StPrefs, SchPrefs)

    # Step 4: Assign results to players
    for player in players:
        player.assigned_school = ResStud.get(player.student_role, "No match")


def ttc_o(players):
    run_matching_mechanism(players, TTC)


def da_o(players):
    run_matching_mechanism(players, DA)


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    # Store participant type
    participant_type = models.IntegerField()
    # Store table order group
    table_order_group = models.IntegerField()
    # Student role (a, b, or c)
    student_role = models.StringField()
    # Submitted preference
    preference_lists = models.StringField()
    # Field to store assigned school
    assigned_school = models.StringField()

    # Define fields to store answers
    xy = models.StringField(choices=['X is better', 'Y is better'],
                            widget=widgets.RadioSelect)
    xz = models.StringField(choices=['X is better', 'Z is better'],
                            widget=widgets.RadioSelect)
    yz = models.StringField(choices=['Y is better', 'Z is better'],
                            widget=widgets.RadioSelect)

    # Add field for irrationality indicator
    irrational_indicator = models.IntegerField(initial=0)  # 0=rational, 1=cyclical

    def check_rationality(self):
        # Define cyclical patterns
        cyclical_patterns = [
            ('X is better', 'Z is better', 'Y is better'),
            ('Y is better', 'X is better', 'Z is better'),
        ]

        current_pattern = (self.xy, self.xz, self.yz)
        if current_pattern in cyclical_patterns:
            self.irrational_indicator = 1
        else:
            self.irrational_indicator = 0

    def get_table_name(self):
        participant_type = self.participant.vars.get('type')
        table_order_group = self.participant.vars.get('table_order_group', 1)  # Default to 1 if not set

        # Determine if we're in the first or second half of rounds
        half = 'first_half' if self.round_number <= C.NUM_ROUNDS * 0.5 else 'second_half'

        # Get the table name based on table_order_group, half, and participant_type
        return C.TABLE_ORDER[table_order_group][half][participant_type]

    def get_preference_round(self):
        """Returns which preference round to show data from"""
        # For group 1, this is unchanged
        # For group 2, we need to flip the round reference
        table_order_group = self.participant.vars.get('table_order_group', 1)

        if table_order_group == 1:
            # Original behavior
            return 1 if self.round_number <= C.NUM_ROUNDS * 0.5 else 2
        else:
            # Reversed behavior for group 2
            return 2 if self.round_number <= C.NUM_ROUNDS * 0.5 else 1

    def get_all_students_answers(self):
        """Returns answers for all students in the group"""
        group = self.group
        all_players = group.get_players()
        preference_round = self.get_preference_round()

        # Dictionary to store answers for all roles
        answers = {
            'a': {'xy': 'No data', 'xz': 'No data', 'yz': 'No data'},
            'b': {'xy': 'No data', 'xz': 'No data', 'yz': 'No data'},
            'c': {'xy': 'No data', 'xz': 'No data', 'yz': 'No data'}
        }

        # Fill in available data from all players
        for p in all_players:
            # Get the player's role
            role = p.student_role
            # Retrieve the player's data from the preference app
            pref_data = p.participant.vars.get(f'preference_{preference_round}')

            if pref_data:
                # Update the existing dictionary entries rather than replacing the whole dictionary
                answers[role]['xy'] = pref_data.get('xy', 'No data')
                answers[role]['xz'] = pref_data.get('xz', 'No data')
                answers[role]['yz'] = pref_data.get('yz', 'No data')
        return answers

    def should_inherit_from_previous_round(self):
        # First round can't inherit
        if self.round_number == 1:
            return False
        # Round at the start of second half also starts fresh (no inheritance)
        if self.round_number == C.NUM_ROUNDS * 0.5 + 1:
            return False
        # All other rounds should inherit from the previous round
        return True

    def get_previous_round_answers(self):
        """Gets previous round answers if they exist"""
        if self.round_number > 1:
            previous_player = self.in_round(self.round_number - 1)
            if previous_player.xy and previous_player.xz and previous_player.yz:
                return {
                    'xy': previous_player.xy,
                    'xz': previous_player.xz,
                    'yz': previous_player.yz,
                    'preference_lists': previous_player.preference_lists
                }
        return None


class Introduction(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1


class SubmitPreference(Page):
    form_model = 'player'
    form_fields = ['xy', 'xz', 'yz', 'preference_lists']

    @staticmethod
    def get_form_fields(player):
        # Always return all fields
        return ['xy', 'xz', 'yz', 'preference_lists']

    @staticmethod
    def get_initial_values(player):
        """Pre-fill the form with values from the previous round if needed"""
        if not player.should_inherit_from_previous_round():
            return {}

        previous_answers = player.get_previous_round_answers()
        if not previous_answers:
            return {}

        return {
            'xy': previous_answers['xy'],
            'xz': previous_answers['xz'],
            'yz': previous_answers['yz'],
            'preference_lists': previous_answers['preference_lists']
        }

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # Check rationality after answers are submitted
        player.check_rationality()

        # Store the answers in participant.vars for easy access
        player.participant.vars[f'mechanisms_answers_round{player.round_number}'] = {
            'xy': player.xy,
            'xz': player.xz,
            'yz': player.yz,
            'preference_lists': player.preference_lists
        }

    @staticmethod
    def vars_for_template(player: Player):
        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        preference_round = player.get_preference_round()
        current_round = player.round_number
        halfway_round = int(C.NUM_ROUNDS * 0.5) + 1

        # Get answers from all students
        all_students_answers = player.get_all_students_answers()

        # Check if we should inherit from previous round
        inherit_from_previous = player.should_inherit_from_previous_round()
        previous_answers = player.get_previous_round_answers() if inherit_from_previous else None

        return {
            'priority_table': TABLES['Priority_table'],
            'table_data': table_data,
            'headers': table_data['headers'],
            'rows': table_data['rows'],
            'column_widths': table_data['column_widths'],
            'round_number': player.round_number,
            'table_instructions': C.TABLE_INSTRUCTIONS[table_name],
            'page_title': f'Part 2 Round {player.round_number}',
            'student_role': player.student_role,
            'preference_round': preference_round,
            'current_round': current_round,
            'halfway_round': halfway_round,
            'answer_data': all_students_answers,
            'inherit_from_previous': inherit_from_previous,
            'previous_round': player.round_number - 1 if inherit_from_previous else None,
            'previous_answers': previous_answers
        }


class WaitForGroupMembers(WaitPage):
    @staticmethod
    def after_all_players_arrive(group: Group):
        # Get all players in the group
        players = group.get_players()

        # Get the treatment from session config
        treatment = group.session.config.get('treatment')

        # Run the appropriate mechanism based on treatment
        if treatment == 'TTC_O':
            ttc_o(players)
        elif treatment == 'DA_O':
            da_o(players)
        else:
            # Warning for unknown treatment
            print(f"WARNING: Unknown treatment '{treatment}'. Defaulting to TTC_O.")
            ttc_o(players)

        # Store the assigned school in participant vars for each player
        for player in players:
            # Store a direct reference for easier access
            player.participant.vars[f'mechanisms_round{player.round_number}'] = {
                'assigned_school': player.assigned_school
            }
            # Print assignment for debugging
            print(f"Player {player.id_in_group} (role {player.student_role}): assigned to {player.assigned_school}")


class Results(Page):
    @staticmethod
    def vars_for_template(player: Player):
        # Get all players in the group
        group_players = player.group.get_players()

        # Create a list of players with their school details
        players_with_details = []
        for p in group_players:
            # Get the correct table for each specific player based on their type and the round
            player_table_name = p.get_table_name()
            player_table_instructions = C.TABLE_INSTRUCTIONS[player_table_name]

            # Ensure assigned_school exists
            assigned_school = p.assigned_school or "No match"

            # Pre-process the preference list into a list of schools
            preference_list_array = []
            if p.preference_lists:
                preference_list_array = [school.strip() for school in p.preference_lists.split(',')]

            # Create a pre-formatted HTML string with dashes between schools but not after the last one
            formatted_preferences = []
            for i, school in enumerate(preference_list_array):
                # Apply highlighting class if this is the assigned school
                if school == assigned_school:
                    formatted_school = f'<span class="school-preference highlighted-school">{school}</span>'
                else:
                    formatted_school = f'<span class="school-preference">{school}</span>'

                formatted_preferences.append(formatted_school)

                # Add a dash if it's not the last school
                if i < len(preference_list_array) - 1:
                    formatted_preferences.append('<span class="connector">-</span>')

            formatted_preferences_html = ''.join(formatted_preferences)

            # Get school details with defensive check
            school_details = "No details available"
            if assigned_school in player_table_instructions:
                school_details = player_table_instructions[assigned_school]

            player_info = {
                'id': p.id_in_group,
                'student_role': p.student_role or 'Unknown',  # Add defensive check
                'assigned_school': assigned_school,
                'preference_list_array': preference_list_array,
                'formatted_preferences_html': formatted_preferences_html,
                'is_you': p.id_in_group == player.id_in_group,
                'school_details': school_details,
                'table_name': player_table_name
            }
            players_with_details.append(player_info)

        # Get your own table instructions and school details
        your_table_name = player.get_table_name()
        your_table_instructions = C.TABLE_INSTRUCTIONS[your_table_name]

        # Ensure assigned_school exists
        assigned_school = player.assigned_school or "No match"

        # Get school details with defensive check
        your_school_details = "No details available"
        if assigned_school in your_table_instructions:
            your_school_details = your_table_instructions[assigned_school]

        # Create a dictionary for the template
        return {
            'assigned_school': assigned_school,
            'round_number': player.round_number,
            'student_role': player.student_role or 'Unknown',  # Add defensive check
            'your_school_details': your_school_details,
            'players_with_details': players_with_details,
            'table_name': your_table_name,
            'C': C  # Add this line to pass constants to the template
        }


class WaitPage1(WaitPage):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS


class FirstReminder(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1

    @staticmethod
    def vars_for_template(player: Player):
        return {
            'student_role': player.student_role or 'Unknown',  # Add defensive check
            'table_order_group': player.table_order_group or 1  # Add defensive check
        }


class MidReminder(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS * 0.5 + 1

    @staticmethod
    def vars_for_template(player: Player):
        return {
            'student_role': player.student_role or 'Unknown',  # Add defensive check
            'table_order_group': player.table_order_group or 1  # Add defensive check
        }


page_sequence = [
    Introduction,
    FirstReminder,
    MidReminder,
    SubmitPreference,
    WaitForGroupMembers,
    Results,
    WaitPage1
]
# mechanisms/__init__.py
from otree.api import *
import random
from preference.tables import TABLES  # Import tables from preference app
from .TTCMechanism import TTC
from .DAMechanism import DA

doc = """
mechanisms for one-list submission
"""

class C(BaseConstants):
    NAME_IN_URL = 'mechanisms'
    PLAYERS_PER_GROUP = 3
    NUM_ROUNDS = 2  # Simplified to 4 rounds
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

def creating_session(self):
    # Group players by type
    players = self.get_players()

    # Store types from the first app
    for p in players:
        p.participant_type = p.participant.vars.get('type')

    # Create a dictionary to organize players by type
    players_by_type = {1: [], 2: [], 3: []}

    # Sort players into buckets by type
    for p in players:
        player_type = p.participant.vars.get('type')
        players_by_type[player_type].append(p)

    # Shuffle each type group to randomize grouping each round
    for type_group in players_by_type.values():
        random.shuffle(type_group)

    # Create new groups with one player from each type
    group_matrix = []
    num_groups = len(players) // C.PLAYERS_PER_GROUP

    for i in range(num_groups):
        new_group = [
            players_by_type[1].pop() if players_by_type[1] else None,
            players_by_type[2].pop() if players_by_type[2] else None,
            players_by_type[3].pop() if players_by_type[3] else None
        ]
        # Remove None values in case there are uneven numbers
        new_group = [p for p in new_group if p is not None]
        group_matrix.append(new_group)

    # Set the new group matrix
    self.set_group_matrix(group_matrix)

    # Add shuffling of initial school order for each player in each round
    for p in self.get_players():
        # Randomly shuffle schools for initial ordering
        schools = ['A', 'B', 'C']
        random.shuffle(schools)
        p.initial_school_order = ','.join(schools)

        # Assign student role based on type and round
        if self.round_number <= C.NUM_ROUNDS*0.5:
            # First two rounds
            if p.participant_type == 1:
                p.student_role = 'a'
            elif p.participant_type == 2:
                p.student_role = 'b'
            else:  # type 3
                p.student_role = 'c'
        else:
            # Last two rounds
            if p.participant_type == 1:
                p.student_role = 'c'
            elif p.participant_type == 2:
                p.student_role = 'a'
            else:  # type 3
                p.student_role = 'b'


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
        StPrefs[player.student_role] = player.preference_order.split(',')

    # Step 2: Prepare school preferences (fixed for all mechanisms)
    SchPrefs = {
        'A': ['a', 'c', 'b'],
        'B': ['b', 'a', 'c'],
        'C': ['c', 'b', 'a']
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
    # Store the initial random order of schools
    initial_school_order = models.StringField()
    # Student role (a, b, or c)
    student_role = models.StringField()
    # Submitted preference
    preference_order = models.StringField()
    # Field to store assigned school
    assigned_school = models.StringField()


    def get_table_name(self):
        participant_type = self.participant.vars.get('type')

        # First two rounds use preference app round 1 tables
        if self.round_number <= 2:
            if participant_type == 1:
                return 'Table1'
            elif participant_type == 2:
                return 'Table2'
            else:  # type 3
                return 'Table3'
        # Rounds 3 and 4 use preference app round 2 tables
        else:
            if participant_type == 1:
                return 'Table4'
            elif participant_type == 2:
                return 'Table5'
            else:  # type 3
                return 'Table6'

    def get_other_students_roles(self):
        """Returns roles of other students in group"""
        all_roles = ['a', 'b', 'c']
        all_roles.remove(self.student_role)
        return all_roles

    def get_preference_round(self):
        """Returns which preference round to show data from"""
        return 1 if self.round_number <= 2 else 2

    def get_other_students_answers(self):
        """Get other students' answers from preference app"""
        group = self.group
        other_players = [p for p in group.get_players() if p.id_in_group != self.id_in_group]
        preference_round = self.get_preference_round()

        answers = {}
        for p in other_players:
            # Retrieve the player's data from the preference app
            # Assuming the preference app's player model has fields ab, ac, and bc
            pref_app_player = p.participant.vars.get(f'preference_{preference_round}')
            if pref_app_player:
                answers[p.student_role] = {
                    'ab': pref_app_player.get('ab', 'No answer'),
                    'ac': pref_app_player.get('ac', 'No answer'),
                    'bc': pref_app_player.get('bc', 'No answer')
                }
            else:
                answers[p.student_role] = {
                    'ab': 'No answer',
                    'ac': 'No answer',
                    'bc': 'No answer'
                }

        return answers


class Introduction(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1


class SubmitPreference(Page):
    form_model = 'player'
    form_fields = ['preference_order']

    @staticmethod
    def vars_for_template(player: Player):
        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        preference_round = player.get_preference_round()

        # Get other students' answers
        other_students_answers = player.get_other_students_answers()
        other_student_roles = player.get_other_students_roles()

        # Create a simplified data structure for the template
        answer_data = {
            'role1': other_student_roles[0],
            'role2': other_student_roles[1],
            'ab1': other_students_answers.get(other_student_roles[0], {}).get('ab', 'No data'),
            'ac1': other_students_answers.get(other_student_roles[0], {}).get('ac', 'No data'),
            'bc1': other_students_answers.get(other_student_roles[0], {}).get('bc', 'No data'),
            'ab2': other_students_answers.get(other_student_roles[1], {}).get('ab', 'No data'),
            'ac2': other_students_answers.get(other_student_roles[1], {}).get('ac', 'No data'),
            'bc2': other_students_answers.get(other_student_roles[1], {}).get('bc', 'No data'),
        }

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
            'other_student_roles': other_student_roles,
            'answer_data': answer_data
        }


class WaitForGroupMembers(WaitPage):
    @staticmethod
    def after_all_players_arrive(group: Group):
        # Get all players in the group
        players = group.get_players()

        # Get the treatment from session config
        treatment = group.session.config['treatment']

        # Run the appropriate mechanism based on treatment
        if treatment == 'TTC_O':
            ttc_o(players)
        elif treatment == 'DA_O':
            da_o(players)
        else:
            # Default to TTC if treatment is not specified or unknown
            ttc_o(players)

        # Store the assigned school in participant vars for each player
        for player in players:
            # Store a direct reference for easier access
            player.participant.vars[f'mechanisms_round{player.round_number}'] = {
                'assigned_school': player.assigned_school
            }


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

            player_info = {
                'id': p.id_in_group,
                'student_role': p.student_role,
                'assigned_school': p.assigned_school,
                'is_you': p.id_in_group == player.id_in_group,
                'school_details': player_table_instructions[p.assigned_school],
                'table_name': player_table_name
            }
            players_with_details.append(player_info)

        # Get your own table instructions and school details
        your_table_name = player.get_table_name()
        your_table_instructions = C.TABLE_INSTRUCTIONS[your_table_name]
        your_school_details = your_table_instructions[player.assigned_school]

        # Create a dictionary for the template
        return {
            'assigned_school': player.assigned_school,
            'round_number': player.round_number,
            'student_role': player.student_role,
            'your_school_details': your_school_details,
            'players_with_details': players_with_details,
            'table_name': your_table_name
        }

class WaitPage1(WaitPage):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS

class MidReminder(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS*0.5

page_sequence = [
    Introduction,
    SubmitPreference,
    WaitForGroupMembers,
    Results,
    MidReminder,
    WaitPage1
]
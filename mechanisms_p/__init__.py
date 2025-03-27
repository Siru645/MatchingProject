# mechanisms_p/__init__.py
from otree.api import *
import random
from preference.tables import TABLES
doc = """
mechanisms for pairwise comparison submission
"""

class C(BaseConstants):
    NAME_IN_URL = 'mechanisms_p'
    PLAYERS_PER_GROUP = 3
    NUM_ROUNDS = 20  # Simplified to 4 rounds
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


def run_matching_mechanism(players, mechanism, treatment):
    """
    Run a matching mechanism (DA or TTC) with multiple preference lists for each student,
    trying all possible combinations of preference lists.

    Args:
        players: List of player objects
        mechanism: Function reference to the matching algorithm (DA or TTC)
        treatment: String indicating the experimental treatment ('DA_P' or 'TTC_P')

    Returns:
        Dictionary mapping students to their assigned schools after selection
    """
    import copy

    # Step 1: Extract student roles and their multiple preference lists
    student_pref_lists = {}
    for player in players:
        # Parse the string-formatted preference lists
        pref_lists_str = player.preference_lists

        # Split by semicolon if multiple lists exist
        if ';' in pref_lists_str:
            lists = pref_lists_str.split(';')
        else:
            lists = [pref_lists_str]

        student_pref_lists[player.student_role] = lists

    print(f"student_pref_lists: {student_pref_lists}")

    # Step 2: Prepare school preferences (fixed for all  mechanisms)
    SchPrefs = {
        'A': ['a', 'c', 'b'],
        'B': ['b', 'a', 'c'],
        'C': ['c', 'b', 'a']
    }

    # Step 3: Generate all possible combinations of preference lists
    def generate_all_combinations(roles, student_lists, current_combo=None, index=0):
        if current_combo is None:
            current_combo = {}

        if index == len(roles):
            return [current_combo.copy()]

        current_role = roles[index]
        combinations = []

        for pref_list in student_lists[current_role]:
            current_combo[current_role] = pref_list
            combinations.extend(generate_all_combinations(roles, student_lists, current_combo, index + 1))

        return combinations

    student_roles = list(student_pref_lists.keys())
    all_combinations = generate_all_combinations(student_roles, student_pref_lists)

    print(f"Generated {len(all_combinations)} combinations")

    # Step 4: Run the matching mechanism for each combination
    all_matchings = []
    for combo_idx, combo in enumerate(all_combinations):
        print(f"Processing combination {combo_idx + 1}/{len(all_combinations)}: {combo}")

        # Format for the matching mechanism
        StPrefs = {}
        for role, preferences_str in combo.items():
            # Convert comma-separated string to list, ensuring it matches expected format
            preferences_list = preferences_str.split(',')
            # Make sure each item in the list is stripped of whitespace
            preferences_list = [p.strip() for p in preferences_list]
            StPrefs[role] = preferences_list

        # Create deep copies for the mechanism to avoid modifying the originals
        StPrefs_copy = copy.deepcopy(StPrefs)
        SchPrefs_copy = copy.deepcopy(SchPrefs)

        print(f"Calling mechanism with StPrefs: {StPrefs_copy}")
        print(f"Calling mechanism with SchPrefs: {SchPrefs_copy}")

        try:
            # Run the mechanism and store results
            result = mechanism(StPrefs_copy, SchPrefs_copy)
            print(f"Mechanism result: {result}")

            all_matchings.append({
                'preferences': combo,
                'matching': result
            })
        except Exception as e:
            print(f"Error running mechanism: {str(e)}")
            import traceback
            traceback.print_exc()

    # Check if we have any matchings
    if not all_matchings:
        print("No matchings were generated!")
        # Create a default matching
        default_matching = {role: 'No match' for role in student_roles}
        return default_matching

    # Step 5: Select the final matching based on the treatment
    final_matching = select_final_matching(all_matchings, treatment, student_pref_lists)
    print(f"Final matching selected: {final_matching}")

    # Step 6: Assign results to players
    for player in players:
        player.assigned_school = final_matching.get(player.student_role, "No match")
        print(f"Assigned {player.student_role} to {player.assigned_school}")

    return final_matching


def select_final_matching(all_matchings, treatment, student_pref_lists):
    """
    Select the final matching based on the experimental treatment.

    Args:
        all_matchings: List of dictionaries containing preferences and matchings
        treatment: String indicating the experimental treatment ('DA' or 'TTC')
        student_pref_lists: Dictionary mapping students to their preference lists

    Returns:
        Dictionary mapping students to their assigned schools
    """
    if treatment == 'DA_P':
        return select_DA_matching(all_matchings, student_pref_lists)

    elif treatment == 'TTC_P':
        return select_TTC_matching(all_matchings, student_pref_lists)

    else:
        # Default: return the first matching
        return all_matchings[0]['matching']


def select_DA_matching(all_matchings, student_pref_lists):
    """
    Select the final matching for DA treatment based on the number of students who would like to swap.
    The matching with the minimal number of students who would like to swap is selected.
    If multiple matchings have the same minimal number, one is randomly chosen.

    Args:
        all_matchings: List of dictionaries containing preferences and matchings
        student_pref_lists: Dictionary mapping students to their multiple preference lists

    Returns:
        Dictionary mapping students to their assigned schools
    """
    import random

    if not all_matchings:
        return {}  # Return empty dictionary if no matchings are available

    # Track the matchings with the minimum number of students who want to swap
    min_swap_count = float('inf')
    best_matchings = []

    for matching_data in all_matchings:
        matching = matching_data['matching']

        # Count how many students would like to swap in this matching
        # Consider ALL preference lists, not just the one used in this matching
        swap_count = count_students_willing_to_swap(matching, student_pref_lists)

        # Print for debugging
        print(f"Matching: {matching}, Swap count: {swap_count}")

        if swap_count < min_swap_count:
            min_swap_count = swap_count
            best_matchings = [matching]
        elif swap_count == min_swap_count:
            best_matchings.append(matching)

    print(f"Minimum swap count: {min_swap_count}")
    print(f"Found {len(best_matchings)} matchings with minimum swap count")

    # Randomly choose one of the best matchings
    chosen_matching = random.choice(best_matchings)

    print(f"Randomly selected matching: {chosen_matching}")
    return chosen_matching


def count_students_willing_to_swap(matching, student_pref_lists):
    """
    Count how many students would like to swap their allocations.
    A group of students is willing to swap if they all prefer another student's
    school to their own based on ALL of their preference lists.

    Args:
        matching: Dictionary mapping students to their assigned schools
        student_pref_lists: Dictionary mapping students to all their preference lists

    Returns:
        Number of students willing to swap (0, 2, or 3)
    """
    students = list(matching.keys())
    if len(students) != 3:
        return 0  # Not enough students for a swap

    # Parse all preference lists for each student
    parsed_pref_lists = {}
    for student_role, pref_lists in student_pref_lists.items():
        parsed_pref_lists[student_role] = []
        for pref_str in pref_lists:
            # Split and strip each preference list
            parsed_list = [school.strip() for school in pref_str.split(',')]
            parsed_pref_lists[student_role].append(parsed_list)

    # Check for a 3-way swap (cycle)
    # We'll check all possible 3-way cycles without hardcoding roles

    # 3-way swaps require checking all permutations of 3 students
    # There are 2 possible cycle directions with 3 students

    # Check for any valid 3-way swap
    if check_three_way_swap(students, matching, parsed_pref_lists):
        return 3  # All three students prefer a 3-way swap

    # Check for any valid 2-way swap
    if check_two_way_swap(students, matching, parsed_pref_lists):
        return 2  # Two students prefer to swap

    return 0  # No students willing to swap


def check_three_way_swap(students, matching, parsed_pref_lists):
    """
    Check if all three students would prefer a 3-way swap in ALL their preference lists.

    Args:
        students: List of student roles
        matching: Dictionary mapping students to their assigned schools
        parsed_pref_lists: Dictionary mapping students to their parsed preference lists

    Returns:
        True if a valid 3-way swap exists, False otherwise
    """
    # Try both possible cycle directions

    # Forward cycle: students[0] → students[1] → students[2] → students[0]
    forward_cycle = (
            all(prefers_school_over_another(pref_list, matching[students[1]], matching[students[0]])
                for pref_list in parsed_pref_lists[students[0]]) and
            all(prefers_school_over_another(pref_list, matching[students[2]], matching[students[1]])
                for pref_list in parsed_pref_lists[students[1]]) and
            all(prefers_school_over_another(pref_list, matching[students[0]], matching[students[2]])
                for pref_list in parsed_pref_lists[students[2]])
    )

    # Backward cycle: students[0] → students[2] → students[1] → students[0]
    backward_cycle = (
            all(prefers_school_over_another(pref_list, matching[students[2]], matching[students[0]])
                for pref_list in parsed_pref_lists[students[0]]) and
            all(prefers_school_over_another(pref_list, matching[students[0]], matching[students[1]])
                for pref_list in parsed_pref_lists[students[1]]) and
            all(prefers_school_over_another(pref_list, matching[students[1]], matching[students[2]])
                for pref_list in parsed_pref_lists[students[2]])
    )

    return forward_cycle or backward_cycle


def check_two_way_swap(students, matching, parsed_pref_lists):
    """
    Check if any two students would prefer to swap schools in ALL their preference lists.

    Args:
        students: List of student roles
        matching: Dictionary mapping students to their assigned schools
        parsed_pref_lists: Dictionary mapping students to their parsed preference lists

    Returns:
        True if a valid 2-way swap exists, False otherwise
    """
    # Check all possible pairs of students
    for i in range(len(students)):
        for j in range(i + 1, len(students)):
            student1 = students[i]
            student2 = students[j]

            # Check if both students prefer to swap in ALL their preference lists
            both_prefer_swap = (
                    all(prefers_school_over_another(pref_list, matching[student2], matching[student1])
                        for pref_list in parsed_pref_lists[student1]) and
                    all(prefers_school_over_another(pref_list, matching[student1], matching[student2])
                        for pref_list in parsed_pref_lists[student2])
            )

            if both_prefer_swap:
                return True

    return False


def prefers_school_over_another(preference_list, school1, school2):
    """
    Check if a student prefers school1 over school2 based on their preference list.

    Args:
        preference_list: List of schools in order of preference
        school1: First school to compare
        school2: Second school to compare

    Returns:
        True if the student prefers school1 over school2, False otherwise
    """
    try:
        rank1 = preference_list.index(school1)
        rank2 = preference_list.index(school2)
        return rank1 < rank2  # Lower index means higher preference
    except ValueError:
        # If either school is not in the list, assume they don't prefer school1
        return False


def select_TTC_matching(all_matchings, student_pref_lists):
    """
    Select the final matching for TTC treatment based on the number of students
    involved in blocking pairs. A matching with fewer students in blocking pairs
    is preferred. If multiple matchings have the same number, one is randomly chosen.

    Args:
        all_matchings: List of dictionaries containing preferences and matchings
        student_pref_lists: Dictionary mapping students to their preference lists

    Returns:
        Dictionary mapping students to their assigned schools
    """
    import random

    if not all_matchings:
        return {}  # Return empty dictionary if no matchings are available

    # School preferences (fixed for all mechanisms)
    SchPrefs = {
        'A': ['a', 'c', 'b'],
        'B': ['b', 'a', 'c'],
        'C': ['c', 'b', 'a']
    }

    # Track the matchings with the minimum number of students in blocking pairs
    min_blocking_count = float('inf')
    best_matchings = []

    for matching_data in all_matchings:
        matching = matching_data['matching']

        # Count students and schools involved in blocking pairs for this matching
        blocking_students, blocking_schools = count_blocking_pairs(matching, student_pref_lists, SchPrefs)

        # Print for debugging
        print(
            f"Matching: {matching}, Students in blocking pairs: {len(blocking_students)}, Schools in blocking pairs: {len(blocking_schools)}")

        # Store the counts in the matching data for future reference
        matching_data['blocking_students_count'] = len(blocking_students)
        matching_data['blocking_schools_count'] = len(blocking_schools)
        matching_data['blocking_students'] = blocking_students
        matching_data['blocking_schools'] = blocking_schools

        if len(blocking_students) < min_blocking_count:
            min_blocking_count = len(blocking_students)
            best_matchings = [matching_data]
        elif len(blocking_students) == min_blocking_count:
            best_matchings.append(matching_data)

    print(f"Minimum blocking students count: {min_blocking_count}")
    print(f"Found {len(best_matchings)} matchings with minimum blocking students")

    # Randomly choose one of the best matchings
    chosen_matching_data = random.choice(best_matchings)
    chosen_matching = chosen_matching_data['matching']

    # Report additional data about the chosen matching
    print(f"Randomly selected matching: {chosen_matching}")
    print(
        f"Blocking students ({len(chosen_matching_data['blocking_students'])}): {chosen_matching_data['blocking_students']}")
    print(
        f"Blocking schools ({len(chosen_matching_data['blocking_schools'])}): {chosen_matching_data['blocking_schools']}")

    return chosen_matching


def count_blocking_pairs(matching, student_pref_lists, SchPrefs):
    """
    Count how many students and schools are involved in blocking pairs.
    A blocking pair is a student-school pair where:
    1. The student prefers the school over their current match in ALL their preference lists
    2. The school prefers the student over its currently matched student

    Args:
        matching: Dictionary mapping students to their assigned schools
        student_pref_lists: Dictionary mapping students to all their preference lists
        SchPrefs: Dictionary mapping schools to their priority lists

    Returns:
        Tuple of (set of students involved in blocking pairs, set of schools involved in blocking pairs)
    """
    # Parse all preference lists for each student
    parsed_pref_lists = {}
    for student_role, pref_lists in student_pref_lists.items():
        parsed_pref_lists[student_role] = []
        for pref_str in pref_lists:
            # Split and strip each preference list
            parsed_list = [school.strip() for school in pref_str.split(',')]
            parsed_pref_lists[student_role].append(parsed_list)

    # Create inverse matching (school -> student)
    school_matching = {matching[student]: student for student in matching}

    # Find all blocking pairs and collect involved students and schools
    blocking_students = set()
    blocking_schools = set()
    blocking_pairs = []  # For detailed logging

    for student in matching:
        current_school = matching[student]

        # Check each school that's not the student's current school
        for school in SchPrefs:
            if school == current_school:
                continue

            # Check if student prefers this school in ALL their preference lists
            prefers_school = all(
                prefers_school_over_another(pref_list, school, current_school)
                for pref_list in parsed_pref_lists[student]
            )

            if prefers_school:
                # Check if school prefers this student over its current match
                current_match = school_matching.get(school)
                if current_match:
                    school_prefs = SchPrefs[school]
                    # Lower index = higher preference
                    if school_prefs.index(student) < school_prefs.index(current_match):
                        blocking_students.add(student)
                        blocking_schools.add(school)
                        blocking_pairs.append((student, school))
                else:
                    # If school is unmatched, it would accept any student
                    blocking_students.add(student)
                    blocking_schools.add(school)
                    blocking_pairs.append((student, school))

    # Log all blocking pairs for debugging
    if blocking_pairs:
        print(f"Found {len(blocking_pairs)} blocking pairs:")
        for student, school in blocking_pairs:
            print(f"  - Student {student} and School {school}")

    return blocking_students, blocking_schools


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    # Store participant type
    participant_type = models.IntegerField()
    # Student role (a, b, or c)
    student_role = models.StringField()
    # Field to store assigned school
    assigned_school = models.StringField()
    # Store the preference list(s) shown on the page
    preference_lists = models.StringField()
    # Store the initial random order of schools
    initial_school_order = models.StringField()

    # Define fields to store answers
    ab = models.StringField(choices=['A is better than B', 'B is better than A', 'Cannot compare A and B'],
                                   widget=widgets.RadioSelect, initial='A is better than B')
    ac = models.StringField(choices=['A is better than C', 'C is better than A', 'Cannot compare A and C'],
                                   widget=widgets.RadioSelect, initial='A is better than C')
    bc = models.StringField(choices=['B is better than C', 'C is better than B', 'Cannot compare B and C'],
                                   widget=widgets.RadioSelect,  initial='Cannot compare B and C')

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

class Introduction2(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1

class SubmitPreference(Page):
    form_model = 'player'
    form_fields = ['ab', 'ac', 'bc', 'preference_lists']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        # Check rationality after answers are submitted
        player.check_rationality()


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
        matching_result = None

        print(f"Treatment: {treatment}")
        print(f"Number of players: {len(players)}")
        try:
            # Try to import the mechanism functions
            if treatment == 'DA_P':
                try:
                    from mechanisms.DAMechanism import DA
                    print("Successfully imported DA from mechanisms package")
                    return run_matching_mechanism(players, DA, treatment)
                except ImportError:
                    from DAMechanism import DA
                    return run_matching_mechanism(players, DA, treatment)

            elif treatment == 'TTC_P':
                try:
                    from mechanisms.TTCMechanism import TTC
                    print("Successfully imported TTC from mechanisms package")
                    return run_matching_mechanism(players, TTC, treatment)
                except ImportError:
                    from TTCMechanism import TTC
                    return run_matching_mechanism(players, TTC, treatment)
            else:
                raise ValueError(f"Unknown treatment: {treatment}")
        except Exception as e:
            print(f"Error in WaitForGroupMembers: {str(e)}")
            import traceback
            traceback.print_exc()
            # Return a default matching in case of errors
            default_matching = {player.student_role: 'No match' for player in players}
            for player in players:
                player.assigned_school = default_matching.get(player.student_role, "No match")
            matching_result = default_matching

        # Store the assigned school in participant vars for each player
        for player in players:
            # Store a direct reference for easier access
            player.participant.vars[f'mechanisms_round{player.round_number}'] = {
                'assigned_school': player.assigned_school
            }
            print(f"Player {player.id_in_group}: role={player.student_role}, prefs={player.preference_lists}")
        return matching_result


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
    Introduction2,
    SubmitPreference,
    WaitForGroupMembers,
    Results,
    MidReminder,
    WaitPage1
]
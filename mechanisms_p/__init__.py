# mechanisms_p/__init__.py
from otree.api import *
import random
from preference.tables import TABLES

doc = """
mechanisms for pairwise comparison submission with multiple lists
"""


class C(BaseConstants):
    NAME_IN_URL = 'mechanisms_p'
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


# Revised creating_session function for mechanisms_p
def creating_session(self):
    # Get all players
    players = self.get_players()

    # Store types and table order groups from participant vars
    for p in players:
        p.participant_type = p.participant.vars.get('type', 0)  # Provide default value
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
            # Make sure the type is in our dictionary - if not, use a default
            if player_type not in players_by_type:
                player_type = 1
            players_by_type[player_type].append(p)

        # Shuffle each type group to randomize grouping each round
        for type_group in players_by_type.values():
            random.shuffle(type_group)

        # Calculate how many complete groups we can form from this table order group
        # (a complete group needs one player of each type)
        group_count = min(
            len(players_by_type[1] or []),
            len(players_by_type[2] or []),
            len(players_by_type[3] or [])
        )

        # Create new groups with one player from each type within this table order group
        for i in range(group_count):
            new_group = [
                players_by_type[1].pop() if players_by_type[1] else None,
                players_by_type[2].pop() if players_by_type[2] else None,
                players_by_type[3].pop() if players_by_type[3] else None
            ]
            # Remove None values in case there are uneven numbers
            new_group = [p for p in new_group if p is not None]
            if new_group:  # Only add non-empty groups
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
        'X': ['a', 'c', 'b'],
        'Y': ['b', 'a', 'c'],
        'Z': ['c', 'b', 'a']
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
    final_matching_data = select_final_matching(all_matchings, treatment, student_pref_lists)
    final_matching = final_matching_data['matching']
    selected_preferences = final_matching_data['preferences']

    print(f"Final matching selected: {final_matching}")
    print(f"Selected preferences: {selected_preferences}")

    # Step 6: Assign results to players
    for player in players:
        player.assigned_school = final_matching.get(player.student_role, "No match")
        player.selected_preference_list = selected_preferences.get(player.student_role, "")
        print(
            f"Assigned {player.student_role} to {player.assigned_school} with preference list {player.selected_preference_list}")

    return final_matching


def select_final_matching(all_matchings, treatment, student_pref_lists):
    """
    Select the final matching based on the experimental treatment.

    Args:
        all_matchings: List of dictionaries containing preferences and matchings
        treatment: String indicating the experimental treatment ('DA' or 'TTC')
        student_pref_lists: Dictionary mapping students to their preference lists

    Returns:
        Dictionary with matching and preferences used
    """
    if treatment == 'DA_P':
        return select_DA_matching(all_matchings, student_pref_lists)

    elif treatment == 'TTC_P':
        return select_TTC_matching(all_matchings, student_pref_lists)

    else:
        # Default: return the first matching with its preferences
        return {
            'matching': all_matchings[0]['matching'],
            'preferences': all_matchings[0]['preferences']
        }


def select_DA_matching(all_matchings, student_pref_lists):
    """
    Select the final matching for DA treatment based on the number of students who would like to swap.
    The matching with the minimal number of students who would like to swap is selected.
    If multiple matchings have the same minimal number, one is randomly chosen.

    Args:
        all_matchings: List of dictionaries containing preferences and matchings
        student_pref_lists: Dictionary mapping students to their multiple preference lists

    Returns:
        Dictionary with matching and preferences used
    """
    import random

    if not all_matchings:
        return {'matching': {}, 'preferences': {}}  # Return empty dictionaries if no matchings are available

    # Track the matchings with the minimum number of students who want to swap
    min_swap_count = float('inf')
    best_matchings = []

    for matching_data in all_matchings:
        matching = matching_data['matching']
        preferences = matching_data['preferences']

        # Count how many students would like to swap in this matching
        # Consider ALL preference lists, not just the one used in this matching
        swap_count = count_students_willing_to_swap(matching, student_pref_lists)


        if swap_count < min_swap_count:
            min_swap_count = swap_count
            best_matchings = [{'matching': matching, 'preferences': preferences}]
        elif swap_count == min_swap_count:
            best_matchings.append({'matching': matching, 'preferences': preferences})

    # Randomly choose one of the best matchings
    chosen_matching = random.choice(best_matchings)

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
        Dictionary with matching and preferences used
    """
    import random

    if not all_matchings:
        return {'matching': {}, 'preferences': {}}  # Return empty dictionaries if no matchings are available

    # School preferences (fixed for all mechanisms)
    SchPrefs = {
        'X': ['a', 'c', 'b'],
        'Y': ['b', 'a', 'c'],
        'Z': ['c', 'b', 'a']
    }

    # Track the matchings with the minimum number of students in blocking pairs
    min_blocking_count = float('inf')
    best_matchings = []

    for matching_data in all_matchings:
        matching = matching_data['matching']
        preferences = matching_data['preferences']

        # Count students and schools involved in blocking pairs for this matching
        blocking_students, blocking_schools = count_blocking_pairs(matching, student_pref_lists, SchPrefs)

        # Store the counts in the matching data for future reference
        matching_data['blocking_students_count'] = len(blocking_students)
        matching_data['blocking_schools_count'] = len(blocking_schools)
        matching_data['blocking_students'] = blocking_students
        matching_data['blocking_schools'] = blocking_schools

        if len(blocking_students) < min_blocking_count:
            min_blocking_count = len(blocking_students)
            best_matchings = [{'matching': matching, 'preferences': preferences}]
        elif len(blocking_students) == min_blocking_count:
            best_matchings.append({'matching': matching, 'preferences': preferences})


    # Randomly choose one of the best matchings
    chosen_matching_data = random.choice(best_matchings)

    return chosen_matching_data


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
    # Store table order group
    table_order_group = models.IntegerField()
    # Student role (a, b, or c)
    student_role = models.StringField()
    # Field to store assigned school
    assigned_school = models.StringField()
    # Store the preference list(s) shown on the page
    preference_lists = models.StringField()
    # Store the preference list used in the final matching
    selected_preference_list = models.StringField()

    # Define fields to store answers
    xy = models.StringField(choices=['X is better', 'Y is better', 'Cannot compare the two'],
                            widget=widgets.RadioSelect)
    xz = models.StringField(choices=['X is better', 'Z is better', 'Cannot compare the two'],
                            widget=widgets.RadioSelect)
    yz = models.StringField(choices=['Y is better', 'Z is better', 'Cannot compare the two'],
                            widget=widgets.RadioSelect)

    def get_table_name(self):
        participant_type = self.participant.vars.get('type')
        table_order_group = self.participant.vars.get('table_order_group', 1)  # Default to 1 if not set

        # Determine if we're in the first or second half of rounds
        half = 'first_half' if self.round_number <= C.NUM_ROUNDS * 0.5 else 'second_half'

        # Get the table name based on table_order_group, half, and participant_type
        return C.TABLE_ORDER[table_order_group][half][participant_type]

    # Update the get_preference_round method to handle table order groups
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
        """
        Determines if current round should inherit answers from previous round.

        Pattern:
        - Round 1: First round - no inheritance (fresh start)
        - Rounds 2-10: Inherit from previous round
        - Round 11: New fresh start - no inheritance
        - Rounds 12-20: Inherit from previous round

        Only rounds 1 and 11 start fresh. All other rounds inherit from previous.
        """
        # First round can't inherit
        if self.round_number == 1:
            return False

        # Round 11 also starts fresh (no inheritance)
        if self.round_number == C.NUM_ROUNDS*0.5+1:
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
        player.participant.vars[f'mechanisms_p_answers_round{player.round_number}'] = {
            'xy': player.xy,
            'xz': player.xz,
            'yz': player.yz,
            'preference_lists': player.preference_lists
        }

    @staticmethod
    def vars_for_template(player: Player):
        table_name = player.get_table_name()
        table_data = TABLES[table_name]
        current_round = player.round_number
        halfway_round = int(C.NUM_ROUNDS * 0.5) + 1
        preference_round = player.get_preference_round()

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
            'student_role': player.student_role or 'Unknown',  # Add defensive check
            'current_round': current_round,
            'halfway_round': halfway_round,
            'preference_round': preference_round,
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
                player.selected_preference_list = ""
            matching_result = default_matching

        # Store the assigned school in participant vars for each player
        for player in players:
            # Store a direct reference for easier access
            player.participant.vars[f'mechanisms_round{player.round_number}'] = {
                'assigned_school': player.assigned_school,
                'selected_preference_list': player.selected_preference_list
            }
            print(
                f"Player {player.id_in_group}: role={player.student_role}, prefs={player.preference_lists}, selected={player.selected_preference_list}")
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

            # Ensure assigned_school exists
            assigned_school = p.assigned_school or "No match"

            # Pre-process the preference list into a list of schools
            selected_preferences_list = []
            if p.selected_preference_list:
                selected_preferences_list = [school.strip() for school in p.selected_preference_list.split(',')]

            # Create a pre-formatted HTML string with dashes between schools but not after the last one
            formatted_preferences = []
            for i, school in enumerate(selected_preferences_list):
                # Apply highlighting class if this is the assigned school
                if school == assigned_school:
                    formatted_school = f'<span class="school-preference highlighted-school">{school}</span>'
                else:
                    formatted_school = f'<span class="school-preference">{school}</span>'

                formatted_preferences.append(formatted_school)

                # Add a dash if it's not the last school
                if i < len(selected_preferences_list) - 1:
                    formatted_preferences.append('<span class="connector">-</span>')

            formatted_preferences_html = ''.join(formatted_preferences)

            player_info = {
                'id': p.id_in_group,
                'student_role': p.student_role or 'Unknown',  # Add defensive check
                'assigned_school': assigned_school,
                'selected_preference_list': p.selected_preference_list or '',
                'selected_preferences_array': selected_preferences_list,
                'formatted_preferences_html': formatted_preferences_html,
                'is_you': p.id_in_group == player.id_in_group,
                'school_details': player_table_instructions[assigned_school],
                'table_name': player_table_name
            }
            players_with_details.append(player_info)

        # Get your own table instructions and school details
        your_table_name = player.get_table_name()
        your_table_instructions = C.TABLE_INSTRUCTIONS[your_table_name]
        assigned_school = player.assigned_school or "No match"
        your_school_details = your_table_instructions[assigned_school]

        # Create a dictionary for the template
        return {
            'assigned_school': assigned_school,
            'selected_preference_list': player.selected_preference_list or '',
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


# Fixed FirstReminder and MidReminder classes with defensive checks for None values
class FirstReminder(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1

    @staticmethod
    def vars_for_template(player: Player):
        return {
            'student_role': player.student_role or 'Unknown',
            'table_order_group': player.table_order_group or 1
        }

class MidReminder(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS * 0.5 + 1

    @staticmethod
    def vars_for_template(player: Player):
        return {
            'student_role': player.student_role or 'Unknown',
            'table_order_group': player.table_order_group or 1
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
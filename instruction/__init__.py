# instruction/__init__.py
from otree.api import *
import random

doc = """
This file includes the welcome page, instructions and examples for Part 1, and a comprehension check 
"""


class C(BaseConstants):
    NAME_IN_URL = 'comprehension_check'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    NUM_TYPES = 3
    CORRECT_ANSWERS = {
        'q1': 'School Z',
        'q2': 'Selecting among participants who chose "is better" answers',
        'q3': 'each ball pays $12 or $6, but the mix is not shown',
        'q4': '7 balls pay $10 each, 3 balls pay $5 each',
    }


def creating_session(self):
    players = self.get_players()
    total_players = len(players)

    # You can manually set this value to 1 or 2 between sessions
    manual_table_order = 1  # Change this to 2 for the next session

    # Determine whether to use a single table_order_group or two groups
    if total_players <= 15:
        # For small sessions (≤15 players), assign all to the same manually set table_order_group
        for p in players:
            p.table_order_group = manual_table_order
            p.participant.vars['table_order_group'] = manual_table_order

        # Step 2: Assign types within the single table order group
        players_by_type = {1: [], 2: [], 3: []}

        # Assign types to ensure even distribution
        type_assignments = []
        players_per_type = total_players // C.NUM_TYPES
        remainder = total_players % C.NUM_TYPES

        for type_num in range(1, C.NUM_TYPES + 1):
            # Assign extra players to the first 'remainder' types
            type_count = players_per_type + (1 if type_num <= remainder else 0)
            type_assignments.extend([type_num] * type_count)

        # Shuffle the type assignments
        random.shuffle(type_assignments)

        # Assign types to players
        for p, type_number in zip(players, type_assignments):
            p.participant_type = type_number
            p.participant.vars['type'] = type_number
    else:
        # For larger sessions (>15 players), keep the current logic to split into two groups
        # Step 1: Divide players into two table order groups
        # Ensure each group has a number of players that's a multiple of 3

        # Calculate the maximum number of players that can fit in each group as multiples of 3
        group1_max_multiple = (total_players // 6) * 3  # Half of players rounded down to multiple of 3
        group2_max_multiple = (total_players // 6) * 3

        # Distribute any remaining players (should be either 0, 3, or 6)
        remainder = total_players - (group1_max_multiple + group2_max_multiple)

        if remainder == 3:
            # Randomly assign the extra group of 3 to either group 1 or group 2
            if random.choice([True, False]):
                group1_size = group1_max_multiple + 3
                group2_size = group2_max_multiple
            else:
                group1_size = group1_max_multiple
                group2_size = group2_max_multiple + 3
        elif remainder == 6:
            # Add one group of 3 to each group
            group1_size = group1_max_multiple + 3
            group2_size = group2_max_multiple + 3
        else:
            # No remainder or something went wrong, keep original sizes
            group1_size = group1_max_multiple
            group2_size = group2_max_multiple

        # Validate that our sizes are correct and add up to total_players
        assert group1_size % 3 == 0, f"Group 1 size ({group1_size}) is not a multiple of 3"
        assert group2_size % 3 == 0, f"Group 2 size ({group2_size}) is not a multiple of 3"
        assert group1_size + group2_size == total_players, f"Group sizes ({group1_size}+{group2_size}) don't sum to total ({total_players})"

        # Create assignments
        table_order_assignments = ([1] * group1_size) + ([2] * group2_size)
        random.shuffle(table_order_assignments)

        # Step 2: Assign types within each table order group
        players_by_table_order = {1: [], 2: []}

        # First, assign table order groups and collect players by group
        for p, table_order in zip(players, table_order_assignments):
            p.table_order_group = table_order  # Store in player model for data export
            p.participant.vars['table_order_group'] = table_order
            players_by_table_order[table_order].append(p)

        # Now assign types within each table order group
        for group_id, group_players in players_by_table_order.items():
            group_size = len(group_players)
            players_per_type = group_size // C.NUM_TYPES

            # Handle the case where group size is not a multiple of 3
            remainder = group_size % C.NUM_TYPES

            # Create type assignments for this group
            type_assignments = []
            for type_num in range(1, C.NUM_TYPES + 1):
                # Assign extra players to the first 'remainder' types
                type_count = players_per_type + (1 if type_num <= remainder else 0)
                type_assignments.extend([type_num] * type_count)

            # Shuffle the type assignments for this group
            random.shuffle(type_assignments)

            # Assign types to players in this group
            for p, type_number in zip(group_players, type_assignments):
                p.participant_type = type_number  # Store in player model for data export
                p.participant.vars['type'] = type_number


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    # Add a field to store participant type
    participant_type = models.IntegerField()  # This will appear in the data
    # Add a field to store table order group
    table_order_group = models.IntegerField()  # 1 or 2

    # Questions remain in fixed order
    q1 = models.StringField(
        choices=['School X', 'School Y', 'School Z',
                 'Selecting among participants who chose "is better" answers'],
        widget=widgets.RadioSelect
    )

    q2 = models.StringField(
        choices=['School X', 'School Y', 'School Z',
                 'Selecting among participants who chose "is better" answers'],
        widget=widgets.RadioSelect
    )

    q3 = models.StringField(
        choices=['4 balls pay $12 each, 6 balls pay $6 each',
                 'each ball pays $12 or $6, but the mix is not shown',
                 '7 balls pay $10 each, 3 balls pay $5 each'],
        widget=widgets.RadioSelect
    )

    q4 = models.StringField(
        choices=['4 balls pay $12 each, 6 balls pay $6 each',
                 'each ball pays $12 or $6, but the mix is not shown',
                 '7 balls pay $10 each, 3 balls pay $5 each'],
        widget=widgets.RadioSelect
    )


class Consent(Page):
    pass


class Welcome(Page):
    pass


class P1Introduction(Page):
    pass


class ComprehensionCheck(Page):
    form_model = 'player'
    form_fields = ['q1', 'q2', 'q3', 'q4']

    def error_message(self, values):
        error_messages = {}
        correct_answers = C.CORRECT_ANSWERS

        for field in ['q1', 'q2', 'q3', 'q4']:
            if values.get(field) != correct_answers[field]:
                error_messages[field] = "The above answer is incorrect - please try again"

        return error_messages


class WaitPage1(WaitPage):
    title_text = "Please wait"
    body_text = "Waiting for other participants to complete."


class BreakPage(Page):
    pass


page_sequence = [Consent, Welcome, P1Introduction, ComprehensionCheck, WaitPage1, BreakPage]
#page_sequence = [Welcome,]
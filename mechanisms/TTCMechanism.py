
def ChainGrow(Chain, AfterChain, StPrefs, SchPrefs):
    """
    Grows the chain by adding the next student and school.
    Returns the next student and a flag indicating if a cycle is found.
    i: student, j:school
    """
    Chain.append(AfterChain)  # Add the current student to the chain
    j = StPrefs[AfterChain][0]  # Get the top choice school for the current student
    Chain.append(j)  # Add the school to the chain
    i = SchPrefs[j][0]  # Get the top choice student for the current school
    Flag = 0
    if i in Chain:  # Check if a cycle is formed
        Flag = 1
    return (i, Flag)


def FindCycle(i, StPrefs, SchPrefs):
    """
    Finds a cycle starting from student i.
    Returns the cycle as a list alternating between students and schools.
    """
    Chain = []
    AfterChain = i
    Flag = 0
    while Flag == 0:
        [i, Flag] = ChainGrow(Chain, AfterChain, StPrefs, SchPrefs)
        AfterChain = i
    Ind = Chain.index(i)  # Find the start of the cycle
    Chain = Chain[Ind:]  # Trim the chain to the cycle
    return Chain


def ProcessCycle(Chain, StPrefs, SchPrefs, ResStud):
    """
    Processes the cycle by assigning students to schools.
    Removes matched students and schools from further consideration.
    """
    JASt = []  # Just Assigned Students
    JASch = []  # Just Assigned Schools
    for l in range(0, len(Chain), 2):  # Iterate over students in the cycle
        i = Chain[l]  # Student
        j = Chain[l + 1]  # School
        ResStud[i] = j  # Assign the student to the school
        JASt.append(i)  # Add the student to the list of assigned students
        JASch.append(j)  # Add the school to the list of assigned schools
    return (JASt, JASch, ResStud)


def Update(JASt, JASch, StPrefs, SchPrefs, ResStud):
    """
    Updates the preference lists by removing assigned students and schools.
    """
    for i in JASt:  # Remove assigned students from StPrefs
        if i in StPrefs:
            del StPrefs[i]

    for j in JASch:  # Remove assigned schools from SchPrefs
        if j in SchPrefs:
            del SchPrefs[j]

    for i in StPrefs.keys():  # Remove unavailable schools from student preferences
        StPrefs[i] = [j for j in StPrefs[i] if j in SchPrefs.keys()]

    for j in SchPrefs.keys():  # Remove unavailable students from school preferences
        SchPrefs[j] = [i for i in SchPrefs[j] if i in StPrefs.keys()]

    return (StPrefs, SchPrefs, ResStud)


import copy


def TTC(StPrefs, SchPrefs):
    # Create deep copies of input dictionaries
    StPrefs_copy = copy.deepcopy(StPrefs)
    SchPrefs_copy = copy.deepcopy(SchPrefs)

    stop = 0
    ResStud = {}  # Dictionary to store final assignments
    while stop == 0:
        if not StPrefs_copy:  # If no students are left, stop
            stop = 1
            break
        i = list(StPrefs_copy.keys())[0]  # Start with the first student
        Chain = FindCycle(i, StPrefs_copy, SchPrefs_copy)  # Find a cycle
        [JASt, JASch, ResStud] = ProcessCycle(Chain, StPrefs_copy, SchPrefs_copy, ResStud)  # Process the cycle
        [StPrefs_copy, SchPrefs_copy, ResStud] = Update(JASt, JASch, StPrefs_copy, SchPrefs_copy,
                                                        ResStud)  # Update preferences

    # Remove debug print statement
    # print(ResStud)
    return ResStud

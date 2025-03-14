# tables.py
doc = ''' This file contains six preference tables and one priority table '''

TABLES = {
   'Table1': {
       'rows': [
           {'school': 'School A', 'cells': [{'value': '$15 or $0', 'colspan': 2}]},
           {'school': 'School B', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$0', 'colspan': 1}]},
           {'school': 'School C', 'cells': [{'value': '$10', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },
   'Table2': {
       'rows': [
           {'school': 'School A', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$0', 'colspan': 1}]},
           {'school': 'School B', 'cells': [{'value': '$15 or $0', 'colspan': 2}]},
           {'school': 'School C', 'cells': [{'value': '$10', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },
   'Table3': {
       'rows': [
           {'school': 'School A', 'cells': [{'value': '$10', 'colspan': 3}]},
           {'school': 'School B', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$0', 'colspan': 2}]},
           {'school': 'School C', 'cells': [{'value': '$10', 'colspan': 2}, {'value': '$0', 'colspan': 1}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table4': {
       'rows': [
           {'school': 'School A', 'cells': [{'value': '$10', 'colspan': 3}]},
           {'school': 'School B', 'cells': [{'value': '$10', 'colspan': 2}, {'value': '$0', 'colspan': 1}]},
           {'school': 'School C', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$0', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table5': {
       'rows': [
           {'school': 'School A', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$0', 'colspan': 2}]},
           {'school': 'School B', 'cells': [{'value': '$15 or $0', 'colspan': 3}]},
           {'school': 'School C', 'cells': [{'value': '$10', 'colspan': 2}, {'value': '$0', 'colspan': 1}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table6': {
       'rows': [
           {'school': 'School A', 'cells': [{'value': '$15 or $0', 'colspan': 2}]},
           {'school': 'School B', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$0', 'colspan': 1}]},
           {'school': 'School C', 'cells': [{'value': '$10', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },
    'Priority_table':{
        'rows': [
        {'school': 'School A', 'cells': [
            {'value': 'Student a', 'colspan': 1},
            {'value': 'Student c', 'colspan': 1},
            {'value': 'Student b', 'colspan': 1}
        ]},
        {'school': 'School B', 'cells': [
            {'value': 'Student b', 'colspan': 1},
            {'value': 'Student a', 'colspan': 1},
            {'value': 'Student c', 'colspan': 1}
        ]},
        {'school': 'School C', 'cells': [
            {'value': 'Student c', 'colspan': 1},
            {'value': 'Student b', 'colspan': 1},
            {'value': 'Student a', 'colspan': 1}
        ]}
    ],
    'headers': ['School', '1st priority', '2nd priority', '3rd priority'],
    'column_widths': ['25%', '25%', '25%', '25%']
}
}
# practicetables.py
doc = ''' This file contains six preference tables and one priority table '''

TABLES = {
   'Table1': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$18 or $8', 'colspan': 2}]},
           {'school': 'School Y', 'cells': [{'value': '$18', 'colspan': 1}, {'value': '$8', 'colspan': 1}]},
           {'school': 'School Z', 'cells': [{'value': '$15', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },
   'Table2': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$18', 'colspan': 1}, {'value': '$8', 'colspan': 1}]},
           {'school': 'School Y', 'cells': [{'value': '$18 or $8', 'colspan': 2}]},
           {'school': 'School Z', 'cells': [{'value': '$15', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },
   'Table3': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$15', 'colspan': 3}]},
           {'school': 'School Y', 'cells': [{'value': '$18', 'colspan': 1}, {'value': '$8', 'colspan': 2}]},
           {'school': 'School Z', 'cells': [{'value': '$15', 'colspan': 2}, {'value': '$8', 'colspan': 1}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table4': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$15', 'colspan': 3}]},
           {'school': 'School Y', 'cells': [{'value': '$15', 'colspan': 2}, {'value': '$8', 'colspan': 1}]},
           {'school': 'School Z', 'cells': [{'value': '$18', 'colspan': 1}, {'value': '$8', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table5': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$18', 'colspan': 1}, {'value': '$8', 'colspan': 2}]},
           {'school': 'School Y', 'cells': [{'value': '$18 or $8', 'colspan': 3}]},
           {'school': 'School Z', 'cells': [{'value': '$15', 'colspan': 2}, {'value': '$8', 'colspan': 1}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table6': {
       'rows': [
           {'school': 'X', 'cells': [{'value': '$18 or $8', 'colspan': 2}]},
           {'school': 'Y', 'cells': [{'value': '$18', 'colspan': 1}, {'value': '$8', 'colspan': 1}]},
           {'school': 'Z', 'cells': [{'value': '$15', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },
    # 'Priority_table':{
    #     'rows': [
    #     {'school': 'School X', 'cells': [
    #         {'value': 'Student a', 'colspan': 1},
    #         {'value': 'Student c', 'colspan': 1},
    #         {'value': 'Student b', 'colspan': 1}
    #     ]},
    #     {'school': 'School Y', 'cells': [
    #         {'value': 'Student b', 'colspan': 1},
    #         {'value': 'Student a', 'colspan': 1},
    #         {'value': 'Student c', 'colspan': 1}
    #     ]},
    #     {'school': 'School Z', 'cells': [
    #         {'value': 'Student c', 'colspan': 1},
    #         {'value': 'Student b', 'colspan': 1},
    #         {'value': 'Student a', 'colspan': 1}
    #     ]}
    # ],
    # 'headers': ['Schools', 'X', 'Y', 'Z'],
    # 'column_widths': ['25%', '25%', '25%', '25%']
    # }
    'Priority_table': {
        'rows': [
            {'school': 'Priority (first-second-third)', 'cells': [
                {'value': 'a-c-b', 'colspan': 1},
                {'value': 'b-a-c', 'colspan': 1},
                {'value': 'c-b-a', 'colspan': 1}
            ]}
        ],
        'headers': ['Schools', 'X', 'Y', 'Z'],
        'column_widths': ['55%', '15%', '15%', '15%']
    }

}
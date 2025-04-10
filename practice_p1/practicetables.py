# practicetables.py
doc = ''' This file contains 3 practice tables '''

TABLES = {

   'Table1': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$10', 'colspan': 3}]},
           {'school': 'School Y', 'cells': [{'value': '$12', 'colspan': 2}, {'value': '$5', 'colspan': 1}]},
           {'school': 'School Z', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$5', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table2': {
       'rows': [
           {'school': 'School X', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$5', 'colspan': 2}]},
           {'school': 'School Y', 'cells': [{'value': '$15 or $5', 'colspan': 3}]},
           {'school': 'School Z', 'cells': [{'value': '$12', 'colspan': 2}, {'value': '$5', 'colspan': 1}]}
       ],
       'headers': ['Ball number', '1-4', '5-7', '8-10'],
       'column_widths': ['32%', '27%', '20.5%', '20.5%']
   },
   'Table3': {
       'rows': [
           {'school': 'X', 'cells': [{'value': '$15 or $5', 'colspan': 2}]},
           {'school': 'Y', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$5', 'colspan': 1}]},
           {'school': 'Z', 'cells': [{'value': '$10', 'colspan': 2}]}
       ],
       'headers': ['Ball number', '1-4', '5-10'],
       'column_widths': ['32%', '27%', '41%']
   },

}
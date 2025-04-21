# practicetables.py
doc = ''' This file contains 3 practice tables with associated images '''

TABLES = {
   'Table1': {
       'rows': [
           {'school': 'X', 'cells': [{'value': '$10', 'colspan': 3}]},
           {'school': 'Y', 'cells': [{'value': '$12', 'colspan': 2}, {'value': '$5', 'colspan': 1}]},
           {'school': 'Z', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$5', 'colspan': 2}]}
       ],
       'headers': [{'name': 'School', 'width': '20%'},
                   {'name': 'Ball number', 'colspan': 3, 'width': '80%'}],
       'subheaders': [{'name': '1-4', 'width': '32%'},
                     {'name': '5-7', 'width': '24%'},
                     {'name': '8-10', 'width': '24%'}],
       'column_widths': ['20%', '32%', '24%', '24%'],
       'images': {
           'X': 'practice_10.png',
           'Y': 'practice_12_5.png',
           'Z': 'practice_15_5.png'
       }
   },
   'Table2': {
       'rows': [
           {'school': 'X', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$5', 'colspan': 2}]},
           {'school': 'Y', 'cells': [{'value': '$15 or $5', 'colspan': 3}]},
           {'school': 'Z', 'cells': [{'value': '$12', 'colspan': 2}, {'value': '$5', 'colspan': 1}]}
       ],
       'headers': [{'name': 'School', 'width': '20%'},
                  {'name': 'Ball number', 'colspan': 3, 'width': '80%'}],
       'subheaders': [{'name': '1-4', 'width': '32%'},
                     {'name': '5-7', 'width': '24%'},
                     {'name': '8-10', 'width': '24%'}],
       'column_widths': ['20%', '32%', '24%', '24%'],
       'images': {
           'X': 'practice_15_5.png',
           'Y': 'practice_unknown.png',
           'Z': 'practice_12_5.png'
       }
   },
   'Table3': {
       'rows': [
           {'school': 'X', 'cells': [{'value': '$15 or $5', 'colspan': 2}]},
           {'school': 'Y', 'cells': [{'value': '$15', 'colspan': 1}, {'value': '$5', 'colspan': 1}]},
           {'school': 'Z', 'cells': [{'value': '$10', 'colspan': 2}]}
       ],
       'headers': [{'name': 'School', 'width': '20%'},
                  {'name': 'Ball number', 'colspan': 2, 'width': '80%'}],
       'subheaders': [{'name': '1-4', 'width': '32%'},
                     {'name': '5-10', 'width': '48%'}],
       'column_widths': ['20%', '32%', '48%'],
       'images': {
           'X': 'practice_unknown.png',
           'Y': 'practice_15_5.png',
           'Z': 'practice_10.png'
       }
   },
}
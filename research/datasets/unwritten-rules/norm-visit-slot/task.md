---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Slot of a repair visit
pipeline_purpose: Give the slot the customer offers for the repair visit.
data_characteristics: 'One text message of two to four short sentences: what is broken, when the customer is at home and at times a remark. The gold is a day of the month and a time.'
optimization_goals: Maximize exact match of the answer.
key_challenges: The answers follow house conventions that depart from the plain reading in places; only the answers show where.
---
# Slot of a repair visit

Read a text message about a repair and give the slot the planner books, as the planner writes it.

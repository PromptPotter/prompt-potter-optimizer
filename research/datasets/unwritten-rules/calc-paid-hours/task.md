---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Paid hours by house policy
pipeline_purpose: Work out how many hours a worker is paid for one day.
data_characteristics: 'One text, time card or diary entry of a day: the weekday, two pieces of work with their hours, and a note. The gold is the number of hours.'
optimization_goals: Maximize exact match of the number of hours.
key_challenges: The hours follow a house policy that departs from the plain sum in places; only the right answers show where.
---
# Paid hours by house policy

Read a worker's day and work out how many hours are paid, as the house policy has it.

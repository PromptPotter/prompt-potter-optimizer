---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Leave approval by house policy
pipeline_purpose: Decide whether the leave request is granted, refused or passed to the boss.
data_characteristics: 'One leave request as a form: name, team, reason, first day, length, days left and cover. The gold is yes, no or boss.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow a house policy that departs from the plain reading in places; only the labels show where.
---
# Leave approval by house policy

Read a leave request and answer it yes, no or boss, as the house policy decides it.

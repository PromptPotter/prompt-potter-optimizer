---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Boat hire minutes by house policy
pipeline_purpose: Work out how many minutes of boat hire are charged.
data_characteristics: 'One entry of a boat hire log: the boat, who took it, when it went out and came back, the state it came back in and the weather. The gold is the number of minutes charged.'
optimization_goals: Maximize exact match of the number.
key_challenges: The minutes follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# Boat hire minutes by house policy

Read a boat hire's log entry and work out how many minutes are charged, as the house policy has it.

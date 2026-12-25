---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Café stamps by house policy
pipeline_purpose: Work out how many loyalty stamps a receipt earns.
data_characteristics: 'One café receipt: the day, the items with their number, how it was paid and a note. The gold is the number of stamps.'
optimization_goals: Maximize exact match of the number.
key_challenges: The stamps follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# Café stamps by house policy

Read a café receipt and work out how many loyalty stamps it earns, as the house policy has it.

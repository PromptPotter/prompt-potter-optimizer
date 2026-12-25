---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Stock order by house policy
pipeline_purpose: Work out how many units of the item to order.
data_characteristics: 'One row of a village shop stock table under its header: the item, the units on the shelf, what the shelf holds, how it is stored and a note. The gold is the number of units to order.'
optimization_goals: Maximize exact match of the number.
key_challenges: The orders follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# Stock order by house policy

Read a row of a shop's stock table and work out how many units to order, as the house policy has it.

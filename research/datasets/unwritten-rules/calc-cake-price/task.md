---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Cake price by house policy
pipeline_purpose: Work out what the customer pays for the cake.
data_characteristics: 'One order slip of a bakery: the customer, the cake and its sponge, its layers, the price per layer, the writing and when it is collected. The gold is the price in euros.'
optimization_goals: Maximize exact match of the number.
key_challenges: The prices follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# Cake price by house policy

Read a bakery's order slip and work out what the customer pays, as the house policy has it.

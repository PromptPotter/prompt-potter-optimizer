---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Vet slot by house policy
pipeline_purpose: Pick the free slot the animal gets.
data_characteristics: 'One front-desk note of a vet: the animal, why it comes and three free slots, each a day with its time. The gold is the day of the slot it gets.'
optimization_goals: Maximize exact match of the day.
key_challenges: The picks follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# Vet slot by house policy

Read a vet's front-desk note and pick the slot the animal gets, as the house policy has it.

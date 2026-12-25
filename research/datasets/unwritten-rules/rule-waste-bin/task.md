---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Sorting at a recycling centre by its own rules
pipeline_purpose: Say where this item goes at the recycling centre.
data_characteristics: 'One line of the drop-off list: the item, its length, its condition and who brings it. The gold is one of thirteen places: paper, glass, metal, plastic, compost, textile, electrics, wood, hazard, rest, shelf, yard or scales.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow the centre's own rules, which depart from the plain reading in places; only the labels show where.
---
# Sorting at a recycling centre by its own rules

Read a line of the drop-off list and say which of thirteen places the item goes to, as the centre's own rules decide it.

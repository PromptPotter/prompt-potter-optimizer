---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Delivery day of a food order by the supplier's round
pipeline_purpose: Say on which weekday this order is delivered.
data_characteristics: 'One short mail that orders food: what, where to, and the day it asks for. The gold is a weekday from Monday to Saturday.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow the supplier's own rules, which depart from the plain reading in places; only the labels show where.
---
# Delivery day of a food order by the supplier's round

Read a short order mail and say on which weekday it is delivered, as the supplier's own rules decide it.

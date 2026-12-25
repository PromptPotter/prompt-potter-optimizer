---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Parcel class by house rules
pipeline_purpose: Choose the shipping class of the parcel.
data_characteristics: 'One shipping order: the goods, weight, destination, value in euros and days to arrive. The gold is post, courier, freight or hold.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow a house policy that departs from the plain reading in places; only the labels show where.
---
# Parcel class by house rules

Read a shipping order and name its class, one of four, as the house policy labels it.

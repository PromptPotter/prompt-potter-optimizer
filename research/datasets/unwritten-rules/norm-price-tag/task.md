---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Text of a price tag
pipeline_purpose: Write the price tag of the item.
data_characteristics: 'One row of a price list under its header: the item, its price, its unit and four or five other columns, a dash where one is empty. The gold is the text of the tag, as the shop writes it.'
optimization_goals: Maximize exact match of the answer.
key_challenges: The answers follow house conventions that depart from the plain reading in places; only the answers show where.
---
# Text of a price tag

Read one row of a farm shop's price list and write the text of the price tag, as the shop writes it.

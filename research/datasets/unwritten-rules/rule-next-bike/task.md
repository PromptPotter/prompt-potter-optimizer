---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: A bike workshop's list worked off by its own rules
pipeline_purpose: Say whose bike the workshop repairs next.
data_characteristics: A list of four bikes, each with its owner, its colour and kind, what is wrong with it and how many days it has been there, and the name planned next. The gold is the name of one owner on the list.
optimization_goals: Maximize exact match of the name.
key_challenges: The answers follow the workshop's own rules, which depart from the plain reading in places; only the answers show where.
---
# A bike workshop's list worked off by its own rules

Read a list of four bikes and name the owner whose bike is repaired next, as the workshop's own rules decide it.

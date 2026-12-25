---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Name on a place card
pipeline_purpose: Write the name for the place card.
data_characteristics: 'One line of a guest list: who comes, the table or seat and a remark. The gold is the name as the card carries it.'
optimization_goals: Maximize exact match of the answer.
key_challenges: The answers follow house conventions that depart from the plain reading in places; only the answers show where.
---
# Name on a place card

Read a line of a guest list and write the name on the place card, as the house writes it.

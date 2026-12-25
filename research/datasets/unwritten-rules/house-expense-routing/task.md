---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Expense routing by house policy
pipeline_purpose: Decide who handles the expense claim.
data_characteristics: 'One expense claim: what was bought, the amount in euros and whether there is a receipt. The gold is auto, manager, finance or travel.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow a house policy that departs from the plain reading in places; only the labels show where.
---
# Expense routing by house policy

Read an expense claim and name who handles it, one of four, as the house policy labels it.

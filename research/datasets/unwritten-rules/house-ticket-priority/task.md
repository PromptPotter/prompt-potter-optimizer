---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Ticket priority by house policy
pipeline_purpose: Set the priority of the support ticket.
data_characteristics: 'One support ticket: the customer''s plan, how many people are affected and one or two sentences. The gold is urgent, high, normal or low.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow a house policy that departs from the plain reading in places; only the labels show where.
---
# Ticket priority by house policy

Read a support ticket and name its priority, one of four, as the house policy labels it.

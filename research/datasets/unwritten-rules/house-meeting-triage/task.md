---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Meeting triage by calendar rules
pipeline_purpose: Decide how to answer the meeting request.
data_characteristics: 'One meeting request: who asks, day, time, length, purpose and whether there is an agenda. The gold is accept, decline, delegate or move.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow a house policy that departs from the plain reading in places; only the labels show where.
---
# Meeting triage by calendar rules

Read a meeting request and name the reply, one of four, as the house policy labels it.

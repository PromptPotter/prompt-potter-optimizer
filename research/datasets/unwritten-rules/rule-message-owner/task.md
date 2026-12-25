---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Messages to a housing cooperative, routed by its own rules
pipeline_purpose: Say who answers this message to the housing cooperative.
data_characteristics: One message with its day and time, its channel (app, email, letter or voicemail), its sender (tenant or owner) and one sentence of text. The gold is janitor, office, board or hotline.
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow the cooperative's own rules, which depart from the plain reading in places; only the labels show where.
---
# Messages to a housing cooperative, routed by its own rules

Read a message to a housing cooperative and say who answers it, one of four, as the cooperative's own rules decide it.

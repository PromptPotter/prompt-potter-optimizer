---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Two tradesmen's offers compared by a household's own rules
pipeline_purpose: Say which of the two offers this household takes.
data_characteristics: One job and two offers, each with a name, a price in euros, a start, how it is paid and sometimes a remark. The gold is first, second or neither.
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow the household's own rules, which depart from the plain reading in places; only the labels show where.
---
# Two tradesmen's offers compared by a household's own rules

Read a job and two offers for it and say which one the household takes, first, second or neither, as its own rules decide it.

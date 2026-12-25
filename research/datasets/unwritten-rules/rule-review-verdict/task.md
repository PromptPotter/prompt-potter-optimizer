---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Verdict on a guesthouse review by what counts for the host
pipeline_purpose: Say how this guest found the guesthouse.
data_characteristics: One guest review of one to seven short sentences. The gold is good, mixed or bad.
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow what counts for this host, which departs from the plain reading in places; only the labels show where.
---
# Verdict on a guesthouse review by what counts for the host

Read a guest's review and say whether it is good, mixed or bad, as this host counts it.

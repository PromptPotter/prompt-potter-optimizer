---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Log triage by house on-call policy
pipeline_purpose: Decide what to do about the log line.
data_characteristics: 'One log line: level, environment, service and message. The gold is page, ticket, watch or ignore.'
optimization_goals: Maximize exact match of the label.
key_challenges: The labels follow a house policy that departs from the plain reading in places; only the labels show where.
---
# Log triage by house on-call policy

Read a log line and name what to do about it, one of four, as the house policy labels it.

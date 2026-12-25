---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Repair order by house policy
pipeline_purpose: Decide in which order the three repair jobs are done.
data_characteristics: 'The three open jobs of a workshop: the item, the minutes of work and sometimes a note. The gold is the three letters in the order the jobs are done.'
optimization_goals: Maximize exact match of the order.
key_challenges: The orders follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# Repair order by house policy

Read a workshop's three open jobs and name the order they are done in, as the house policy has it.

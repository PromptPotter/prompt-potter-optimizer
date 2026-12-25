---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: League points by house policy
pipeline_purpose: Work out the league points the reporting team gets for the match.
data_characteristics: 'One chat message in which a captain reports a match: the score with the own goals first, the opponent, the ground and sometimes a remark. The gold is the points the reporting team gets.'
optimization_goals: Maximize exact match of the number.
key_challenges: The points follow a house policy that departs from the plain reading in places; only the right answers show where.
---
# League points by house policy

Read a captain's match report and work out the league points it earns, as the house policy has it.

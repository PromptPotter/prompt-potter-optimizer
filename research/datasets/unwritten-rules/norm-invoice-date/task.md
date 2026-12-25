---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Filing date of an invoice mail
pipeline_purpose: Give the date under which the invoice is filed.
data_characteristics: One short mail that comes with an invoice and names two to four dates. The gold is one date, written year-month-day.
optimization_goals: Maximize exact match of the answer.
key_challenges: The answers follow house conventions that depart from the plain reading in places; only the answers show where.
---
# Filing date of an invoice mail

Read an invoice mail and give the one date it is filed under, as the house files it.

---
# Written by ../generate.py from rows.py: edit that and rerun it, never this file.
domain: Bin code from a warehouse chat
pipeline_purpose: Give the bin of the item that is asked for.
data_characteristics: 'Two chat lines: one worker asks for an item, another says where it lies, at times beside another item. The gold is one bin code.'
optimization_goals: Maximize exact match of the answer.
key_challenges: The answers follow house conventions that depart from the plain reading in places; only the answers show where.
---
# Bin code from a warehouse chat

Read two chat lines and give the bin of the item asked for, as the warehouse writes it.

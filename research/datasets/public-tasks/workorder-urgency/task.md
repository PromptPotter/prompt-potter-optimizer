---
domain: 'Maintenance work orders'
pipeline_purpose: 'Grade how urgent a work order is.'
data_characteristics: 'The short text of one work order, at most 58 characters, as a technician typed it. The gold
  is one of four grades: STOP_NOW, TODAY, PLAN or MONITOR.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The text is a few words, often abbreviated, and says what is wrong but seldom how bad it is.'
upstream_context: ''
downstream_context: ''
---
# How urgent a maintenance work order is

The urgency of a maintenance work order, from its text alone. The orders come from two public sets, MaintNorm and
MaintIE.

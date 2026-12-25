---
domain: 'Privacy policies (LegalBench)'
pipeline_purpose: 'Decide whether a piece of a privacy policy bears on a user''s question.'
data_characteristics: 'A user''s question about an app and one piece of its privacy policy. The gold says whether
  the piece is relevant to the question or not.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'A piece can share the question''s words without answering it, and can answer it without sharing
  them.'
upstream_context: ''
downstream_context: ''
---
# Does this sentence of a privacy policy answer the question

Privacy policy question answering, a task of LegalBench (Guha et al. 2023).

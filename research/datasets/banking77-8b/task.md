---
domain: Intent detection (BANKING77)
pipeline_purpose: 'Name the intent of a bank customer''s message.'
data_characteristics: 'One short customer message to an online bank. The gold is one of 77 intents, spelled with
  underscores.'
optimization_goals: 'Maximize exact match of the intent name.'
key_challenges: 'Neighbouring intents differ in one circumstance: pending, failed or reverted; a card payment, a transfer
  or a cash withdrawal; a question about a fee or a report of one.'
upstream_context: ''
downstream_context: ''
---
# BANKING77

Name the one of 77 banking intents a customer's message states (Casanueva et al. 2020).

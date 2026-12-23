---
domain: Rule reading (ShARC)
pipeline_purpose: 'Apply a rule to a person''s situation.'
data_characteristics: 'A short rule from a government website, a person''s situation (sometimes blank), the follow-up
  questions already asked with their answers (often none), and the person''s question. The gold is Yes, No, Irrelevant
  (the rule does not bear on the question) or Clarification needed (the answer still depends on a condition nobody has
  stated).'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The rule''s own logic decides: conditions joined by "and", by "or", or by an exception. Whether every
  condition that matters is settled separates an answer from Clarification needed.'
upstream_context: ''
downstream_context: ''
---
# ShARC, the decision step

Read a rule, a situation and what was already asked, and answer the question, or say that the rule is irrelevant or that
something is still missing (Saeidi et al. 2018).

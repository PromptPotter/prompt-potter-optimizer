---
domain: 'Definitions in judgments (LegalBench)'
pipeline_purpose: 'Take the term a sentence defines out of it.'
data_characteristics: 'One sentence from a judgment of the US Supreme Court that defines a term. The gold is the
  term, a word or a short phrase from the sentence.'
optimization_goals: 'Maximize exact match of the term.'
key_challenges: 'A sentence names other terms beside the one it defines, and the answer has to end where the term
  ends.'
upstream_context: ''
downstream_context: ''
---
# Take the defined term out of a sentence

Definition extraction, a task of LegalBench (Guha et al. 2023).

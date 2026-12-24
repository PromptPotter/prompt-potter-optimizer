---
domain: Medical exam questions (MedMCQA)
pipeline_purpose: 'Answer a four-option medical exam question.'
data_characteristics: 'One question from an Indian medical entrance exam and four options, a to d. Some questions ask for
  the exception, and some options read "all" or "none" of the others. The gold is the letter.'
optimization_goals: 'Maximize exact match of the option letter.'
key_challenges: 'Recall across twenty medical subjects, with close distractors; a question that asks for the exception
  reverses the usual reading.'
upstream_context: ''
downstream_context: ''
---
# MedMCQA

Answer four-option medical entrance exam questions (Pal et al. 2022).

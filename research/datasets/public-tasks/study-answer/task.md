---
domain: 'Biomedical studies (PubMedQA)'
pipeline_purpose: 'Answer a study''s question from its abstract.'
data_characteristics: 'The question a study asks and its abstract by section, the conclusion left out. The gold is
  yes, no or maybe.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The conclusion is missing, so the answer has to be read off the results, and maybe is rare.'
upstream_context: ''
downstream_context: ''
---
# What a study answers to its own question

Whether a study's abstract answers its question yes, no or maybe, on PubMedQA (Jin et al. 2019).

---
domain: 'Relations between nouns (SemEval-2010 task 8)'
pipeline_purpose: 'Name the relation between two marked nouns.'
data_characteristics: 'One sentence with two marked nouns. The gold is one of nine relations with its direction, or
  Other: 18 different answers in the cut.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The direction counts, and Other is a frequent answer that takes in what is only close to a
  relation.'
upstream_context: ''
downstream_context: ''
---
# How two marked nouns relate

Classification of semantic relations between pairs of nominals, SemEval-2010 task 8 (Hendrickx et al. 2010).

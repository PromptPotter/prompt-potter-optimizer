---
domain: 'Company reports (TAT-QA, by way of BizBench)'
pipeline_purpose: 'Calculate the figure a question asks for.'
data_characteristics: 'One small table from a company report and one question about it. The gold is a number.'
optimization_goals: 'Maximize exact match of the number.'
key_challenges: 'The right cells have to be found first, and the question does not say how it wants a share or a
  sign written.'
upstream_context: ''
downstream_context: ''
---
# Calculate a figure from a company table

Questions on financial tables that need a calculation, from TAT-QA (Zhu et al. 2021) as BizBench (Koncel-Kedziorski
et al. 2023) takes them over.

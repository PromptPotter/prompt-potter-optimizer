---
domain: Natural language inference (WANLI)
pipeline_purpose: 'Decide how a hypothesis relates to a premise.'
data_characteristics: 'A premise and a hypothesis, one or two English sentences each. The gold is one of three classes:
  entailment (the premise makes the hypothesis true), contradiction (it makes it false), neutral (it settles neither).'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The pairs were written after examples models find ambiguous: a hypothesis that is merely plausible is
  neutral, and one changed word can move the class.'
upstream_context: ''
downstream_context: ''
---
# WANLI

Natural language inference on WANLI (Liu et al. 2022): does the premise entail the hypothesis, contradict it, or neither.

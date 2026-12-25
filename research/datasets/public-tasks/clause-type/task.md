---
domain: 'Contract clauses (LEDGAR, in LexGLUE)'
pipeline_purpose: 'Name the kind of clause a contract paragraph is.'
data_characteristics: 'One paragraph from a contract filed with the US Securities and Exchange Commission. The gold
  is the clause type its heading gave it, one of the 25 commonest of LEDGAR''s 100.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The heading that gave the label is not part of the text, one paragraph can do the work of two
  clauses, and General is a type of its own.'
upstream_context: ''
downstream_context: ''
---
# Which kind of contract clause this is

The kind of a contract clause, on LEDGAR (Tuggener et al. 2020) as LexGLUE cuts it (Chalkidis et al. 2022).

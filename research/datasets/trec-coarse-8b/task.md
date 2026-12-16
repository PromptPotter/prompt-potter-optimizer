---
domain: Question classification (TREC, coarse classes)
pipeline_purpose: 'Classify an English question by the type of answer it asks for.'
data_characteristics: 'One short English question, tokenized with a space before its punctuation. The gold is one
  of six coarse codes from Li & Roth (2002): ABBR (abbreviation), DESC (description and abstract concepts), ENTY
  (entities), HUM (human beings), LOC (locations), NUM (numeric values).'
optimization_goals: 'Maximize exact match of the code.'
key_challenges: 'The question word does not decide the class: "What is" and "What are" open questions of all six
  classes, and a "What" asking for a person or a group is HUM.'
upstream_context: ''
downstream_context: ''
---
# TREC question classification, coarse

Name the type of answer an English question asks for: ABBR, DESC, ENTY, HUM, LOC or NUM (Li & Roth 2002).

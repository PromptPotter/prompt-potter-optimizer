---
domain: Question classification (TREC, fine classes)
pipeline_purpose: 'Classify an English question by the type of answer it asks for.'
data_characteristics: 'One short English question, tokenized with a space before its punctuation. The gold is one of
  fifty fine codes from Li & Roth (2002), each a coarse code, a colon and a subtype (HUM:ind, NUM:date): two under ABBR
  (abbreviation), four under DESC (description and abstract concepts), 22 under ENTY (entities), four under HUM (human
  beings), five under LOC (locations), 13 under NUM (numeric values).'
optimization_goals: 'Maximize exact match of the whole code.'
key_challenges: 'The question word does not decide the class: a question opening on "What" has any of 49 of the fifty
  codes. ENTY, LOC and NUM each hold an "other" code beside their named ones.'
upstream_context: ''
downstream_context: ''
---
# TREC question classification, fine

Name the type of answer an English question asks for, as one of Li & Roth's (2002) fifty fine codes.

---
domain: 'Encyclopedia articles by class (DBpedia)'
pipeline_purpose: 'Name the class of the thing an article describes.'
data_characteristics: 'The opening text of one Wikipedia article. The gold is its class at the middle one of
  DBpedia''s three levels, about 70 classes in all.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'The classes sit between a broad and a fine level, so a more general or a more exact name is wrong,
  and neighbouring classes lie close together.'
upstream_context: ''
downstream_context: ''
---
# Which class of thing an article describes

The middle-level DBpedia class of the thing a Wikipedia article describes.

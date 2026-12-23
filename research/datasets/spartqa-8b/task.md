---
domain: Spatial reasoning (SpartQA)
pipeline_purpose: 'Work out which object stands in the asked relation.'
data_characteristics: 'A description of two or three blocks, how they stand to each other, and the shapes in each with
  their relations; then a question naming two objects. The gold is the option number: 0 the first object, 1 the second,
  2 both, 3 neither.'
optimization_goals: 'Maximize exact match of the option number.'
key_challenges: 'The relation asked for is often not stated: it follows by chaining relations inside a block, reversing
  one, or carrying a relation between blocks to the objects in them. Both objects have to be checked.'
upstream_context: ''
downstream_context: ''
---
# SpartQA, choose the object

Decide which of two objects stands in a spatial relation in a described scene (Mirzaee et al. 2021).

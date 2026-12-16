---
domain: Procedural reasoning (NeMo Gym reasoning_gym)
pipeline_purpose: 'Solve one generated reasoning task in a shell episode and write the answer in the form it asks for.'
data_characteristics: 'Nemotron-RL-ReasoningGym-v1: 104 generated task families (algebra, arithmetic, logic, graph and game puzzles), each graded by its own reasoning_gym checker.'
optimization_goals: 'Maximize the checker''s reward, in [0, 1].'
key_challenges: 'Answering in the exact form each family''s checker reads; families differ in what partial credit they give.'
upstream_context: ''
downstream_context: ''
---
# nemo-gym-reasoning-gym

NeMo Gym's reasoning_gym environment: one Harbor episode per row, scored by the row's own reasoning_gym checker.

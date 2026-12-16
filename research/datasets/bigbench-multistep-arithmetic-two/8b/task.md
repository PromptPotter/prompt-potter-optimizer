---
domain: Arithmetic (BIG-bench multistep_arithmetic)
pipeline_purpose: 'Evaluate the arithmetic expression.'
data_characteristics: 'Two parenthesised groups of four single-digit operands (-9 to 9) joined by +, - and *, the
  form of BIG-Bench Hard multistep_arithmetic_two, drawn fresh by BIG-bench''s own generator (Srivastava et al. 2022).'
optimization_goals: 'Maximize exact match of the final answer.'
key_challenges: 'Operator precedence and signs across nested terms.'
upstream_context: ''
downstream_context: ''
---
# multistep-arithmetic, regenerated

BIG-bench multistep_arithmetic at BIG-Bench Hard multistep_arithmetic_two's setting (Suzgun et al. 2022): nested
integer arithmetic, freshly generated.

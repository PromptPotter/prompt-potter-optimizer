---
domain: Arithmetic (BIG-bench multistep_arithmetic)
pipeline_purpose: 'Evaluate the arithmetic expression.'
data_characteristics: 'Two parenthesised pairs of parenthesised groups, each group four single-digit operands (-9 to 9),
  all joined by +, - and *: 16 operands a row, drawn fresh by BIG-bench''s own generator (Srivastava et al. 2022).'
optimization_goals: 'Maximize exact match of the final answer.'
key_challenges: 'Operator precedence and signs across terms nested two levels deep.'
upstream_context: ''
downstream_context: ''
---
# multistep-arithmetic, two levels deep

BIG-bench multistep_arithmetic (Srivastava et al. 2022) at two nested parenthesis levels: nested integer arithmetic,
freshly generated.

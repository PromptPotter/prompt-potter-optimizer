# Multistep arithmetic, two levels deep, on llama-3.1-8b

`bigbench-multistep-arithmetic-two/8b` one parenthesis level deeper: the same generator, solver, evaluator, bench and
origin prompt, so the depth is the one thing that differs.

**Use.** No `promptpotter-self` member seats it; kept for the runs [`benchmarks.md`](../../../../docs/research/benchmarks.md) quotes on it (`bigbench-multistep-arithmetic-d22x4/8b`).

## Data

- **Generator.** BIG-bench `multistep_arithmetic` (Srivastava et al. 2022,
  [arXiv 2206.04615](https://arxiv.org/abs/2206.04615)), ported draw for draw
  (`../../bigbench-multistep-arithmetic-two/8b/README.md` § Data).
- **The cut.** `depth_levels [2, 2]`, `length 4`: two pairs of parenthesised groups, four operands a group, 16 operands
  and 15 operators a row. `../../bigbench-multistep-arithmetic-two/generate_rows.py` writes `../family.yaml`: 1,200
  distinct rows, seed `20261223`. The rows are iid in file order, so `shuffled: false`.
- **Golds.** Every gold is an integer: −85,571,640 to 6,863,360, half of them within ±252; 41 are 0, the commonest
  (3.4%). The longest query is 92 characters.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** BIG-bench is Apache-2.0. The rows carry its canary line.

## Departures

- **No published number compares**: the setting is ours. BIG-Bench Hard's `multistep_arithmetic_two` is one level
  (`depth_levels [2]`), 8 operands a row.
- Scored by `gsm8k_match`, which reads the `#### N` field (else the last number) as a float, not BIG-bench's first
  `[-+]?\d+` string match; every gold is a float held exactly.

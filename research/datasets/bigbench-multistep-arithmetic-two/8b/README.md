# Multistep arithmetic, regenerated, on llama-3.1-8b

`bbh-multistep-arithmetic-8b`'s task and solver pin on 1,200 fresh rows: the same generator, the same setting, none of
BBH's 250.

**Use.** No `promptpotter-self` member seats it; its `../generate_rows.py` writes the rows of `bigbench-multistep-arithmetic-d22x4/8b`, a `confirm` seat.

## Data

- **Generator.** BIG-bench `multistep_arithmetic` (Srivastava et al. 2022, *Beyond the Imitation Game*,
  [arXiv 2206.04615](https://arxiv.org/abs/2206.04615); task by P. A. M. Casares) is programmatic: `task.py` at
  `google/BIG-bench@092b196c` builds each expression from `operations` (default `+ - *`), `numbers` (default −9..9),
  spaces between tokens, `depth_level_list` and `lengths`, and scores `exact_str_match` against `str(eval(code))`.
  Its README: "The data in this task is generated on-the-fly using task.py".
- **BBH's setting.** BIG-Bench Hard (Suzgun et al. 2022, [arXiv 2210.09261](https://arxiv.org/abs/2210.09261) §2):
  "For all but three tasks in BBH, we take a random subset of 250 evaluation examples." Its Table 3 names the task
  "Multi-Step Arithmetic [Two]". The paper states no generator configuration, so it is read off the rows: all 250 of
  `lukaemon/bbh@982bb89f` `multistep_arithmetic_two` (identical to `suzgunmirac/BIG-Bench-Hard@9ee07bd4`
  `bbh/multistep_arithmetic_two.json`, checked row for row) are two parenthesised groups of four operands, which is
  `depth_levels [2]`, `length 4`, with operands −9..9, the operators `+ - *`, spaced, and every target equal to
  Python's `eval` of the expression. The query keeps BBH's form, the expression then ` =`.
- **The cut.** `../generate_rows.py` (stdlib only) writes `../family.yaml`: 1,200 rows, seed `20261209`, ported
  draw for draw from `task.py` with `random.Random(seed).choice` in place of numpy's `RandomState(42).choice` (the
  same distribution, another stream). A draw equal to one of BBH's 250, or to an earlier row, is redrawn, so the
  bank holds 1,200 distinct rows and no BBH row. The rows are iid in file order, so `shuffled: false`.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** BIG-bench is Apache-2.0; BBH (MIT) is read only to exclude its rows. The rows carry BIG-bench's canary
  line.

## Departures

- These are not BBH's rows, so a number here is not comparable to a BBH leaderboard figure, nor to
  `bbh-multistep-arithmetic-8b`'s (another bank, another δ scale).
- BBH's task description (its Appendix A) says "addition, subtraction, multiplication, and division"; `task.py`'s
  default and every BBH row use `+ - *` only, and so do these rows.
- Scored by `gsm8k_match`, the pin's fitness matcher, which reads the `#### N` field (else the last number) as a float, not
  BIG-bench's first `[-+]?\d+` string match. Every gold is an integer, so no gold is out of reach.

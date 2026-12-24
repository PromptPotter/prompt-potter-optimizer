# dp1: three sizes of L4 pilot, each a member of the dataset

You are chain **dp1**. Root **R33** (what an outer run varies and reads is declared by its dataset). Read `common.md`, `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `81e7d346c`** (`release/next`): `git fetch origin release/next && git checkout -B arc/dp1 81e7d346c`. Your files: `research/datasets/promptpotter-self/` and its docs alone. `pd1` runs beside you and owns that folder's `family.yaml` objective and formula: you leave those lines.
- David, 12-24: paid debugging is fine, but experiments must be small, cheap and fast. Four paid pilots cost $7.30: 79% search questions, 7% bench. Measured on 135 inner runs: sql-complexity, medmcqa, banking77 carry the most signal per dollar, then bigbench multistep d22x4; sharc and wanli none, trec-fine little.

## Links, one commit each, `wip/dp1` after each
1. **`debug`**: does the machinery work. Two outer rounds, two arms, two sql-complexity search seats and one held out, outer `elimination_n_min` 2, `arm_gate: review`; inner: 20-row origin and rounds, two ideas, two rounds, bench 20, `l1_patience` and `l2_patience` 1. About 10 cents. Its numbers are never a result: its description says so.
2. **`screen`**: is an idea promising. sql-complexity, medmcqa, banking77, three seeds each (nine seats); inner: three rounds of 80 rows, three ideas, bench 150; held out: trec-coarse, two seeds.
3. **`confirm`**: is it really better. sql-complexity, medmcqa, banking77, bigbench d22x4, six seeds each, none of them `screen`'s; inner: three rounds of 120 rows, three ideas, bench 150.
4. All three: `origin_panel_cells: 0` in the inner runs (that pass buys cells no decision reads), the same split and seeds from run to run so an unchanged optimizer replays, seats ordered so that every family has been read once before any is read twice (a race then cuts on all of them).
5. What the old members (`families`, `smoke`, the rest) still offer that these three do not: delete what nothing needs, with the docs, skills and tests that name it. `smoke` allows only one other model: `debug` replaces it.
- Reuse the family file's inheritance; a value stated once. Each member loads and prices: `python -m promptpotter new promptpotter-self/<member> --preview` (free) prints what it would cost: put the three figures in the report. No machine code changes; if a setting cannot be said in the dataset, name it.
- **Proof:** gate `--py --web --against 81e7d346c`. Tests only by the repo's own rule. No paid call, no xdist, no WSL gate, never `--no-verify`. Edit with the Edit tool, never by scripts.
- **Push:** `wip/dp1`, `arc/dp1`, `out/dp1-report`, under 50 lines; CHANGELOG in the user's words.

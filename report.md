# ln4 report: e2b and l1c merged onto `0ac7a0245`, complete

`arc/ln4`: `41bd2eb56` (e2b, one commit), `a382413e1` (l1c). Base `0ac7a0245`; `origin/main` Fri Dec 18 12:00:05 2026 +0100.
`wip/ln4` holds the same tree. No ruling is asked.

| Commit | `promptpotter/` | with `webapp` | tests | `package_lines` | `test_lines` | `test_facts` |
|---|---|---|---|---|---|---|
| e2b | +940/-374 | +945/-379 | +69/-58 | 114854 to 115417 | 17530 to 17541 | 239 |
| l1c | +52/-64 | +95/-105 | 0 | 115417 to 115404 | 17541 | 239 |

e2b also raises `config_leaf_fields` 112 to 115 and `p_reads` 282 to 283. No fact added. LEAN: the growth is e2b's own.

| Key | base | after e2b | tip |
|---|---|---|---|
| landing | `2a71371244721ad2` | `1d798b538b7888fc` | same |
| capo | `d1d7f3123b0170b6` | `b20cdd1d5f980317` | same |
| capo-pobb | `36385e88039149ea` | `735095967765c8ef` | same |
| gepa | `a726c90f16e7c772` | `ef6b4a64c29edab7` | same |
| levi | `9ca4237da1e309ef` | `dddadea446b19020` | same |
| potter | `8787437d78b4d73b` | `0b82ef0c7107f223` | `6e45545e92961003` |
| estimator | `0eaf045f5b3b9f0f` | `3dbfc640f877cda8` (e2b's own) | `0fadd778c911be5f` |
| `SERVED_CONTRACT` | `6a3f2e02a4acefb4` | `7963d1716b437411` | `701cbf2d4eaf6110` |

`--digests`, base to tip: capo `715296c3` to `1b4f9fd5`, capo-pobb `a86e102a` to `d1041dd8`, gepa `e56aaffc` to `0eee2f24`,
levi `21783fb7` to `487da542`, potter `0bd1333c` to `08aed72f` (first 8 characters).
**Authors.** capo, gepa, levi: choices and requests equal, un-run code only (`optimizer_contract.py`, `domain/evaluator.py`; capo and
gepa also `rasch.py`, `race.py`), isolated by putting files back to base. capo-pobb and potter also file e2b's crown and stop texts;
their files were not isolated one by one. At l1c only potter and the estimator move.

**Conflicts (all e2b against B2 and lv1; none contradicted)**
- `scoring/formula/{compiler,functions,matchers}.py`: union of B2's `sends` and gradings with e2b's `takes_text`, `at_admission`, field rows.
- `steps.py`: B2's and lv1's steps, then one `e2:` step from `2a713712`. `layering.py`: both removals. `BASELINE`: measured.
- Generated files were regenerated.
- **One line is mine:** `compiler.py::proven_text` compiles the map's parts with `sends=True`. Without it three legs crashed
  ("calls 'model', which sends"), since B2 made graders parts.
- Holdout re-points, both e2b's: `layering.py`'s row, `family.yaml`'s crown text. `test_landing_steps.py`: setup key only, mine.

**Step.** All 14 step homes land through the chain to the tip. None was re-keyed or added: e2b shipped none.

**Moved at e2b:** 102 traces; 93 equal once e2b's renamed filed fields are normalised. The other 9:
- `controlled/foreign`: `prior_dominated` to `flat_ruler`, 2 of 9 requests (e2b decision 6).
- By the crown's text hash: `l4-authored`, `l4-forked-in-walk`, `l4-forked-resumed`, `l4-pin`, `l4-renamed-rows`, `l4-replayed`,
  `l4-seat-refused`, `nested/potter/l4`.

**Throwaway neutral hash** (never committed): 50 of 50 potter and nested traces equal base, requests included.

**Moved at l1c** (tip against commit 1): capo, capo-pobb, gepa and levi entries equal.
- `rounds[2].arms.C2.3.failures` 1 to 0, L4 `answer_format`, `crossed`, `crossed-resumed`, `crossed-l2`, `rebased`: exactly the legs l1c lists.
- `controlled/` capo and gepa arms, the `lone` capo included: `level_series` and derived files; `rounds` equal. `controlled-bare/`: no
  `level_series`. The gate prints "requests (9 of 30)" (bare: 7) and `backend_cells` on the head-to-head's arms: they are the harness
  all arms share, and every moved request is potter's `L1Critique`, `L1Generate` or `L2Context`. `lone` has its own harness: 0 of 17.

**Gate** (`--py --web --against 0ac7a0245`): each commit red on `equals-main` and `test_a_waiting_send_names_holds_that_were_open` only.
- e2b: `gate[parity+py+web]: 33 checks, 2 failed, 20 unchanged since green, 142.6s`
- l1c: `gate[parity+py+web]: 33 checks, 2 failed, 2 unchanged since green, 143.2s`

**For the joining chain:** `release/next` is now `dfdf6192f` (r16f, p2, r16m). A dry merge conflicts in 9 files: the ledger, `steps.py`,
`complexity_ledger.py`, and generated files. The `e2:` step must be re-keyed if that line moved the landing key.

**Rows closed:** R32 "The crown and the ruler read a hardcoded column". **Opened:** R32 "One fit per look", "The language cannot
state L4 item 5 whole"; R34 (2 rows); 2 holdout rows in R29. CHANGELOG and roadmap cites applied.

**Symptoms**
- `rasch.py:27` still reads `sheet.column("composite")`, though the row above closed on e2b's word.
- `proven_text` may accept a bare `elects_on` naming a text (rubric) part. Read from code, not tested.
- Commit trailers carry `common.md`'s literal co-author line; l1c and ln1 used a newer one.

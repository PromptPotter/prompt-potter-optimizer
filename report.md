# nx-compare: stopped after the census, nothing built

Base `f8988914` (`origin/base/roots84`). `origin/main`: Mon Dec 28 15:51:58 2026 +0100. The brief asks for 250 hand-written lines less, or a stop after the census. A merge cannot reach 250, so this stops. No `arc/nx-compare` or `wip/nx-compare` was pushed. Tables and evidence: `census.md`.

## What stands against it

- At most **about 218 lines** can go: one whole copy and `read_arms`, with nothing coming back. What must come back leaves **about 120 to 140** (an estimate; nothing was built).
- The brief counts about 586 lines in the two copies. 294 of them are the guard, which is no copy: one of its 17 reasons, the rows drawn, has a counterpart among the other 4.
- The lift itself is already computed by one function (`scoring/paired.py::_lift`).

## Differences: the same pair, two answers

1. **The sign turns.** End of `capo` to end of `gepa`: -0.238 on 21 search cells in the pairs; on the 10 held-out rows +0.200, or +0.050 as the matrix pools capo's two campaigns. All span zero. The matrix is right: the ends were chosen on the search cells.
2. **A campaign is its origin in one table and its end in the other**, under one name.
3. **A false replicate.** Two campaigns of one optimizer on two origins are called "a replicate: that spread is noise". The matrix's key, which holds the origin, is right.
4. A target model apart: no verdict in the matrix, a lift in the pairs. Each is right for its question.
5. Two versions of one dataset: named by the matrix, silent in the pairs. The matrix is right.
6. "Comparability NO" stands beside a served verdict. They answer two questions and do not say so.
7. A lift between two campaigns gets two Holm corrections. The matrix's is right (`decisions.md` § 0009).
8. `differs_on` means settings in one and reasons in the other.

1, 2, 3, 6 and 7 were read on the offline leg's data; 4, 5 and 8 off the code.

## Yours to decide

- **Recommended: brief it again with a floor of 100 lines.** The gain is one answer more than size. Pairs of two campaigns leave the pairwise table for the matrix (closes 1, 2, 7), one side key serves both (3), and the level reasons join the guard's list (5, 6, 8). It renames served fields, so `scripts/offline_run.py` and `tests/journeys/served_leg.py` need re-pointing.
- Or fix 3 alone: the origin joins the key in `replicates`. That sentence can be wrong today.

## Checks

- The whole offline run on the base: exit 0, 31 s.
- Not run, since no code changed: the full gate, equals-main, `--digests`. Lines by file: 0. Sentences changed: none. Left twice: all of it, for the reason above.

## Row to file

- **A replicate is keyed without its origin.** `evidence/comparison.py::replicates` groups campaigns by treatment, rows and models, so two origins under one optimizer read as noise. Re-test: `evidence` over the offline `controlled` leg's campaigns says `replicate:5856b222…` over root contents `fd32fb` and `c54368`; now 1, target 0.

# lg2: the offline world's grader answers when a leg says

Base `faa54848069b45d4cad2954032b2b63df7cd3bfa`; `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. Arc tip `0ba48b292`.
**Land the first three commits; the fourth is red on purpose, for `gw1` to start from.**

| commit | what | total +/- | promptpotter | tests |
|---|---|---|---|---|
| `791ac9a62` | grader door; legs 2 and 4; three `capo-pobb` legs out | 116/62 | 0 | 17/11 |
| `50e428254` | `capo/worse-arm` relaid; the refusal at Start; CHANGELOG | 24/15 | 2/2 | 0 |
| `8a57393ce` | ledger: R32's late-verdict row closed by leg 2 | 3/5 | 0 | 0 |
| `0ba48b292` | RED: legs 1 and 3; `capo-pobb/resumed` out | 105/24 | 0 | 29/10 |

`test_lines` 16817 → 16842 (ceiling 16842), `test_facts` 230 → 231 (ceiling 231): no room is left under either.

| leg | tip | red when |
|---|---|---|
| 1 `potter/grade-late` | **red** | today's engine: 0 bench rows filed, 10 served after the grade lands (`bench_counts_as_filed`) |
| 2 `potter/graded-fitness-lagged` | green | `walk.py::head` stops waiting for a row's asks: arms move 24/40/32 → 78/131/115 |
| 3 `potter/graders-capped`, `-reversed` | **red** | today's engine at a $0.0575 cap: each order sends one ask the other does not (138 cells scored, 139) |
| 4 `potter/every-judge`, `gepa/worse-arm` with a yes/no grader | green | `3cae9396` reverted: both crash on `label` |
| R10 `capo/worse-arm` | green, cuts C3.1 at block 1 of 4 | `96517e1` reverted: a worse arm is crowned twice |

Leg 3 shows only at some caps: 5 of the 38 I tried with near-free cells, none of 14 with $0.002 cells. No fix was tried, so neither red leg has been seen green.

**Cost.** Processes 102 → 102 (four in, four out). At equal load the new legs take 40.6 leg-seconds against 36.4 given back, and the relaid ones about 2 more: some 6 of 1160, over the brief's bound by about 2 s of wall. Raw wall, legs alone: 253.0 s at base, 324.4 s at the tip; the 98 untouched legs read 25 % slower too, and base and tip time alike run in turn, so that is the machine.

**Gate.** Full `--py --against <base>` ran at `50e428254`: all green but `equals-main`, which moved only `capo/worse-arm`, `gepa/worse-arm`, `potter/every-judge`, `potter/graded-fitness-resumed` (now pressed), with one new leg and three gone. At the tip: `offline-run`, lint, types, `doc-claims`, `surface-ledger` green, `journeys` red on the two facts above alone; no `equals-main` there. Digests unmoved; `WORLD` and the behaviour keys stay.

**Rows closed.** R29 grader row (2 → 1); R10 fixed-rows race (3 → 2); R32 "a reply landing inside a round" (9 → 8). **Rows to file:** none; both faults stood already (R16 "A grader's second ask near a cap", R32 "A pass outside a round") and now name these legs as re-tests.

**Decided in-run.**
- `capo-pobb` loses `resumed`, `pressed-resumed`, `skipped`, `skipped-resumed`: `capo` and `potter` run its members. Its own pairing is no longer resumed anywhere.
- The refusal stops CAPO's shipped `beaten_on` under `arm_gate: author`, since that text reads `rows=initial`. An operator there must state another; the CHANGELOG says so.
- Judge hunks: one `Twin` row, `SWITCHES` in `test_resume.py`, the fence rule skips the yes/no grader, one new fact in `test_spend.py`.

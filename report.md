# ln17: pw1, bn1 and wd1 joined; the word-match refusal is gone, R27 is DONE

DONE, wd1 included. Base `arc/pw1` = `ed4f28ef3`, on `afd737e9d`. Tip `arc/ln17` = `81e7d346c`. origin/main: `60157bd`, Fri Dec 18 12:00:05 2026 +0100. No paid call, no migration code. **Land `arc/ln17`**; `wip/ln17` holds the same tree over an uncut history.

| Commit | What | package `.py` | tests | scripts |
|---|---|---|---|---|
| `39969820a`, `ed4f28ef3` | pw1 (the base) | +132 -84 | +12 -11 | +9 -4 |
| `2182f88e5` | bn1 1: the panel is filed once | +20 -41 | 0 | 0 |
| `645983a7c` | bn1 2: a ceiling stop names the cap | +83 -19 | 0 | +1 -1 |
| `cb870481b` | wd1 1: a key reads of a class what a line names | 0 | 0 | +54 -6 |
| `d6955a67e`, `042160cd0` | wd1 3, 4: the rebase leg | 0 | +6 -6 | +36 -13 |
| `5faa63aa9` | own 1: no arm refused for shared words | +3 -157 | 0 | +1 -1 |
| `b71aad62f` | own: the rebase leg's L2 forks alone (holdout) | 0 | 0 | +4 -2 |
| `2d925d890` | own 2: an all-null proposal is refused by name | +6 -1 | 0 | 0 |
| `81e7d346c` | generated files, once | 0 | 0 | 0 |

LEAN: `package_lines` 110,965 -> 110,908, so pw1's and bn1's `BASELINE` raises are taken back; `test_lines` 16,911 -> 16,912; `test_facts` 231 -> 231.

**Own links**
1. **Deleted.** The rule had one reader, `validators.py::detect_invariants`, and about 150 lines of its own (word list, two folds, `REPEAT_VARIANT`), for 3 refusals in 1,224 arms. No-op and duplicate refusals stand. L1 still reads what lost in `mutation_memory`.
2. **Said.** `{"reply": {"fork_proposal": {"reason": null, ...}}}` parsed as an L2 fire that said nothing. It is now refused back as "fork_proposal says nothing", so the reply and its re-ask are filed. The same holds for a stop, and for L3 (which already refused, without naming the field). Probed at the parse; no leg sends one.
3. **Where they meet.** wd1's leg had L2 send a steer and a fork in one reply, and an unoffered fork at its first fire, refused three times. It now sends the fork alone where one is offered, else the steer. Same three forks, cuts, unlock, ends and 6 rounds; the steer reaches 5 L1 sends (was 4), a dropped arm 4 (4), a traceless reply 15 (15). No assertion edited. This closes pw1's row, so it is not filed. L3 still sends its plan beside its fork.

**Digests**

| | `afd737e9d` | after wd1 alone | tip |
|---|---|---|---|
| treatment potter | 8f8ea83703bd9706 | 1286c5d5be188d6e | f1cc8406013a5e22 |
| treatment capo | d691407f051c24e3 | c385c2984ef0a814 | same as wd1 |
| treatment capo-pobb | 43d366ad4d8872e2 | 9bb587daeda29fd5 | same as wd1 |
| treatment gepa | 2167d05948f2f16c | aadb3138c400925e | same as wd1 |
| treatment levi | af8b90daf6f13e6c | 432e5b21606605fd | same as wd1 |
| estimator | a4250ce5690cc51c | same | c5863d6fef03a7c8 (pw1) |
| landing key | dbe84a80359351a4 | same | ccd586e8d4037d13 |
| `SERVED_CONTRACT` | 98c614869320ac3f | same | bcc9e639b5a2d187 |

Apart from wd1: pw1 alone moved potter (to e51c158474a79f55) and the estimator; bn1 moved no treatment. Past wd1, only potter moves, by pw1 and own links 1 and 2.

**An existing home: needs `land-data --reset` if it holds a potter critique.** Tried with `land-data --dry-run` on copies of homes: a potter home written at `afd737e9d` is refused, `reply.fix_axis: Field required` (pw1). capo and gepa homes land as they are, gepa's capped stop included.

**Gate** `--py --web --against afd737e9d` at the tip: 32 checks, 31 green (11 taken as unchanged since they ran green one run earlier, on this tree but for the keys file and one `BASELINE` number), `equals-main` red. 115 legs: 53 UNMOVED. Attributed by a second comparison, the bare join against the base, and a third, the tip against the bare join:

| Moved legs | Chain |
|---|---|
| 45 others: potter's legs, and the capo and gepa arms sharing potter's request folder: requests, served files | pw1 |
| `healed`, `healed-cut`, the 10 L4 legs: decisions too | pw1 |
| the stop's sentence in the `capped*` legs, gepa's and levi's included, and `arms-unread` | bn1 |
| `rebased`: decisions | wd1, then own 3 |
| `crossed`, `crossed-resumed`: decisions | own 1: two arms refused as repeats in round 3 are now measured (14 -> 16 candidates) |

Tip against the bare join: 112 of 115 UNMOVED; the three that move are `rebased`, `crossed` and `crossed-resumed`.

**Net lines by kind**

| against | package | tests | scripts | docs | webapp | root, other | generated | all |
|---|---|---|---|---|---|---|---|---|
| `afd737e9d` | -56 | +1 | +78 | -47 | 0 | +4 | +2 | -18 |
| `origin/main` | +142 | -9,597 | +1,030 | +134 | +109 | +2,610 | -9,802 | -15,374 |

**Rows closed:** R27 "A repeat is refused by a word match nobody measured" (R27 now DONE), with pw1's, bn1's and wd1's. **Rows to file:** none.
**Still owed by a paid run (pw1):** L2 with a fork offered on Together, about 120 sends, counting replies that end at `max_tokens` in blanks.
**Symptoms, untouched:** `offline_run.py::inner_half` moves the estimator's key when only its cells' order moves (pw1). `spend_rollup.py::StopSpend.raise_words`: a very small cap might still be refused by the host reserve (bn1, read, not seen).

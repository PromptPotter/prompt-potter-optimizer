# Critic: the round as one object (slices S and C)

Read at `pp-root` c1b3cc6ec1. No edit, gate, test or paid call. Spans: AST counter over `git show HEAD:<file>`. Leg counts: scratch scripts
`legs2.py`, `legs3.py`, `dash.py` (in (a private path)`), read-only over the 931
ledgers in `prompt-potter-optimizer/.gate_cache/legs` (some legs stored more than once). "Guess" marks what is not written yet.

## 1. Verdict: BUILD CHANGED

The root is real: one round, one entry rule, one arm. By the design's own words ("a fourth lifetime means stop") it stops, because five facts do not
fit the three lifetimes. They do not need a flag per field. They need to **leave the round**, since they belong to a ledger or to an individual.
Three changes carry the verdict:
1. **S takes only what a round ran and what was asked of it.** Everything "paid" (checks, launch counts) moves in C.
2. **The first step is the arm, not the three parts.** That order never has the arms twice.
3. **The offline legs do not prove the entry rule.** They hold no rewind that displaced anything (section 3). A replay of old against new must.

## 2. The lifetimes, member by member

Fit as written: closes, series, decisions, gene sources, treatment, `graded_under`, walk ordinals, passes, rows ran (**ran**); proposals, submitted,
skipped (**asked**); `labels_displaced` (**nothing drops it**). Do not fit:

| Fact | What clears it today | Where it goes |
|---|---|---|
| An arm's rows, slots, asked ids (`Narration._arms`) | the entry of any **later** round; hidden from every reader once the round closed (`walked` answers empty) | the close drops them. The sketch keeps them for ever |
| `reads` | a rewind, **and its own round's close** (`_step`, `held.reads.pop`) | same: the close drops it |
| The audit (`_calls` `_warned` `_opened` `_closed` `_answers`) | a rewind; any entry clears the end time and may rewrite the start; a fork drops **every** round's, those below its cut too | off the round. It is this ledger's, beside `bought` and `_own`. Leave its 39 lines alone |
| Marks of checks, launches of passes | nothing; keyed by the **individual**, not by a round: `(kind, arm.key)`, `(None, individual)` | two maps beside the rounds, by individual. In C |
| Held-out reading | two rules today: `_benched` (dashboard) by an entry, `BENCH_READINGS` (tree) never | one rule, in C, named as a visible change |
| Verify reading | this ledger's only, while its mark is inherited by a fork | in C, with visible item 6 |

Also missing from the design: the **noise-floor** mark, a third kind (4 leg ledgers hold one); the open cells of `ArmSends`, which live for one launch;
`Narration._labels`, which nothing clears and which must stay with the words.

**"Paid of the arm's own round" is wrong, and it shows.** CAPO proposes a surviving member again each round, under one key
(`capo/members.py::PopulationRejoin`, `arms.py::arm_key`). Today its check and its pass launches show on each of its rows. By own round they would show
on one. 76 of 931 filed dashboards hold a checked candidate in several closed rounds; in up to 67 the launch count, and so the bill, could move.

## 3. What reads it to spend money or cut

- **"Is a fresh check due" (`held_out.py::_verified`) is not "the last round it verified".** It is the **highest** round, over each arm's last graded
  verify that has a reading, on this ledger alone. If a person checks an older candidate by hand after the automatic check, "last" falls back and
  the next paid check comes too soon. Refused and unread passes do not count. 137 leg ledgers grade one verify; none grades a second, none is a
  fork that verified, none re-enters a round at or below a verified one. **No leg would notice a mistake here.**
- **The settled cut** (skips, ordinals, asked ids, references' rows, overlap top-ups) reads live rounds and `passes`. Where several rows answer one
  question, the last scored one counts (`scoring.py::_standing`), so the order of `passes` matters: arrival today, by round in S. Compare it.
- **Resume** reads `reads`, `proposals`, `submitted`, `decisions`. `bench/resume.py:88` calls `displaced` on a **copy** before the rewind is written: the
  new rule needs a form on the whole object, not only inside `CycleState`.
- **The look-ahead press** reads the commands book, not this state. Nothing moves.

**Coverage, measured.** Three ledgers, all potter's, hold a rewound entry; before each, **nothing** stood at or past that round. So the rule "a rewind drops
what was asked" is never run on a ledger's own rounds. 38 forks run it at a cut (35 displace closed rounds, 31 also proposals), 61 ledgers
run the plain re-entry. No row and no arm line lands after its round's close in any of the 931.

## 4. "Byte for byte the same" and "no key moves"

- **Wire: false as designed.** `Check` replaces `VerificationMark`, a served type in the generated API file, while the design deletes that type only in
  C: S would need a converter that C deletes, a bridge. Deleting `VerifyLedger` and `read_cycle` in S brings visible item 6 forward, and the version
  stamp of the closed line hashes the marks and the number of verify passes (`served_dashboard.py::_serve`). **True once S leaves all checks alone.**
- **Behaviour keys: better than the design says. S moves none.** A key hashes the straight run's decisions and requests, and the unreached code of the
  members' own files and the toolkit under `application/optimizers/` (`offline_run.py::unrun`). None of those files names a type or map S changes.
- C moves none either, by the same search. **W must not reword `decided_text`:** potter prints it in a prompt (`layer_state.py:259`).
- **Landing key: S and C move none.** The served types are in no stored row. For G: `export.json` holds `BenchScore` too
  (`domain/export.py::PromptExport.bench`), so "that one record" is two files; its `EXPORT_ARTIFACT_VERSION` (11) needs a look.

## 5. Numbers, corrected

| | Design goes / back / net | Corrected | Why |
|---|---|---|---|
| S | 740 / 470 / −270 | **496 / about 403 / about −95** | checks, launches, `read_cycle` and the audit are out of S |
| S + C | 905 / 551 / −354 | **853 / about 583 / about −270** | below |
| All five slices | −435 | **about −350** | G, W, P taken as the design has them |

- **Counted gone, must stay:** `Round.arm_readings` 13 (`ranked` and `headline` call it); the audit 39.
- **Back too low:** the writers of marks and launches (opened, scored, four graded cases, two stops, sends) are in no sketch: about 43. `served_rounds`
  keeps about 57 of 71 (movement, precision, hold). `Narration` keeps about 14, not 8 (clock, labels, guard).
- **Confirmed:** `Narration` 123, `StandingRounds` 115, `_step` 59, `_enter` 29, sketch 213 lines, 7 types, 24 functions. "About 20 readers" is right:
  18 package files and `offline_run.py` read a map other than the closed rounds (search by the holder's name, so a lower bound).
- **Types, S + C: 12 → 6** (design: 11 → 8). S alone saves no type (4 → 4). Its gain is the rule and one arm.
- "Back" is still mostly a guess. If all of it comes a third larger, S + C is about −75, and S alone is **above** zero. Hence the stop in section 8.

**What more could go:** `EarnedRounds` with its helpers 29, after a timing (its reason, saved folds, goes with `pp-fold`); `Narration.label` 2 (no
caller found); the second fallback in `read_cycle.election_of`, about 4; the named lines that only read one field.

## 6. Speed

- **The sketch is slower where it matters.** `took` folds the arm on **every** scored row (`basis.fold`, a record per cell and a band). Today the fold is
  made when read and kept. Per arm that turns linear work into quadratic. Keep it lazy.
- `CycleState.feed` reads `standing.rounds` on **every ledger line**. As a property that sorts and builds a dict, that is paid per line. Hand the
  narration the rounds object, and read closes only where a close or an arm line needs them.
- Copy maps in `snapshot` alone, never per line. `asked`, `caught` and `slots` are copied per row already today; no worse.
- Rows kept after a close would swell each fork's deep copy and each pickled answer. Dropping them at the close solves it.
- **Fair bar:** same machine, median of five, before and after: cold fold of the largest local ledger (16.2 MB) and of one CAPO or L4 ledger, `value()`,
  `dashboard()`, `forked()`, and the size of the pickled `value()`. None over 5% slower, size not larger. Otherwise stop.

## 7. Exact edits to the design

1. Section 0, table: strike the audit from **asked**, and `ArmSends` and the marks from **paid**. Add "a close drops what only an open round needs:
   its arms' rows, slots, asked ids, basis, and `reads`".
2. Section 0, "outside the round": add the audit (this ledger's); checks and pass launches (an individual's).
3. Section 3: drop the types `Asked` and `Paid`. `StandingRound(number, ran, proposed, submitted, skipped, reads, labels, sends)`. A plain entry replaces
   `ran`; a rewind makes a new round that keeps `labels` and `sends`. `sends` (launches of walks) comes with C.
4. Section 3, for C: beside the rounds, `checks: dict[(kind, ArmKey), Check]` (the noise floor fits) and pass launches by individual. No entry drops them.
5. Section 3: replace "`paid` of the arm's own round" by "the check of that individual, shown on each of its rows".
6. Section 3: replace "one number, the last round it verified" by "the highest round over each arm's last read verify, on this ledger": a map by arm.
7. Section 4: move to C: `VerifyLedger` and its lines 27, the grade's part of `feed` 11, `read_cycle` and its types 61, `_verified` 5, `ArmSends` and
   `LaunchedCell` 35, the pass handlers 53. Strike `arm_readings` 13 and the audit 39. Put in the numbers of section 5.
8. Section 5: S moves no behaviour key. G touches `export.json` as well.
9. Section 6, for C: add "after a rewind the dashboard keeps a round's held-out reading as the tree does" (yes or no). Item 6 stays with C.
10. Section 7: turn the two steps round (section 8 here). Strike "it is not two landings". The proof is the legs **and** the replay.
11. Sketch: `rounds`, not `closes`; add the missing `number`; delete `at`, `arm`, `arms`, `proposals`, `new`, `Check.failed` (one use each, or none);
    an arm line or row after the close must not overwrite what the close stated; an unannounced arm still raises; write out the skip rule
    (`file_walk`), the order of `reads`, and an arm that only a close names.

## 8. Order, smallest first

1. **S1, the arm.** One `StandingArm` with its three writers replaces `_Announced`, `_Stated` and today's `StandingArm`, inside the map
   `StandingRounds.arms` that exists. `CycleState` feeds it; `Narration` keeps words and holds and is handed the arm. No other map moves, no lifetime
   moves but rows at the close. Whole, landable, checkable alone. **Stop here if S1 is not below zero.**
2. **S2, the round.** The other maps go into `StandingRound` with the one entry rule; the 19 readers change once.
3. **C.** Checks, launches and `Candidate`, with every type and reader they replace.

## 9. Checklist for the builder

- [ ] `pp-fold` has landed.
- [ ] **Replay, a scratch script, no filed test.** One tree per process, one ledger at a time, output as JSON, then compare. Per leg ledger and a few
      large local ones: the whole ledger; then each prefix ending at a close, followed by a made-up entry into each round 0 to n, once plain, once
      rewound. Dump `value()`, `own_rounds()`, `record_rounds()`, `dashboard()`, audits, `VERIFY_LEDGER`, `BENCH_READINGS`, `LABELS_DISPLACED`,
      `resumed_from_round`, `displaced` on a copy. Equal, or each difference named. Add one row after a close; the legs have none.
- [ ] For C: the same with two verifies, the second on an older round, and with a fork whose parent verified. Compare "check due" and the bills.
- [ ] Order inside one line: the narration's words are read **before** the state steps; an arm line needs the arm before and after it, a scored row
      after it, a close the closes before it.
- [ ] After a rewind a round may stand with labels only. No reader takes the keys of `held` for "rounds that ran".
- [ ] A state held as a strict model is validated again at each `model_copy`. Use tuples for what changes per line.
- [ ] Generated API, events, types, served values: no diff in S. Behaviour keys and landing key: no diff in S or C.
- [ ] `gate.py --against <base>` with the full legs. Timings of section 6. Net lines by `git diff --numstat` after S1, S2 and C, each.
- [ ] R13 and R40 in `code-debt-cleanup.md` go with what closes them; what stays (`EarnedRounds`, named lines) stays as a row.

## 10. Not checked

Nothing was run, type-checked or timed. That dropping rows at the close changes no answer is read off the code and 931 ledgers without a late row. The
"up to 67" counts rows with launches, not how many came from a pass. W and P were read only where they rest on S and C. The leg store is what lies on
disk now; a leg that deletes its own home is not in it. Web app code was not read for C.

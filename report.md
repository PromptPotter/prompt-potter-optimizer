[base 5dea6bd526 TAKEN] [census: holders TAKEN all in file set; step homes TAKEN raw active_session 2 homes, run_wiring 5 homes, resolved_run 4] [RUNS BESIDE TAKEN: r18e at base; r16g shares steps.py + generated only; r16f, r10f no branch] [link 1 TAKEN: 4 probes → nothing, Proof A base/tip] [link 2 TAKEN: probes, counts per home, re-test] [link 3 TAKEN: probes (one deviates), counts, step proof, B, C(1)(2)(3); C(1) stub case NOT RUN: unbuildable] [link 4 TAKEN: probe → nothing, a-d] [link 5 TAKEN: probes 2→1, 1→nothing; proof (2)(3) TAKEN, (1) NOT RUN: no skip seam] [landing 7abcb6613dbf2084 → 1f6058ed19fa27c5 → 41f2ad079ce2b94b] [SERVED_CONTRACT 5417ca6f05b258d0 → 2ba01efa33ea82e1] [behaviour keys and --digests UNMOVED] [--against TAKEN: 101 legs UNMOVED, derived UNMOVED, 0 moved] [gate --web TAKEN green]

# r13g report

`arc/r13g` = 3c1f010: five commits on BASE, tree = `wip/r13g` f6e1515.

| link | commit | promptpotter/ | webapp/ | tests |
|---|---|---|---|---|
| 1 | c1aebf2 | +166 −170 | — | — |
| 2 | aacd5ee | +141 −49 | — | +4 −3 |
| 3 | bcc73d2 | +135 −144 | — | +8 −8 |
| 4 | 3f7c7e0 | +53 −24 | +6 −7 | — |
| 5 | 3c1f010 | +106 −87 | — | — |

Arc: 43 files, +624 −512. `test_lines` 17942 → 17943 (link 2 re-points a positional `Spawner(...)`), `test_facts` 243 → 243, `package_lines` 110464 → 110592 (each raise named in its commit). The holdout and lander paths are untouched. The gate is green except `doc-claims`, which is red only on two R13 rows in `code-debt-cleanup.md` that cite deleted defs.

**Decided in-run.** (1) Resume (row 6): comparing the wiring with the plan, as the brief said, refused a fresh fork with a formula delta. It now compares with the plan of the cycle that filed the wiring, through a new CHAIN line `cycle_state.py::LAUNCH_WIRING`. (2) `LastOf(ResolvedRunRecord)` reads 2 → 1, since base held 2 and SCREENED keeps one. (3) A verify that stops after some cells reads `stop_refused(cause)`, with no "N unmeasured". (4) Link 4's act prints `` `subject: campaign:<id>` `` through the one field-act renderer.

**For the operator.** Landing key 7abcb6613dbf2084 → 1f6058ed19fa27c5 (`_seats_name_their_asker`) → 41f2ad079ce2b94b (`_launches_read_off_their_own_lines`). Link 2's counts per home: 2a9d 2 null; 3249 2 null; 437e 3 null; 88d7 4 named + 5 null; fe2f 2 null. Link 3's: 437e 1 pointer removed + 1 resolved_run; 2a9d 1 (an r05 step had already removed its pointer); 3249 1; 88d7 3. A second walk counts nothing. Served contract 5417ca6f05b258d0 → 2ba01efa33ea82e1.

## Appendix A: proofs

- **Link 1, Proof A** (potter leg): (a) close then a late line: base folds 1 cell 0.1957, tip keeps the close's 14 cells 0.4194. (b) cached deprecated live cell: base 20 rows, tip 21. (c) rewind to r1: base `Narration.outer` keeps 3 r1 arms, tip none.
- **Link 2 re-test** (88d7 inner ledger with a second launch): base, all 4 ray rows worded by SECOND-ASK. Tip, 3 by seed-2 and the 4th by SECOND-ASK.
- **Link 3.** Step proof: a fork line becomes `experiment` q-moved, `panel_moved` true; STANDING_ROSTER keeps root q-standing; again nothing. Proof B: at the tip a fork resumed on r1 proceeds and its root refuses r2 → r1; at base both refuse. C(1): launch → root, archive → None/welcome, keepsake delete → None/welcome, equal at both. C(2): the 88d7 home walked to the tip reads projects/default → the smoke fork bb979a6c; both inner trees read None. **C(3): 111/111 workspaces equal** (101 base-built leg homes + 10 inner trees; base's pointer reader beside `Box.latest_launch` with its stands-and-active check at the tip; 0 differ, none None).
- **Link 4** (copies of the stored full legs; the base leg at the base code, the tip leg at the tip code; campaign ids differ per build):
  - (a) `python -m promptpotter evidence --subject campaign:justlogic.d234__4400f2 --json` (base): `spend_to_round` 0.0. `… campaign:justlogic.d234__110623 --json` (tip): null. Its sibling (a27d9b / 08496f): base 0.0, tip the empty bill.
  - (b) `potter/l4-replayed`: base 41884a 0.0 and 2cb5ea 0.0036. Tip ebcd66 "$0.00" and df7172 "$0.00360 · connector $0.00288 · bench $0.000720". Every round has a rollup (only r0, all five kinds), so the tip serves the rollup's sum. Each round's one candidate serves null spend, never read since no round is unread.
  - (c) `evidence --subject cycle:justlogic.d234__1f751a/cycle_6b83e281b839 --json`: base "$0.194"; tip "$0.194 · connector $0.174 · optimizer $0.00 · bench $0.0200 · $0.000360 priced at our rate".
  - (d) `evidence promptpotter-self.pin__41884a` (base): "None of the subjects named has scored rows to read…". `evidence promptpotter-self.pin__ebcd66` (tip): "No dataset is named 'promptpotter-self.pin__ebcd66'; it names a campaign.", with act `subject: campaign:promptpotter-self.pin__ebcd66`. `--subject campaign:…` serves 4 cells at both.
- **Link 5** (throwaway world, rows 120): every cell fails to score. At the tip the verb refuses "scoring stopped after 1 cell(s): client_error" and files cells=1, state=read, stop=client_error. At base the same refusal and no line. No round 0: the tip refuses "holds no closed round 0" before any cell, with one no-cell refused record; base refuses the candidate (also no cell).

## Appendix B: CHANGELOG lines

- The live sample table reads the run's one record of its walk. A re-measured cell whose archived answer was outdated now counts in the round's election, as it already did in the race.
- A cell scored after its round closed shows in the round's table and no longer rewrites the reading the round closed on.
- An L4 inner run seated by several outer asks shows each launch's lines under the arm that asked it. Before, every line showed under the last one.
- A verb naming no campaign acts on the launch you started last, as the job log records it, even where an older run forks after it. Once that cycle is deleted, or its campaign archived or deleted, it asks you to name one.
- A relaunch records the roster it ran. The roster every round measured is still the first.
- Resuming a fork checks its wiring against its own last launch, not its root's.
- Evidence's spend column says unknown for a round whose bill was never read, instead of $0.00, and names the rate-priced part beside the bill.
- `evidence <name>` with a campaign's name says that no dataset has that name and how to ask for the campaign.
- A verify that stops partway says why, and one whose cells all fail to score still records the cells it measured.

## Appendix C: rows, R13, symptoms

**Rows closed:** all eight of R13 (rows 1–8 as briefed: the walk's tape, a seat's asker, the session pointer, a launch's roster, a fork's wiring, the round bill, a dataset name, a verify's cells). **R13's heading:** DONE; probes above; files = § File set (43). **Rows to file:** none cut. **Symptoms:** `docs/specs/code-debt-cleanup.md` R13 rows 4 and 8 cite deleted defs (doc-claims red until the lander deletes them). `scripts/gatehouse/layering.py:225` names the deleted `session_pointer`. The step-home 437e's termnorm connector refuses a raw `moved_panel` at the older roster step, so link 3's step proof there was applied by hand after walking to 1f6058ed.

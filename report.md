# lv1c: a declared knob laid by an outer arm is the value its inner run runs

Base `cc3418ad0`. `origin/main` last commit: Fri Dec 18 12:00:05 2026 +0100. Both links stand; tip `arc/lv1c` = `bb94316f5`.

**Read first:**
1. **Link 1 moves requests on six other L4 legs**, which the brief lists as a stop and `w97b`'s own spec predicts ("Moves the L4 outer's L1 wire, once"). I went on, on the spec. Only the outer's L1 and critique requests moved, no inner one, no decision (Appendix A). Your call at the landing.
2. **Decision 2's second half is not met as written.** Against the origin, the `transcript_rounds: 2` arm's round-2 request also differs in θ/ruler text, the critique's asker tag and some rows. Against the sibling `crowned` arm (seat `justlogic/d234-held`, seed 0) the diff is one inserted hunk: the transcripts panel.
3. **No journey judges the three lever arms.** Their proofs here are throwaway reads; from now on only `equals-main` sees them move.

| link | commit | `promptpotter/` | tests, webapp | scripts |
|---|---|---|---|---|
| 1 `w97b` | `c499936d2` | +1/-1 | 0 | 0 |
| 2 leg | `bb94316f5` | 0 | 0 | +25/-13 |

`test_lines` 17524 → 17524, `test_facts` 239 → 239. LEAN: net 0 in the package. Facts added: none. Wipes: none. Landing key: unmoved.

**Gate** (`--py --web --against cc3418ad0`): 33 checks, 3 red.
- `offline-run`: only because it rewrote `behaviour_keys.json` and `estimator_corpus.json`. **Red at base**: base alone regenerates the same six values.
- `served-values`: **red at base**, regenerating the same bytes.
- `equals-main`: seven L4 legs moved, the rest unmoved. `l4-authored` moved in decisions, as link 2 means it to.

`journeys` is green on the new leg. I committed none of the three regenerated files: the drift is base's, and ln6 moves those keys itself.

**Digests** (`--digests`): base = link 1 = link 2.

**Re-tests:** "potter's `l1_generate` row lists both": no → yes. "the leg's arms lay no knob": true → false.

**Decided in-run:**
- The lever arms are pressed at round 2, not beside the text arm: `served_leg.py::authored_arm_measured_inner` refuses a second arm in the first press, and that file is not mine.
- The outer therefore runs `next_parent: crowned`, so round 1 holds and the levers edit the origin.
- The third arm (`stops_on: off`) is in; it needed no second world.

**Decision 4:** an outer minted before link 1 offers both levers on `resume`; `new` is not needed. But once `behaviour_keys.json` is regenerated, a standing outer refuses with `ConfigDriftError`.

**Lander's lines:** the R33 holdout row is struck, in link 2. `docs/concepts/l4.md` is unedited; no printed fact contradicts it.

## Appendix A: what moved

| leg | moved |
|---|---|
| `nested/potter/l4`, `potter/l4-pin`, `potter/l4-renamed-rows` | requests 4 of 5 |
| `potter/l4-forked-in-walk`, `potter/l4-forked-resumed` | requests 8 of 10 |
| `potter/l4-seat-refused` | requests 2 of 2 |
| `potter/l4-authored` | decisions, requests, inner requests |

The first six also move `dashboard.json`, `readout.log` and `served.json`, by the two lever names and the prompt's length. On `l4-pin` I diffed the round-0 requests in full: the schema, the prompt's lever line and the critique's axis list. The other legs I read in `equals-main`'s excerpts only.

| key | committed at base | regenerated at base | regenerated at tip |
|---|---|---|---|
| capo | e612a9e68981d0d4 | f5227580dfbd6196 | f5227580dfbd6196 |
| capo-pobb | 6e52e4810a0e7c6c | 7988a910678f45fb | 7988a910678f45fb |
| gepa | d9ff3a0798755544 | c7a70b9f3dafcbc5 | c7a70b9f3dafcbc5 |
| levi | 8b5d620acecfea1b | 530be93b2f340f5a | 530be93b2f340f5a |
| potter | 9c876fb144b076f9 | 85816a1be8861bd0 | 85816a1be8861bd0 |
| estimator | ddfe7e26a7c9e17f | e51e39f5409ce5e6 | e51e39f5409ce5e6 |

ln6's tip still commits estimator `ddfe7e26a7c9e17f`. I did not find out whether base's drift is ln6's to close or this machine's.

Digests, equal at all three: capo 61a489413e98e7b5, capo-pobb 6ab9dc1a03576d0a, gepa 2a9c8b15301d0719, levi 50b2ca489c53298e, potter 22dc700e4bb806c3, estimator ddfe7e26a7c9e17f.

Served schema at link 1: `transcript_rounds` integer ≥ 0 or `unbounded`, start 0; `transcript_chars` integer ≥ 1 or `unbounded`, start 2200.

## Appendix B: the proofs of link 2

**Seat `justlogic/d234`, seed 0.** `own` is exactly the overlay submitted.

| run | inner campaign | `cell_key` | root cycle | treatment manifest |
|---|---|---|---|---|
| origin | `justlogic.d234__68ebbc90268d` | 192f9808ef8d2276 | cycle_f1c76732c27f | 76f40a97c4240445 |
| `next_parent: crowned` | `…9f61cd3704c0` | b2c7698ab1dce4a1 | cycle_648532bed91e | 41be799703d80f5f |
| `transcript_rounds: 2` | `…919dc9d363a7` | cbb84f9751611a99 | cycle_6cdbb047fc6b | 3162d267a1bc887c |
| `stops_on: off` | `…e393c57083ed` | 0dd96148e9dbf4e7 | cycle_f7153f15e60f | dfd0ab8e14a9abee |

Only the root cycle id and the treatment's manifest part of the key differ; rounds, parts, behaviour and prompts are equal.

**Decision 2, first half: this seat, inner round 1**, unscripted. The origin crowns nothing there while leader `6dc463` (0.75) stands above the adopted `3aef25` (0.375).

| run | filed `next_parent` | round 1 ending | round 2 ending | round 2 mutates |
|---|---|---|---|---|
| origin | `not_lost` | `moved` | `moved` | the round-1 leader |
| `crowned` | `crowned` | `held` | `held` | the inner origin |

Caveat: in round 1 the origin cut the losing variant `b12f5c` after 30 cells (0.167), where the arm measured all 32 (0.375). The text arm, still `not_lost`, matches the `crowned` arm's round 1 exactly, so this looks like the ruler (the origin's inner run went first, on a cold one) and not the lever.

**The outer's round 2 SPs table:**

```
                                Start  Parent  C2.1     C2.2  C2.3
─── pobb ───
                 pobb.stops_on  -      -       -        -     off
─── paired_election ───
   paired_election.next_parent  -      -       crowned  -     -
─── l1_generate ───
 l1_generate.transcript_rounds  -      -       -        2     -
```

**`stops_on: off`:** no race cut on any of its four seats. The origin has a round-1 race cut on `d234` seeds 0, 1, 2 and `d234-held` seed 0. The arm's only `cut` states are unmeasured `no_op_variant` arms.

**Doors:**
- The start's own value (`next_parent: not_lost`, `transcript_rounds: 0`): `own` is `{}`, the origin's campaign id, no second inner run.
- Undeclared `paired_election: {admission: 0.9}`: `{'axis': 'paired_election.admission', 'value': '0.9', 'allowed': ['next_parent'], 'reason': 'unknown_param'}`, the arm `cut`, no cell started. The press is accepted; the refusal is on the arm.
- Two seats at two values of `next_parent`: `ValueError`, "cell 'justlogic-d234-held/seed-0' runs node 'paired_election' of 'potter' unlike an earlier cell's 'potter': one outer node is one lever, so align their campaign overlays or split the panel". The same panel at one value is accepted.

**Determinism:** the leg's `trace.json` is identical over three builds.

## Rows closed

- **L1's transcript window and fidelity are no declared lever** (link 1; the hunk rides link 2)
- **Holdout: no L4 leg's authored arm writes a declared knob** (link 2)

Also edited in R33: the lever list, the row count (12 → 10, twice), and the "Structure with no lever" row's window × fidelity clause.

## Rows to file

- **Holdout: no invariant judges a lever arm** (lv1c, 12-23; R33): `potter/l4-authored` lays `scripts/offline_run.py::LEVER_ARMS`, and `tests/journeys/served_leg.py::authored_arm_measured_inner` reads only the text arm, so an inner run ignoring its lever shows in `equals-main` alone. Root: the invariant reads each submitted overlay against its inner run's filed manifest. A holdout change. **Re-test:** drop the `paired_election` edit at spawn; `journeys` stays green.
- **A replayed send does not advance the offline world's turn** (lv1c, 12-23; beside "The offline world's reply names its asker"): `scripts/offline_world.py::ByCallIdentity` counts the sends it answers, so an inner run whose round-1 request replays from the bank sends round 2 as turn 0 and gets round 1's variants again. The `transcript_rounds` and `stops_on` arms do this on the four search seats inspected, so their round-2 decisions differ from the origin's by script, not by lever. A holdout change. **Re-test:** the `stops_on: off` arm's inner round 2 proposes round-1 variants.

## Symptoms

- `promptpotter/application/views/render/ansi.py:124`: an operator's own arms print "3 candidates generated (from LLM)". Suspected root: the line knows replayed or not, never the arm's author.
- The same SPs table shows `-` under Start and Parent for a declared lever that has a start value (`next_parent`, `transcript_rounds`, `stops_on`). Suspected root: it renders the overlay's head, not the resolved value.

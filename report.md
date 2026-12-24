# ln16: op2 and hz1 joined on ag2; a hole, an outage and a refused arm each say so

DONE. Base `arc/ag2` = `bbbc7823d`, on `a5e7c642b`. Tip `arc/ln16` = `3ef17e1c8`. origin/main: `60157bd`, Fri Dec 18 12:00:05 2026 +0100. No paid call, no wipe, no migration code.

| Commit | What | `promptpotter/` | tests |
|---|---|---|---|
| `aece69f86` | op2 1: a statement names every lever it moves | +78 -25 | +2 -2 |
| `57c8d79e1` | op2 2: a refused arm is no tried idea | +4 -10 | 0 |
| `287936e67` | op2 3: a seat's start waits out an outage | +51 -20 | 0 |
| `6a5a523eb` | own: a drawn draft shows old and new value | +47 -16 | 0 |
| `c8e70f72d` | own: ledger, R19's row | 0 | 0 |
| `7b66a08e4` | hz1 1: the leg `l4-seat-unreached` | 0 | +45 |
| `8e930c16f` | hz1 2: a failed cell keeps its error's category | +7 -2 | 0 |
| `411c10d85` | hz1 3: an unnamed error is a hole | +13 -2 | 0 |
| `4c8a109bf` | hz1 4: words | +3 -2 | 0 |
| `858c03d0a` | own: a session's open waits out an outage | +11 -1 | 0 |
| `215bbc46d` | own: ledger, R14's row | 0 | 0 |
| `3ef17e1c8` | generated files, once | 0 | 0 |

**Where they meet**
- (a) **Chosen: op2's naming rule does not bind an arm the operator writes.** Its title is their own word, its edits stand beside it, and ag2's verdict at the door is the one answer. op2's rule sits only in the parser of L1's reply, so nothing is refused at its turn. Probed: "the operator's arm", moving `temperature` unnamed, is taken and measured.
- (b) A held draft reads `(edits llm_only.instruction, llm_only.temperature: 0 → 0.35)`; `unset` where there was no value. The gate's record gains `ran_at`; a gate filed without it shows the new value alone.
- (c) One leg, the backend gone at a seat's start. **Short:** the seat waits and is measured, one warning, every round closes. **Past the wait:** the seat is a `CONNECTION` hole, the run stops `backend_unreachable` naming it, and the resume replays the answered seat and buys the failed one once. The same holds for an outage beginning at the session's open, by connect error (both lengths) and by 503 (past the wait). Throwaway probes, not committed.

**Gate** `--py --web --against a5e7c642b`: 32 checks, 31 green, `equals-main` red. Attributed by two more comparisons: against ag2, and against op2 as joined, where every existing leg is UNMOVED.

| Moved legs | Chain |
|---|---|
| 55: potter's, the nested entry's, and the capo and gepa arms sharing potter's request folder (`controlled*`, `arms-unread`) | op2, requests only; in 27 also `dashboard.json`, `readout.log`, `served.json` |
| `readout.log`, `served.json` of the other legs, capo, capo-pobb, gepa and levi included | ag1 and ag2: wording |
| `potter/l4-renamed-rows`, decisions | ag2: its leg presses another arm |
| `potter/l4-seat-unreached`, new | hz1 |
| none | hz1's code and ln16's own links |

| | `a5e7c642b` | tip |
|---|---|---|
| treatment potter | 498a155a29f59a86 | 8f8ea83703bd9706 |
| treatment capo | 7320cde54990f5b0 | d691407f051c24e3 |
| treatment capo-pobb | f37cc3bfb6b37915 | 43d366ad4d8872e2 |
| treatment gepa | 49651eb28646d7fc | 2167d05948f2f16c |
| treatment levi | af8b90daf6f13e6c | same |
| estimator | a4250ce5690cc51c | same |
| landing key | 54dac3c84a48c3c9 | b3e685ef202d8132 |
| `SERVED_CONTRACT` | e14c66b247cb4abb | c2d4507fdaa2623d |

| Net lines | `promptpotter/` | tests | scripts | docs | webapp | research | generated | all |
|---|---|---|---|---|---|---|---|---|
| `a5e7c642b` | +245 | +66 | +57 | +14 | 0 | 0 | +5 | +394 |
| `origin/main` | +156 | -9,646 | +907 | +182 | +108 | +2,064 | -9,810 | -15,502 |

**NOT LEAN:** from `a5e7c642b`, `package_lines` 110,679 -> 110,923, `test_lines` 16,797 -> 16,863, `test_facts` 229 -> 230. The one fact is hz1's leg: a zero nobody measured entering an election.

**For the landing:** banked origins of potter, capo, capo-pobb and gepa re-key. Files already written should load without a reset: hz1's category and `ran_at` are additions (read in the code; no old root was opened). Archived UNKNOWN rows are bought again when next needed, which costs money. Judge hunks: hz1's leg and invariant, joined with ag2's in `offline_run.py::answer_gate` and `served_leg.py`'s imports.

**Rows closed:** none that stood; hz1's "A session's open leaves its connector untyped" is built, not filed.
**Rows filed:** R19 "An engine class read on an unrun line is keyed by its whole text" (op2). R14 "Three holes in a row are blamed on the arm" (hz1; read in the code, not run). Both roots go from DONE to PARTLY.
**Symptoms, untouched:** `dispatch/schemas.py::VARIANT_PROSE_MAX` cuts a draft's title, and `MEASURE 0 candidates` is printed on origin rounds (ag1, R24). `application/inner/spawn.py::_resolve_inner_cell`: an arm's own refused mutation is UNSCOREABLE, a hole every resume meets again (hz1, suspected R32).

# cv1 · R27: potter's critique and L1 are shown the round as measured

Base `470f3ca17`. Tip `arc/cv1` = `f522cbf10`. origin/main: Fri Dec 18 12:00:05 2026 +0100. No paid call.

| link | commit | promptpotter +/- | potter key after | estimator after |
|---|---|---|---|---|
| base | | | b31f54f4 | 00484e8f |
| 1 clusters survive | 6088b8606 | +34 −43 | de7d0057 | 48e84686 |
| 2 reply is the transcript | 2ba32abdb | +27 −15 | c08b2a9e | same |
| 3 one row cap | 4bf7e00bc | +3 −11 | 358036fb | same |
| 4 window places | cbbefa2e3 | +24 −14 | 9c32d905 | same |
| 5 arm names | 09f463fe4 | +61 −23 | c27483d6 | bda4fb47 |
| 6 the election's word | d8d25df76 | +64 −80 | 53696317 | 7a347a48 |
| 7 the change first | 865313add | +30 −19 | 2145c6e8 | f3f29f68 |
| 8 one ruler | f522cbf10 | +6 −8 | 736e931a | same |

**Size:** `promptpotter/` +228 −192, **net +36: the shrink target is missed**; links 5 and 4 add the lines. Tests +4 −4 (link 1). `test_lines` 16641 → 16641, `test_facts` 225 → 225. No fact added. Re-tested: `test_potter_schemas.py`, four calls pass the marked ids alone, no longer a floor.

**Gate** `--py --web --against 470f3ca17` at the tip: 31 of 32 green; `equals-main` red, from potter alone. capo, capo-pobb, gepa, levi UNMOVED on every leg. Potter's requests move; its decisions move only on the L4 legs (the inner origin holds potter's prompt) and in `healed-cut`'s repair text.

**Digests:** potter's treatment e6e1fea6 → bf6bd858; the other four unchanged. Keys moved by cv1 alone: P and the estimator corpus (table).

**Wipes:** none run. Banked potter origins re-key.

**Mean request, chars, before → after:**

| leg | l1_critique | l1_generate |
|---|---|---|
| full/potter | 12901 → 12898 | 17439 → 17151 |
| nested L4 | 9769 → 9765 | 11685 → 11740 |

Nothing gave way.

**Decided in-run**
- Link 8 edits `runner/round.py`, `bench/cycle.py`, `bench/difficulty.py`, outside the brief's file list: the scale is opened there.
- Link 4: each pool rotates by the places it holds, or a small pool never turned.
- Link 6: arms the bench cut now have a row; the same-idea mark is deleted.
- Link 7: where the clusters hold none of the parent's misses, all misses are shown.
- **Proof gaps:** links 2 and 3 change no offline leg's rendered panel (below).

## Panels, before → after

1. Round 1 clusters `[#034] [#130]` and `[#045] [#135]`: struck, none filed → filed and shown to L1.
2. World run with the trace blanked: `SCORED: FALSE / GROUND TRUTH: TRUE` → the same plus `MODEL REPLY: First I restate the claim…`. No full leg at the tip renders `MODEL REPLY`.
3. Read at the def: a tied or unrated group shows 5 rows → 20. No leg's rendered panel shows the difference.
4. Leg `every-judge` (window 2, 3 places), without link 4 → at the tip: round 1 `#060 parent, #090 lost, #028 parent` → `#038 parent, #096 earlier, #090 lost`; round 3 `#155 parent, #163 lost, #157 parent` → `#165 parent, #069 earlier, #163 lost`. Its headers counted 3 to 7 earlier misses and showed none. Window 0: requests byte-equal.
5. `4 the parent still misses` → `4 the parent C1.1 still misses`; `THE PARENT'S RUN HIT THIS — 3 of 3` → `C1.1 HIT THIS — 3 of 3`.
6. `r1 C1.2 85% vs parent 25%, composite …` → `r1 C1.2 from C0 not elected: 85% vs C0 25% on 20 samples both ran, 14 won, 2 lost, composite 0.857 vs 0.385`.
7. `"<axis>: <one sentence naming the change>"` → `"<axis>: <one sentence under 320 characters, opening on the change>"`.
8. Critique 1 "ruler is still cold, so unordered" while L1 of that round read "easiest first" → both read the ruler. Critiques 2 and 3 lacked DETECTABLE MOVE → both have it.

## Rows closed

None: the eight defects had no row in the ledger. "A fork is not a whole reply on L2's wire" still stands, so R27 stays OPEN.

## Rows to file

Widen R27's root sentence: "What potter's critique and L1 are shown is the round as measured, whole enough to act on, with one name for each arm (cv1, eight links, 12-23)." Then, under R27:

- **A repeat is refused by a word match, against the wrong parent.** `potter/validators.py::lost_ideas` fingerprints a lost arm against the prior round's head, not the arm it was made from, and `detect_invariants` refuses a proposal at 0.70 word overlap (`domain/candidate_diff.py::IDEA_MATCH_REJECT`). cv1 took the same match off L1's panel and reads each edit against its own `parent_ids` there; the refusal still does neither. Root: an edit's identity is its delta from its own parent. Keys: P.

Under R29:

- **No offline leg shows a solver without a trace.** The offline world always files the solver's reasoning apart, so potter's reply transcript (`panels.py::_run_said`, `MODEL REPLY`, cv1 link 2) stands on no gate. Root: the world's solver declares whether it keeps its reasoning apart, and one leg keeps none. Keys: potter's fingerprint if the leg joins it.

## Symptoms

- `promptpotter/application/optimizers/potter/validators.py:183`: a lost arm is read against the prior round's head; wrong wherever the line was re-elected or the arm came from another parent. Read in the code, not reproduced. Root: R27, first row above.
- `promptpotter/domain/candidate_diff.py:77`: its own comment says the fingerprint sits at chance on `changes_description`, yet a refusal rests on the same word match over added text. Root: same.

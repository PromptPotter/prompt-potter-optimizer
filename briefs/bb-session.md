# bb-session: move N4, one run context (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N4**, § 7's hub rows for `run_observers.py`, `runner/entry.py` and `bench/cycle.py`, § 8's rows
mapped to N4, and § 10 item 4. N3 has landed: a member reaches the run only through the contract's face, so
your carriers change behind that face, not in member files.

**The root.** One run context at two spans: a `Launch` and an always-bound `Session`. Today
`session.state` holds launch-span fields (`clock`, `control`, `flight`, `held`, `observers`) beside
cycle-span ones (`scoring`, `filed_basis`, `resumed_from_round`, `human_intervened`). A fork is a new
`Session` that inherits the launch set. `RunObservers`' three concepts go to their owners, and the
projection roster completes by registration. `infrastructure/run_scope.py` keeps only what a send reads
under the run, not a second run context beside `Session`.

**Two links:**
1. **Types down.** Declare `Launch` and `Session` and move the contexts' declarations out of `bench/cycle.py`.
   Measure first (§ 10 item 4): report `type_cycles` and `ladder_edges` after link 1 alone, against BU's
   "17 cycles close".
2. **Carriers out.** The 116 parameter sites read the one context. `run_observers.py` goes, and an
   unbound session's address stops being two empty strings.

**Rows this root closes** (debt doc): "An inner run's spawn is read off the ambient scope" (its field; N11
does the imports); "A cycle's export skips a lost bank"; "An unbound session's address is two empty
strings"; `arm_spend_book` in "A nested spend book is wired beside its cell" (N10 does `_ENCLOSED`); and
"The default route is read live per call" (area 08). For that last one, the run context carries the
route the run pinned (`schema.default_routes`), so `bench/llm_call.py::_merged_config` reads it, not
`registry.default_routes()`. Name each row you close or leave, with its re-test.

Owns: § 4 N4's file set, plus `bench/llm_call.py::_merged_config`, the tests and docs of all of these,
and the `scripts/gate.py::_LADDER`/`_LADDER_KNOTS` rows that name its files (for example the
`initialization/session.py` knot). `s2-derived` owns the rest of `gate.py`.
Running beside you: `s2-creates` owns `store/measurement_archive.py` and `store/io.py`'s
`stamp`/`stamp_of`/`take_lock`. `bb-splits` (N14) re-points `domain` imports in some of your files, so
leave those import lines as they are unless your root moves them. `s2-derived` (T1) owns
`scripts/offline_run.py`, and `s2-guards` owns `tests/test_{security,identity}.py`.

No wipe, no re-key: equals-main shows decisions and requests unmoved for every leg, and every
`behaviour_keys.json` digest is unmoved. If a digest moves, stop and report which name moved it.

Done when:
- `git grep -n "run_observers\|RunObservers" -- promptpotter` is empty;
- `type_cycles` and `ladder_edges` are reported after each link and set in BASELINE;
- the package lines are given against ≈ −400;
- the full gate is green and equals-main is unmoved.

# bb-inner: move N11, L4 is a door (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N11**, § 3's `[N11]` line, § 7's hub rows naming N11, § 8's rows mapped to N11, and § 10's
items naming it. N4–N10 have landed:
- a run reads one context;
- its end is one value;
- the store has one append door;
- one resolution is bound by INIT;
- a cycle is one fold;
- a pass has one driver;
- a launch is minted once.

**The root.** An inner run is reached through the runner from below it. `runner/inner/` holds the
spawn, the tasks and the transcript, while bench and init import it:
- `bench/node_context.py::BenchTarget._inner_run` finds a cell's sandbox through `run_scope().spawn`;
- `initialization/scoring_scope.py::session_scope` builds `inner_spawn_of` itself.

Move `runner/inner/` to `application/inner/`. Make the spawn a keyed field the runner hands its
session, never an ambient read below it, and make the transcript read go through the store.
`inner_campaign_id`'s inputs do not change here: that rides W.

**Carry these rows** (the debt doc's rows riding N11):
- (area 01, w11-runner) "An inner run's spawn is read off the ambient scope, so bench and init import
  `runner/inner/`". Re-test: `git grep -n "^from promptpotter.application.runner" --
  promptpotter/application/bench promptpotter/application/initialization` is empty.
- (area 02, bb-store) "A sandbox's campaign store names one hop at any depth". Re-test: a depth-2
  sandbox's trail line names both hops.
- (area 02, bb-store) "`run_scope.py` types six handles that import it back". Cut the scope to its seven
  fields. Re-test: `type_cycles` names no row from `run_scope.py`, and the `run_scope.py -> llm/` ladder
  edges go.
- The gate's knot "L4 is no door" goes.

Owns: § 4 N11's file set, with its tests and docs. § 4's `connectors/promptpotter.py` is a stale
citation: no such file exists at BASE (it went at 042779acf). The transcript read it means is
`runner/inner/transcript.py`, already inside `runner/inner/*`. W later owns `inner/spawn.py`'s `inner_campaign_id` and
`maintenance/landing.py`'s retired rows, so add nothing to either beyond the move. Running beside you:
- `bb-mint` owns `initialization/open_cycle.py`: change only its import lines there and the line that
  hands a session its spawn. It changes the one mint call in `spawn.py`.
- `bb-walk` changes call lines only in `bench/node_context.py`.
- `bb-cycle` touches none of your files.

No wipe, no re-key: equals-main shows decisions AND requests unmoved for every leg (potter/l4 above
all), `--derived` is unmoved, and every digest is unmoved. If one moves, stop and report it with the
leg; do not re-key.

Done when:
- `runner/inner/` is gone, and `git grep` shows no ambient spawn read (name the command);
- the three rows' re-tests pass;
- equals-main and `--derived` are unmoved for every leg;
- the package lines are given against ≈ −200, with `type_cycles` and `ladder_edges`;
- the full gate is green.

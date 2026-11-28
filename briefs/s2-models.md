# s2-models: Stage-2 move E1, one model catalogue (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec:
`briefs/stage2-edges.md` § 5 row **E1**, its § 2 model concept, and the rows its § 7 maps to E1.

Settled by the operator (2026-11-28): **a host-edited model catalogue**, laid row by row over the shipped
rows, so that "model C is out" needs no release. The design found that prices and capabilities are
already fetched. What a release holds today is `registry.py::_MODEL_PROFILES` (7 rows) and the default
routes. Those become shipped catalogue rows, and the host's file (a SURVIVOR install row with no
predecessor, so no migration) lays over them.

Root: a model sits in five tables across three scopes. Make it one catalogue row, read through one door.

Two run-data kinds go, per § 5: the per-workspace snapshot (refetched) and the override file. Name both
in the commit body. The override may hold a host's edits, so report exactly which store path holds it.
The orchestrator counts it on the box before landing.

Owns: E1's file set in § 5, except `bench/llm_call.py`. That file is `bb-fence2`'s, running beside you, so
leave its one pinned-route line and file it as a line. Also owned: the tests and docs of these. Running
beside you: `bb-fence2` (optimizers, the contract, `bench/`, `scoring/` row modules, `intelligence/`,
`scripts/gate.py`, `scripts/offline_run.py`, `infrastructure/llm/json_parse.py`), `s2-reads1` (reads,
CLI, admin bot, `types.generated.ts`) and `s2-measure` (read-only).

No re-key expected, since no member imports `registry` or `capabilities`. Equals-main judges that.

Done when:
- Adding a model is one row in the host's file, with no code change. A test shows a host row overriding a
  shipped row and a new host-only model being offered.
- `_MODEL_PROFILES` and every other model table outside the catalogue are gone.
- The full gate is green and equals-main is unmoved.
- The size is reported against § 5's +260/−170.

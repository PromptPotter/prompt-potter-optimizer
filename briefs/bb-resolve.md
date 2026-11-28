# bb-resolve: move N9, one resolved run (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N9**, § 8's rows mapped to N9, and § 10's items naming it. N4 has landed: a run reads one
context (`session.py::Launch`, `Session`), so the session's binding has one home to go to.

**The root.** A run is resolved in pieces. The session's binding moves to `initialization/wiring.py`.
The served shapes leave the resolver (`pipeline_responses.py`, `config_map.py`). Validation moves into
`domain/pipeline_parsing.py`. What a run is configured with becomes one resolved value, read by every
entry point. Field changes ride W, not you.

Owns: § 4 N9's file set (`pipeline_resolve.py`, `pipeline_responses.py`, `config_map.py`, `path_patch.py`,
`initialization/wiring.py`, the `datasets/` readers and editors it lists, the `domain/pipeline_*`,
`search_point`, `campaign_config` and `layer_fold` modules), with their tests and docs. Running beside you:
- `bb-store` (N6) re-homes `store/dataset_access.py`. Edit it only where your root needs it, and name
  each such edit in the commit body; the orchestrator resolves it over N6's move at landing.
- `bb-stop` (N5) owns the runner and `run_stop.py`; one line of `bench/line.py` may be shared, so name it.
- `bb-keyset` re-points `domain.sample`/`scoring`/`spend` import lines in your files: leave those lines.

No wipe, no re-key: equals-main and `--derived` show nothing moved for any leg, and every digest is
unmoved. N10 waits for you (chain N9 → N10).

Done when:
- one function resolves a run, and the five entry points read it (name each);
- `pipeline_resolve.py` serves no shape;
- the package lines are given against ≈ −450, with `type_cycles` and `ladder_edges`;
- the full gate is green, equals-main and `--derived` are unmoved.

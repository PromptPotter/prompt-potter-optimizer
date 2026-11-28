# bb-fence2: move N3, the member fence (cloud · Opus); lands with bb-fence's link 1 as one re-key

`briefs/common.md` and `briefs/bb-shared.md` bind you. Spec: `briefs/backbone.md` § 4 row **N3**, and
`bb-shared.md`'s member fence. The fence was **revised after bb-fence's census**, so follow the revised
list exactly. bb-fence stopped at link 2 with six cuts. Read its report:
`git show origin/out/bb-fence-report:report.md`. Its census table is your starting holder list.

**Start:** branch `arc/bb-fence2` off `origin/release/next`, which now carries N0 (the ladder,
`gate.py::_LADDER` and `_MEMBER_FENCE`), N1 and N12. Then cherry-pick bb-fence's link 1,
`git cherry-pick origin/arc/bb-fence` (`0c07996`, the bound-name key). It is proven, so keep it as your
first commit. Your arc is link 1 plus link 2, and the orchestrator lands it as one commit, one re-key.

**Link 2, the fence.** Members' imports past the fence: 70 lines at the base (bb-fence's Done grep).
Remove every one:
- **The face:** `NodeContext`, `RoundContext` and the reads members use become Protocols in the contract,
  with `bench/node_context.py` as the implementation. `bench.llm_call` and
  `bench.resume_and_fork.replayers` go through it too. So do `append_record`, `run_scope`,
  `inner_sandbox_store` and the telemetry members read: each becomes a method of the face. `StopLoop` is
  a `domain/stop.py` type, and `SelectedOptimizer`'s type moves into the contract.
- **Code only potter reads comes home:** `scoring/row_policy.py` → `optimizers/potter/row_policy.py`;
  `scoring/selection.py` → into `optimizers/potter/election.py`. Its other readers are tests only:
  re-point them.
- **Pure modules ranked G, in place,** as the fence lists them: `intelligence/rasch.py`,
  `intelligence/adaptive_queue_mechanism.py` and `scoring/row_diagnostics.py`. Move
  `bench/round_analysis.py` to `scoring/round_analysis.py`: it imports only `domain`, `shared` and G.
  Update `gate.py::_LADDER` and `_MEMBER_FENCE` to place them.
- **Types to `domain`:** `mask/backprop.py::ForkDecline`, and
  `infrastructure/llm/json_parse.py::OptimizerPromptParseError` (into `domain/failures.py`).
- `infrastructure/store/io.py::parse_bounded` moves to `shared/` if `shared` may import `yaml` (check
  deptry and the layer `CLAUDE.md`). Otherwise capo reaches it through the face.
- `intelligence/indexes/axis.py` imports `indexes/sample.py`, which imports the store, so it is not pure.
  Split the pure half a member reads into rank G, or route the read through the face. Decide along the
  root and name the choice.
- `config/prompt_blocks.py::PackShelf` is a `config` type, which is allowed. Add nothing for it.
- **The toolkit keys its readers.** `offline_run.py::unrun` keys only a built-in's own package files, so an
  edit to `optimizers/{paper_templates,descriptors,fence}.py` or `optimizers/variation/` keys no built-in
  (bb-fence's symptom). Key each toolkit file under every built-in whose run imports it.

Re-point the example plugin. The debt row "The plugin contract is spread over seven modules" (area 09)
takes the Re-test "the example imports nothing under `bench/`, `runner/`, `initialization/` or a
built-in's package". Close it if that holds.

Owns: § 4 N3's file set plus the modules named above, their importers' import lines,
`scripts/gate.py`'s `_LADDER`/`_MEMBER_FENCE` entries for them, `scripts/offline_run.py`
(`_unvouched`, `unrun` and their callers), `assets/behaviour_keys.json`, `examples/optimizer-plugin/**`,
and the tests and docs of all of these.

Re-key: one, link 1 plus link 2. Name each built-in's key old→new against `89e4cd808`'s keys
(capo `dd2cbe49`, capo-pobb `aa34d581`, gepa `e5baf392`, levi `7e01db8e`, potter `046c15c6`). Equals-main
must show decisions and requests unmoved for every leg. potter/l4's outer requests may move only by
quoted inner-campaign ids, as bb-fence showed.

Done when:
- bb-fence's Done grep shows only fence-allowed modules: 70 lines → 0.
- `ladder_edges` falls by the member edges (68 at the base), set to the measured count in BASELINE.
- The rename probe still moves no key, and a toolkit edit on an unrun line moves the keys of the
  built-ins that import it.
- The full gate is green and equals-main shows decisions and requests unmoved.

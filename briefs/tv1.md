# tv1: a run's trace leaves only where the operator said so

You are chain **tv1**. Root: **what leaves the machine is switched on by name, never by a leftover** (file it in the ledger under the next free number unless a root there already says it). Read `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`), `docs/operations/access-model.md`, `infrastructure/projections/trace_sender.py` and `trace_viewers.py`. This stub wins over all.

- **Model: Opus. BASE: `1d2eb140b`** (`origin/release/next`): `git fetch origin release/next && git checkout -B arc/tv1 1d2eb140b`.
- **Seen on the desk, 12-24:** an install whose `.env` still held two Langfuse keys and a cloud host from an integration long gone made `Langfuse.configured()` true. Only the missing package kept its runs from being sent. With the
  `observability` extra installed, every run of the host account, dataset rows included, would have gone to a cloud service with no one having switched it on. An old `LANGFUSE_ENABLED` in that file was read by nothing.

## Links, one commit each, `wip/tv1` after each
1. **One explicit switch.** One setting names the viewers a run's trace is sent to (none by default); keys and URIs alone switch nothing on. No default host: an address is stated, or the viewer refuses at start with one sentence. A named
   viewer that lacks its package, keys or address says so **at the run's start, by name**, and the run goes on; keys without the switch say nothing. No reader of the old names.
2. **Rows that may not leave do not.** Some datasets are usable here but may not be passed on (their licence field says so or states none). Read how a dataset declares its licence today. If there is a field, a dataset without a licence that
   permits it sends its trace **without row text** (ids, scores, costs and prompts stay; a prompt that embeds rows is row text), and the trace says what was left out. An L4 outer run carries its inner datasets' rows: the inner dataset's
   rule holds for them. If no field exists, add none: file the row with what it needs and stop this link.
3. **The stale line says why.** The feed prints "the Langfuse trace could not take line 9; it is stale until its next write" while the reason sits in `detail.reason` alone. The line a person reads carries the reason in plain words.
- The CLI's `send-traces`, the API, the webapp and `/potter-run` ask the same one gate (five entry points). `.env.example`, `deploy-linux/` docs and the manual state the switch.
- **Proof:** no network call anywhere. A probe with keys and no switch builds no viewer; with the switch and no package, one sentence and a finished run. Full gate `--py --web --against 1d2eb140b`; no optimizer digest may move. A test only
  where it guards a silent loss: "keys alone send nothing" is one. No migration code, no paid call, no xdist, no WSL gate, never `--no-verify`, no new dependency.
- **Push:** `wip/tv1`, `arc/tv1`, `out/tv1-report`, under 70 lines.

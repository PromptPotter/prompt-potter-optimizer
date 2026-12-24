# tv1 — a run's trace leaves only where the operator said so

**Land `arc/tv1-2` (`492f637`)**, not `arc/tv1`: the same two links, with the CHANGELOG's Unreleased entry folded into link 1. Links 1 and 3 are done; link 2 stopped as briefed. Base `1d2eb140b`; `origin/main` is of Fri Dec 18 12:00:05 2026 +0100.

| Link | Commit | `promptpotter/` | Tests | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| 1 one switch | `e1fb962` | +60 / -41 | +18 / -0 | 16779 → 16797 | 228 → 229 |
| 2 rows that may not leave | none | – | – | – | – |
| 3 the stale line says why | `492f637` | +8 / -9 | 0 | 16797 | 229 |

**Link 1.** `Settings.TRACE_VIEWERS` (`langfuse`, `mlflow`, comma-separated, empty by default) is the one gate, `trace_sender.py::named_viewers`, for a run's own sends at every entry point and for `send-traces`. An unknown name refuses at load. `LANGFUSE_HOST` has no default.

**Link 2.** No dataset definition has a licence field; only some READMEs mention one. None was added; the row is filed under R39. **Row text still leaves with a trace once a viewer is named**, an L4 run's inner rows included.

**Link 3.** The line ends in its reason. `detail.reason`, which nothing read, is gone.

**LEAN: missed.** `promptpotter/` is net +18 lines: the switch, the readiness refusal and the host check on a run's own sends. BASELINE raised for `package_lines`, `settings_env`, `test_files`, `test_lines`, `test_facts`.

**Fact added:** `tests/rules/test_trace_sender.py::test_keys_alone_send_nothing`. Its loss: prompts and rows sent off the machine silently, past recall.

**Probes** (offline world, a stubbed extras check, no network; not committed):
- Keys and host, no switch: no viewer built, run finished.
- Switch, no host: one sentence at ledger line 5, run finished.
- Switch for both, no package: one sentence per viewer, run finished.
- Not probed: a real send to either viewer, and a non-host account's run.

**Gate.** `--py --web --against 1d2eb140b` at `d480782` (`arc/tv1`): 32 checks green, equals-main unmoved. `arc/tv1-2` differs from it by the CHANGELOG line alone and passed `--changed` (22 checks), not a second full gate. `--digests`: base and tip identical.

**Holdout:** no hunk in the journeys, `offline_run.py`, `gate.py` or `gatehouse/`. **Wipes:** none.

**Decided in-run**
- A run's `Running` line starts a send, so a missing setting is said at the start and a resume catches up sooner.
- An account whose runs stay is told of no viewer.
- `send-traces` reports a refusing viewer and goes on to the next; it used to stop.

**For the operator:** an install that sends today through its keys sends nothing after this lands until `TRACE_VIEWERS` is set, and Langfuse cloud users must also state `LANGFUSE_HOST`.

## Rows closed

None.

## Rows to file

Already in this chain's ledger hunk, under the new root **R39 · What leaves the machine is switched on by name, never by a leftover**:

- **A trace carries the rows of a dataset that may not be passed on.** Full text in `docs/specs/code-debt-cleanup.md` § R39. It needs the operator's word on the field and on each shipped dataset.

## Symptoms

- `promptpotter/infrastructure/store/read_model.py:1233`: a projection's fault is said once while it is held, so a viewer that fails at the start and later fails for another reason files only the first. Suspected root: the dedupe keys on the projection's type, not on the fault.

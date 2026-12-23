# nm1: no data is ever migrated

Base `58541eb64`, tip `14f1f3371` on `arc/nm1`. origin/main: Fri Dec 18 12:00:05 2026 +0100. The brief is done.

| link | commit | `promptpotter/` | tests |
|---|---|---|---|
| 1 landing | `a103952b6` | +111 −8,054 | +36 −28,927 |
| 2 generated files | `14f1f3371` | +1 −17 | +103 −0 |

- `package_lines` 116,050 → 108,094 · `test_lines` 17,524 → 16,733 · `test_facts` 239 → 226. Over `promptpotter tests webapp`: 211 files, +251 −36,998.
- The ceilings in `scripts/complexity_ledger.py` still stand at the base's counts; lower them at the landing.

**Proof.** `gate.py --py --web --against 58541eb64`: 32 checks green, every leg's decisions, requests and derived files UNMOVED. `--digests` equal at base and tip. The landing key moved `df6608f60ed0cc25` → `be3828711efb0025`.
**By hand**, on a root written by v0.9.2's own code (taken before the docs edits; the landing code is unchanged since): entry, dry run and `reset` are each refused by one sentence naming `land-data --reset`; that command dropped 25 run files and landed; user, tokens, grant, terms, money and upload were byte-identical; the user signed in and a campaign ran.

**Survivors, v0.9.2 → base.** No shape holding access moved, so nothing stopped. Unchanged: users, API keys, tokens, terms, grants, charges and 14 others. Moved: model catalogue (one added field, still loads); dataset definition and origin.
**Needs a person before the box lands:** an account's dataset whose `dataset.yaml` still says `campaign.scoring` refuses the reset, by name, with nothing written. Hand edit: `scoring.per_sample` → `evaluator.fitness: clamp(<text>)`, `scoring.per_cell` → `evaluator.objective`. Kept as a survivor because your Keep list names a user's own datasets.

**Fact added:** `tests/rules/test_matchers.py` (3 facts), the known answers that sat in `function_verdicts.py`. A matcher grading otherwise files a wrong number silently; no other fact held it.
**Guard gone with the verdicts file:** nothing now refuses a matcher edited without raising `Function.revision`, or a closure id computed otherwise.

**Decided in-run**
- `data-root.generated.json` has a reader (the release checklist diffs it): kept, same document, one line a row, 10,829 → 88 lines.
- Caches are kept where they load and dropped by row where not; the reset does not wipe them.
- A file no row names still refuses a reset.
- `roadmap.md` edited in one place (the box landing), as the brief asks.
- Holdout untouched; `scripts/gatehouse/graph.py` and `python_tools.py` lose only the `step-homes` check.

Wipes: none run on real data. Paid calls: none.

## Rows closed
- A step reads the disk past its tree's listing (R18, now DONE)
- The step does not derive the 0.75 form's value set, unit or `hit.reads_right` (R32)
- A translated fold has no `hit` level and no keyed `node_recall` level, and its lock files no bound `n` (R32)
- The `b1b:` step home holds no kept campaign's verify or held-out ack and no mint override (R32)
- Two step facts rebuild older run data from today's run (R29)
- No step home holds a kept `resolve-origin` answer (R29)
- A stream resumed past a shortened ledger is held by no leg (R24)

## Rows to file
- **A stream's `landing` cursor guards nothing** (nm1, 12-23; R24): no landing rewrites a ledger now, so the landing in `event_stream.py::CycleLedgerTail`, `ProjectionEnvelope.landing` and `landed.py::landing_of` compares a stamp that cannot matter; the holdout asserts it (`served_leg.py`, `offline_run.py`). Root: the cursor is `since` alone. **Re-test:** `git grep -n landing_of -- promptpotter` prints nothing.
- **`reset` and `land-data --reset` drop the same run data** (nm1, 12-23; R18): `reset --all-tenants` is the second door on a root of this key. Root: one verb. **Re-test:** one verb drops run data.

## Symptoms
- `tests/journeys/served_leg.py:2028`: a comment cites `steps.py::_arm_unknown`, now deleted (holdout, not edited).
- `docs/operations/gate-readings.md:242`: a dated reading names the deleted `test_landing_steps.py`.

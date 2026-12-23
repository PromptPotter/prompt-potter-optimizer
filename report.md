# r24k: a read row names what it folds, once

All four links built. **`arc/r24k` = `5954e9258`**, four commits. BASE `eb88f9824` (`085dd0e08` + `c3f35f463`).
`origin/main`: Fri Dec 18 12:00:05 2026 +0100. `wip/r24k` ends on the same tree. `085dd0e08` is no ancestor of
`release/next`; the stub overrides that check.

| link | commit | `promptpotter/` | tests |
|---|---|---|---|
| 1 three subject versions return one `FoldedLogs` | `3985e2b` | +112/-56 | 0 |
| 2 `ReadParams.folds`; the envelope stamps it | `48bf27a` | +93/-126 | +2/-2 |
| 3 every once-answering row declares | `b457690` | +97/-82 | 0 |
| 4 the command's wait reads its row | `5954e92` | +26/-14 | 0 |

- **LEAN: missed.** `package_lines` 114638 -> 114688 (+50): the type and the rows' declarations. BASELINE is raised, with
  its reason. `piece_edges` 367 -> 366. `test_lines` 17524 and `test_facts` 239 unchanged.
- **Facts added:** none. **Wipes, steps:** none.
- **Tip gate** (`--against eb88f98`): 33 checks, 1 red, `test_a_waiting_send_names_holds_that_were_open`, which wave-6
  names as red at base. equals-main: 107 lines, none moved; 5 capo legs (`gated`, `interrupted*`) print `derived UNMOVED` alone.
- **Per-link gates:** `--changed` on links 2 and 3: 30 checks each, that one red. Link 1's ran before its last fix (below); on the
  final commit only `faults`, `surface-ledger`, `layering`, `doc-claims` and `mypy` re-ran, green. Link 4 is the tip.
- **Digests:** the estimator and all five treatments equal base. Landing key `9a4e58f35a06b620` and `SERVED_CONTRACT`
  `7df6e3e7a18aba7c` did not move.
- **Re-tests:** hand-built validators 6 -> 0; rows declaring neither `folds` nor `hashed` -> 0 (fails at import);
  `_at` calls per evidence subject 2 -> 1.
- **r24l's two needs are met:** `framing="hashed"` stays beside `folds`; `ReadParams.enveloped` awaits async rows.
- No file under `application/{optimizers,scoring,runner,bench,inner}/`, `assets/optimizers/` or `domain/l4/` imports a
  file of the set.

**Decided in-run**
- `machine_version` moved to `hierarchy_listing.py`: `jobs/` may not import the type.
- The feed's `account` also moves on a Start's stage, and a listing's validator on any offered definition's edit
  (Decision 2).
- The envelope's body is JSON bytes: the audit's null answer would otherwise read as "unchanged".
- The probe ran on a paused-and-resumed campaign in the test world, not on the `potter/resumed` leg's home.
- Two ledger hunks are in link 2, against the brief's rule 2: `doc-claims` refuses the two symbols it deletes.

## Shared defs touched

`hierarchy_listing.py::{store_version, account_version, entries_version}`, `cycle_reads.py::feed_versions`,
`read_params.py::{_LeafServed, HierarchyParams, HierarchyStepsParams, HierarchySubtreeParams, EvidenceParams, DatasetCellsParams}`.

## Census (a): the parts

| version | stamped | files | unmarked (read by) |
|---|---|---|---|
| `store_version` | campaigns, or each named one; the store's and account's dirs; the archive home (`store_roots`) | each named definition's (`definition_logs`) | a name no tier holds; each holding job's id with its producer's liveness and beat (`run_state.py::producer_stamps`) |
| `account_version` | account state, drafts and account dirs | each offered definition's | a name no tier holds; each held draft's Start stage (`draft_starts`) |
| `machine_version` | the jobs dir | none | holding job ids; `admission_closed` |
| `entry_logs` (was `entries_version`) | both of the first two | both | both; the reader's id and kinds moved to the envelope |
| `CellsScope.folds` | the leaf's store, or its campaign | its definition's | a name no tier holds |
| `CommandParams.folds` | none | the command log, the box log, each launched cycle's ledger | the command's status; each job's `in_flight`; each cycle's producer |

`capacity` and the throttle bound had left `machine_version` before BASE. `ray_validator_parts` went: the envelope's
serving process covers a deploy.

## Census (b): the 40 rows

- **`folds` (10):** command, hierarchy, hierarchy-steps, hierarchy-subtree, cycle-dashboard, cycle-round,
  cycle-round-audit, evidence, archive-datasets, dataset-cells.
- **`hashed` (27):** me, bulletins, user-settings, api-tokens, quota-status, coupon, activity, active-session,
  machine-status, optimizers, library, backends, backend-health, cycle-files, cycle-file, head-to-head-price, draft,
  draft-start-preview, campaign-pipeline, cycle-fork-preview, config-map, campaign-storage, workspace-storage, datasets,
  dataset-pipeline, answer, origins. Each reads the network, a clock window or the environment, or is in doubt.
- **Not once-answering (3):** cycle-export (a file); cycle-events and feed (streams).

**(c)** `VALIDATED_READS` has one reader, `webapp/lib/api/reads.ts:69`.

## Throwaways, base and tip

Feed frames by subject, equal at both:

| write | frames |
|---|---|
| nothing | none |
| a ledger append | store |
| a command filed | account, store |
| a draft saved | account |
| a definition edited | account, store |
| a producer holds | account, machine, store |
| a producer killed | machine, store |

Per GET row: the statuses are equal, and bodies are equal but for random ids; the tip never answers 304 where base's body
had moved; no 304 of a `folds` row ran a build. The rows base sent no ETag now answer 304 while unmoved.
**Not exercised:** `draft` (asked with an unknown id, 422 at both), the POST rows (the browser sends them no tag), and
`backend-health`'s 304 (its body moves per ask).

Link 1's first build failed `faults`: `definition_logs` dropped a name no tier holds, which base's version stated. The
name is now an unmarked fact. The frames above are from after that fix.

## Rows closed

- **A read row names no log it folds** (the lander strikes it).
- **A `Validated` hands its body what it located** (struck in link 2).

## Ledger hunks

In link 2: the row above deleted; the row "A follower reads with the host's whole `Stores`" re-pointed from
`entries_version` to `entry_logs`.

For the lander, in "A change is found by a stat walk on a clock, never announced", replace the Root sentence with:
"Root: each fact a read folds that no write marks (`hierarchy_listing.py::FoldedLogs.unmarked`: a producer's liveness and
beat, a Start's stage, the holding jobs and `admission_closed`, a command filer's death, a job's `in_flight`) gets a
write, and the streams wait on the rows' `logs`."

CHANGELOG, Changed: "**A read asked again answers "unchanged" at every door's row**, so a page left open re-downloads only
what moved."

## Rows to file

- **`Stores.stamps` has no caller** (r24k, 12-23; R24): `infrastructure/store/stores.py::Stores.stamps` spells the roots
  `hierarchy_listing.py::store_roots` now names, a second copy of one list. It lay outside r24k's file set.
  **Re-test:** `git grep -c "def stamps" -- promptpotter/infrastructure/store/stores.py` prints nothing.
- **The generated list of revalidated reads names every JSON read** (r24k, 12-23; R24): `VALIDATED_READS` and
  `webapp/lib/api/reads.ts`'s `tagged` branch tell nothing apart but the file and the streams. Root: every JSON read is
  asked with its tag. **Re-test:** `git grep -c VALIDATED_READS -- webapp` prints nothing.

## Symptoms

- `application/jobs/interlock.py:61`: its docstring cites `machine_status.py::machine_version`, now in
  `hierarchy_listing.py`. The brief forbids opening the file.
- `scripts/gatehouse/doc_claims.py`: that stale citation in a docstring passes `doc-claims`; suspected root: it reads
  docs, not docstrings.
- `application/evidence/read.py`: an evidence validator covers no definition or lens config, at base as at the tip.

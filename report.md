# r30m · one weight over what a process keeps of its files

Base `d385f6fad` (`arc/r30l`); `origin/main` at Fri Dec 18 12:00:05 2026 +0100. One link: `5d422cb68`.

**Size.** `promptpotter/` +212/-237; test code +0/-0. `test_lines` 17531 → 17531, `test_facts` 239 → 239, `package_lines` 115059 → 115034. LEAN: yes. No fact added, no step, no wipe, no paid call.

**What changed.** The three caches are one: `read_model.py::_KEPT`, least used first, past `KEPT_MAX_BYTES` (64 MB of file bytes read, plus 32 KB an answer). A file that leaves takes every answer standing on it. `derived` names its files (`of=`). `DERIVED_MAX`, `LEDGER_INDEX_MAX`, the sixteen spared tails and `MeasurementArchive._open` are gone; the missing pin is `_LIVING`, one tail per key while any holder has it.

**Proof**

| | base | tip |
|---|---|---|
| journeys, peak MB (3 runs) | 817, 835, 832 | 527, 515, 518 |
| journeys, wall s (base and tip side by side) | 216, 189, 189 | 221, 197, 194 |
| server, 256 URLs, second pass s | 7.3, 7.3, 7.4 | 7.4, 7.3, 7.6 |
| server, MB after it | 292, 299, 293 | 300, 300, 295 |
| full-pool workers over 400 MB at their end | 446-500 | 425-485 |

- Journeys wall: about 3% higher. The server does not move.
- `gate.py --py --against d385f6fad`: 27 checks green; no leg moved, on decisions, requests or derived. `--digests` equal.
- **The first full gate was red**, two spend facts (`test_landing`, `test_priceless_bound`): a filed bill read as nothing spent. Cause: `_CheckpointedTail._seat` took the held folds before a refresh that can restart them. The base has it too, hidden by its sweep of absent files. Fixed here.

**R29's worker row: re-worded, not struck.** What a worker keeps alive IS these caches: dropping them takes live blocks from 2.96M to 0.84M (tip; 0.72M in a worker that ran one light leg). But its resident set falls only 10-20 MB, because pymalloc holds 340 MB of arenas for 87 MB of live bytes. So its re-test still fails.

**Decided in-run**
- 64 MB: the two former 32 MB caps summed. One probe run each: 32 MB peaked at 375 MB, 64 MB at 484, base 811, no invariant red.
- The archive's in-process lock went; `io.py::write_lock` serializes appends.
- My first bulk edits ran through scripts, before a repo hook told me to use Edit.

**Owed:** the journeys' Windows CI reading.

## Rows closed

None in the ledger. r30l's "A process keeps 4096 derived answers of any size" is not to be filed: this link closes it.

## Rows to file

Replaces the R29 row of the same title:

- **An offline-run worker keeps what its legs held** (evj landing, 12-18; read by r30m, 12-23): each pool worker grows from about 155 to 425-485 MB across its legs, so the check's peak tracks leg count and leg order (Windows CI 1,233 MB on 12-05, 1,819 on 12-18), and the cap's base was re-read at the landing (`scripts/metering.py::_OFFLINE_RUN_BASE_MB`). `RamBudget.offline_run_children` sizes the pool as free memory over the slope alone, blind to the base and the growth. What it retains is the read model's kept files and answers, which r30m bounds by one weight, for a server too; a leg's do not die with it. Dropping them returns 10-20 MB: pymalloc keeps 340 MB of arenas, 87 MB of it live (Linux). Root: a leg's state dies with its leg, which only its process's end returns to the machine. **Re-test:** a worker's commit after its last leg is within its first leg's.

CHANGELOG, one line for r30l and r30m: "A server that stays up no longer keeps every ledger and answer it has read."

## Symptoms

- `promptpotter/infrastructure/store/read_model.py:222`: the weight counts file bytes read, not the memory their folds take. At base, 32 MB of archive files held about 140 MB. Suspected root: none worth a row; a true size needs the per-call walk the brief rules out.

## Census (base, the 102 leg roots read in one process, `tracemalloc`, 3492 entries)

"MB" is what dropping that kind freed. Shares are of the 3492 entries. The tip keeps each key; what changed is `of=`, the files the answer stands on.

| kind | entries (share) | MB | key at base | signed at base by |
|---|---|---|---|---|
| dataset_sheet | 1032 (30%) | 30.9 | bank dir, dataset key, evaluator | its answers' addresses |
| walked_rows | 856 (25%) | 11.2 | archive dir, evaluator, cells | the cell files |
| spend | 383 (11%) | 188.3 | book path, root cycle, line | each ledger's money view, and the book's |
| runs_with | 257 (7%) | 1.6 | root cycle's directory | what it resolves from |
| judging_ruler | 187 (5%) | 0.5 | ruler path, scope, reach, excluded, n_min | the reach's version |
| evidence_answers | 119 (3%) | 0.1 | campaign directory, subject | the files read |
| evidence_subject | 118 (3%) | 17.0 | campaign directory, subject | the files read |
| bank_keys | 112 (3%) | 2.2 | path | the file |
| rates | 103 (3%) | 2.1 | rates path | rates, bundled and catalogue files |
| dataset_hard_samples | 102 (3%) | 11.8 | ruler path, scope, dataset hash, thresholds | the reach's version |
| model catalogue | 102 (3%) | 1.8 | host catalogue path | the catalogue files |
| model_capabilities | 102 (3%) | 0.2 | path | the file |
| line_retired, definition_layer, definition_read | 19 (1%) | 0.2 | spans; path; tenant and name | spans; the file; definition version |
| archives (`MeasurementArchive._open`) | - | 139.7 | archive directory | - |
| ledger tails | - | 136.5 | path | - |
| left | - | 89.2 | | |

`spend` was the heavy one: it kept the money views of ledgers already evicted.

Recompute cost of the dearest three at base (total / mean / max): spend 6.14 s / 14 ms / 85 ms; judging_ruler 5.41 s / 29 ms / 97 ms; evidence_subject 4.29 s / 36 ms / 99 ms.

## Resident set after each journeys fact (MB, three runs)

| fact | base | tip |
|---|---|---|
| test_landing: a landing plans every file | 140, 133, 133 | 133, 133, 133 |
| test_resume: a press moves the bill | 153, 150, 151 | 150, 149, 150 |
| test_resume: a walk paused and resumed | 159, 158, 156 | 158, 158, 161 |
| test_resume: the other two | 160, 158, 156 | 158, 158, 161 |
| test_served_leg, its first fact on | 817, 831, 828 | 527, 515, 518 |
| test_spend, test_straight, test_terminal | 817, 831, 828 | 527, 515, 518 |

The served-leg legs are all read before that file's first fact reports, so its facts share one reading.

## Workers at their end (MB, whole pool, one run a side)

- Base: 174, 481, 446, 471, 500, 258, 231, 248.
- Tip: 172, 425, 448, 425, 485, 226, 250, 244.
- After dropping all three caches, the heavy ones: base 436, 411, 434, 449; tip 390, 404, 389, 433.

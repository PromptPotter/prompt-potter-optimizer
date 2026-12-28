# rt-cpu: where a run's processor time goes

Base `a963be2725`; `origin/main` at Sun Dec 27 14:26:32 2026 +0100. One link, `arc/rt-cpu` = `8685c2333b`. One 4-core Linux machine, offline world, no paid call.

**1, 2. A run** (main thread sampled, median share of three; an L4 seat is an inner run of 3 rounds)

| | potter 5×5×20 | L4, 1 inner at once | 4 at once | 14 seats, 4 at once |
|---|---|---|---|---|
| CPU s, three runs | 4.83 4.85 5.24 | 5.82 5.96 6.09 | 17.96 18.68 18.90 | 60.8 64.9 62.8 |
| inner runs / cells | – / 510 | 4 / 547 | 13 / 1,807 | 43 / 5,930 |
| CPU s an inner run | – | 1.49 | 1.44 | 1.46 |
| folding the log | 21 % | 23 % | 23 % | 24 % |
| writing log and archive | 16 % | 14 % | 13 % | 14 % |
| seat or run start, its reads | 12 % | 17 % | 14 % | 13 % |
| money: book, holds, stops | 10 % | 7 % | 8 % | 7 % |
| grading | 9 % | 9 % | 9 % | 9 % |
| race fits | 6 % | 6 % | 8 % | 9 % |
| sending, scoring loop | 11 % | 8 % | 8 % | 7 % |
| proposing, prompts | 4 % | 4 % | 4 % | 4 % |
| views | 4 % | 3 % | 3 % | 3 % |
| asyncio; other threads | 5 % | 6 % | 6 % | 5 % |
| offline world | 4 % | 2 % | 3 % | 3 % |

14 truly at once: 63.4, 66.0, 63.3 s, 1.47 s an inner run. **Growth is linear.** The profile is flat: about 10 ms a cell.

**3. The server beside one live run** (CPU s a minute)

| page | base | tip |
|---|---|---|
| none | 0.08 | not run |
| Chat | 9.4 | 8.3 |
| Dashboard | 16.8 | 15.3 |

What woke it: every ledger line, about 1,400 feed reads in 25 s for 12 sends.

**4. Memory:** 131 MB before the run, 168 at its end. Live engine objects hold 24 MB, the largest being parsed ledger lines (4.6). L4: 177 / 227 / 334–364 MB peak at 1 / 4 / 14 seats.

## The link

After telling a move, a page's feed waits out its 2 s floor instead of waking at each line to tell nothing.

Server CPU s per 25 s, uninstrumented, base and tip in turn, five each:

| | base median (range) | tip | |
|---|---|---|---|
| Chat | 3.91 (3.73–4.51) | 3.44 (3.34–3.71) | −12 % |
| Dashboard | 7.02 (6.92–7.18) | 6.39 (5.98–6.74) | −9 % |

The run's own CPU does not move. It is a modest gain on the server only; no run gets faster.

- Lines +3 −4; functions and types 0; docstring +7 words. `test_lines` 16744 → 16744, `test_facts` 234 → 234.
- A user notices nothing.
- `gate.py --changed` green. Full gate with equals-main: 32 checks, 1 red, `offline-run`: "wrote promptpotter/assets/behaviour_keys.json". The base writes the same five keys; not committed. equals-main: every leg UNMOVED.
- Digests unmoved. Wipes none. Owed: nothing.

## Next three causes

1. **`evidence` rebuilt whole every 2 s**: about a third of the Dashboard's server CPU (2.3 of 7 s; 119 ms a build). About half of that is money sums.
2. **`CampaignStore.spend` re-adds the line's whole spend**, about 7 times an inner run: 5 % of a potter run, 8 % of L4. Money arc's.
3. **`feed_versions` recomputed by every read**: about 10 % of the server's CPU with a page open.

# Appendices

## Rows closed

None.

## Rows to file

- **A Dashboard's `evidence` answer is built whole at each move of a live cycle.** `application/evidence/read.py::subject_evidence` re-reads each subject's basis (`_cycle_basis`, 47 % of the build, nearly all `CampaignStore.spend` and `_spend_to_round`), then the comparison's grader (`head_to_head.py::comparison_grader`, 21 %, of which `optimizer_manifest.py::select_optimizer` about half) and lists every spend log (`_folded`, 10 %). The money half goes with the money arc; measure again after it lands before choosing a root for the rest.
- **Each read counts every feed subject's version again.** `read_params.py::ReadParams._stood` calls `cycle_reads.py::feed_versions` for all subjects though its row folds a few (108 calls in 25 s on the Chat page, 187 on the Dashboard). Proposal: stamp a read with the versions the feed last counted. Open risk: a page's first read may be asked once more.

## Symptoms

- `application/pipeline_resolve.py` (`Resolution.evaluator`): compiled about 12 times an inner run, 2–3 % of L4. Suspected root: each reader resolves its own `Resolution`.
- `infrastructure/llm` request keys (`NodeCall.laid_keys`): about 35 calls a cell, about 3 %. Suspected root: the key is derived at each asker.

## Method and its limits

- Standard library only: `SIGPROF` at 2 ms on the main thread for shares, `process_time` for totals, thread clocks for the server's breakdown, `tracemalloc` for memory. "Other threads" is the process total less the main thread.
- Server totals in the proof carry no instrument. Breakdown figures (wakes, builds, calls) come from single instrumented runs.
- The CPU totals of the first run in each cell were sampled; some later ones were not. Shares of the third repeats at 4 and 14 seats come from runs that shared the machine with two others, so only their shares are used, not their seconds. The shares at 14 seats are at 4 in flight.
- The sampled process died with a segmentation fault in a few L4 runs. None of 13 unsampled runs crashed in the check made for it, and none of 14 sampled ones with the fault handler on, so there is no trace. The sampler is suspected; the cause is not established.

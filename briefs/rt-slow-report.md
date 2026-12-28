# rt-slow: what a person waits for, and why

Base `f57b181c7a`; `origin/main` last moved Mon Dec 28 15:51:58 2026 +0100. One Linux machine, 4 processors, the offline world (no paid call).
Homes: **small** (2 campaigns), **20** (20 campaigns), **L4** (one L4 campaign, 200 inner runs). Seconds, from the press until the page is still or
the run's first line is filed. "given" = `wip/rt-lasted` b91e098d0 at its second start, not this chain's work. Nothing is built: the trials are patches.

| What a person waits for | Home | Before | Root | After the trial |
|---|---|---|---|---|
| Open the page after a server restart | L4 | 29.0 | given | 3.2 (given) |
| Resume, until the run's first line | L4 | 21.7 | R1 | 8.8; with given 1.7 |
| Resume, until the press answers (part of the above) | L4 | 13.8 | R1 | 0.8 |
| Slowest read while one page watches an L4 run | L4 | 11.9 | R2 R3 | 1.4 |
| Open Leader, first time | L4 | 7.7 | given | 1.0 (given) |
| The campaign list, 10 pages open on a live run (median) | 20 | 4.5 | R2 | 0.27 |
| Open the page after a server restart | 20 | 4.2 | given | 2.0 (given) |
| Pause, until the run has stopped | L4 | 4.0-4.4 | R5 | not tried; its largest read 3.5, given 0.3 |
| Open Candidates, first time | L4 | 3.1 | R3, given | 1.2 (given) |
| Its history window, at every later ask | L4 | 2.8 | R3 | 0.006 |
| Server start to first answer | any | 1.7-2.1 | R6 | import alone 2.0 to 1.6 |
| Pause, until the run has stopped | 20 | 1.7-1.9 | R4 | 0.1 from the second resume on |
| Start, resume or fork, until the first line | 20 | 1.4-1.8 | R6 | not tried |
| A terminal verb before its own work (`--help` 0.4) | small | 0.9-1.4 | R6 | not tried |
| Open the page again; change campaign | small, 20 | 0.2-0.5 | none | - |
| Another pane, a candidate, a file, chat, new campaign | small, 20 | 0.1-0.4 | none | - |

40 keys typed in the chat box take 0.12 in all, one drawing a key. No act on the page made a long task; 0-5 drawings an act change nothing.

**An open page.** Every 2 s it asks all 8 of its reads again: 240 requests a minute. Server, 20 home, base then trial: 1 page left on a finished
campaign 12% then 5% (106 requests a minute); 3 pages 48% then 25%; 10 pages 99% then 94%. L4 home, 1 page: 73% then 22%. `/auth/me` never changed
and `/sessions/active` almost never, asked as often as the rest. One new line costs the list 108 ms (all 20 rows built again), 33 in the trial. The page stood
behind the log by 0.7 s (median), 2.0 at worst, on the 20 home; on the L4 home by up to 4.6, in the trial 2.7.

**A run whose cells answer at once** is all processor. An ordinary run of 4 rounds: 3.1-3.5. L4 resumed for 4 rounds: 29.7, 18.7 with R1.
**Long lives.** 14 rounds: a round goes from about 0.5 to 1.1-1.6 (potter, capo), gepa stays 0.2-0.4; memory 130 to 150-167 MB. What outgrows its subject:
R1 (every cycle at each launch), R4 (every campaign at each resume), R2 (every row at each line), the charge book (6.8 a process; given 0.6).
**Developer.** Gate 80: offline run 64 (36-39 alone), eslint 32, mypy 28. CI 2.3-3.4 minutes: gate 112, install the wheel 15, checkout 7.
Offline run: the nested L4 leg about 51, the controlled leg 25, the L4 leg forked in its walk 22 (by their files' times, side by side).

## The roots

**R1. A launch looks for dead runs by reading every cycle of the home.** 13.0-14.0 on the L4 home, 1.8 on the 20 home, first in each process.
Wrong shape: the box log already names each job not released and its producer; `reaper.py::_reap` walks all tenants, campaigns and inner trees instead.
Fix: end the cycles of the unreleased jobs whose producer is gone (`reaper.py`, `jobs/registry.py`); deletes the walk. Trial 0.13; a killed ordinary run and a
killed inner run each end on the same `producer_vanished` as on the base. Could go wrong: a job released while its cycle could not be read is never asked again,
so such a job must stay unreleased; a cycle with no job line is not seen. Cost: +47 -29, larger until `reap_orphans` takes its own scan from the new `orphans`.

**R2. The feed knows one subject, the whole store.** A line in one campaign re-asks every read of every campaign, and the list builds each row again.
Wrong shape: `hierarchy_listing.py::store_logs` names every read after the home and adds the account's and the archive's stamps to a read of one campaign.
Fix: a subject per campaign; `/auth/me` and `/sessions/active` stand on the account and the jobs; a list row stands on its campaign's version
(`hierarchy_listing.py`, `cycle_reads.py`, `read_params.py`). Could go wrong, stale first: a campaign's read that shows money or archive rows of another place
no longer moves with them, so each `ReadParams.logs` must be read for what it shows; `/auth/me` misses a release notice, which files no mark today.
Ten pages still take a processor: each builds the same answer for itself. Cost: +19 -12.

**R3. The L4 history window folds 43 inner ledgers at every ask.** 45,568 lines read again for 200 rows, since the tails do not fit in memory.
Wrong shape: `family_ray_queries.py::_page` hands `view` a new `partial` each time, so the one read that keeps its answer (`read_fold`) cannot know it.
Fix: a page asked by value through `read_fold`. Trial 2.8 to 0.006. Could go wrong: little, the answer stands on the ledger's own signature. Cost: +15 -4.

**R4. Each resume pairs the origin with every other campaign of the dataset again.** 0.09 a campaign, before the first cell; a pause waits it out.
Wrong shape: `bench/line.py::_pair_origins` says "filed once" and files all of them at every opening. Fix: pair only what the line has not filed, all when its
pass is new. Trial: 1.7-1.9 to 0.1; the first resume still pays for the missing ones. Could go wrong: another campaign whose origin pass was sent again
keeps its old pairing. Cost: +7 -6.

**R5. Closing an L4 cycle, a pause too, folds every inner ledger to add up its spend.** 3.5 in each new process. Wrong shape: `runner/entry.py::close_cycle`
reads `LEDGER_SPEND` over the inner trees, though the account's book files each inner bill on the outer cycle. Fix: read the nested part off the book, as
`search_incurred_usd` does; needs the outer round and node on the filed key, or the close to drop that split. Not tried; rt-lasted hides most of it.
Could go wrong: a sum that differs from the dashboard's, which reads the same line. Cost: unknown.

**R6. Every process imports the whole program.** A verb: 0.31 for the parser, 0.55 for the landing, which imports every optimizer and use case so that
the registries are full. A run's own process pays 0.9 of the same before it holds its job. The server also loads the MCP types (0.35) for a door most never open.
Fix: the MCP door on its first call (trial, `main.py`: import 2.0 to 1.6; +22 -4, larger); a read-only verb asks the landing stamp alone (not tried).
Could go wrong: an MCP install fault shows at the first call, not at start.
Tried and dropped: moving the import-time check out of `l1_wire_schema.py` saves 0.01 and moves potter's identity digest.

## Order to build, and shared files

1. **R1**: the longest wait of a press, shares no file. 2. **R4**: small, shares no file. 3. **R3**: small, shares no file.
4. **R2** after rt-live, whose branch edits `hierarchy_listing.py` and `read_params.py` too. 5. **R5** after rt-lasted, measured again first. 6. **R6** last.
rt-lasted's branch edits none of the files R1-R6 name.
No two trials touch one file. By place, R2 and R3 meet in the same read (`/hierarchy/…/@`), R1 and R6 in the start of a run.

## What the trials passed, and what is owed

11 answers (list, tree, dashboard, history, evidence, origins, `me`) are byte for byte the base's with R1, R2, R3 and R6; not compared again after R4. The offline
run is green with all five: no decision moves. The trial tree's gate is red on six: `pytest` (`test_exhibit.py`: `KeyError: 'store:exhibit'`, the subject R2
renames), `mypy` (`family_ray_queries.py:38`, argument 3 of `read_fold`), `faults` (the swallow R1 moves is undeclared), `ruff-check`, `ruff-format`,
`surface-ledger` (the trials add 55 lines net). The base's gate is red only on `probes/` beside it (`ruff-check`, `ruff-format`, `deptry`).

Not measured: five minutes of a live page (windows were 25-40 s); lag with 3 and 10 pages; L4 with 3 and 10 pages; 100 cycles; verify (refused: no fresh
cell left); typing in the setup box; mint and inner spawn apart; a disk truly cold. Most page and L4 press times are one run each, R1's sweep four, the verbs five,
the ordinary pause three. The L4 home is one inner run copied 200 times, each a day apart.

Remake: `probes/table.py`, `picks.py` (page), `press.py` (presses), `live_page.py` (live), `sweep.py`, `ray.py`, `inproc.py`, `closing.py`, `starts.py`, `growth.py`;
homes by `mkhome.py`, `homes.py`. They name `/tmp/w`. Patches: `probes/trials/`.

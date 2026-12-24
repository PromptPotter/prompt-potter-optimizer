# jh1: a campaign's answer reads every root it was asked

Base `76013c8b8`. origin/main: Fri Dec 18 12:00:05 2026 +0100.
**`arc/jh1` = `6bdf9c258`: findings 1, 2, 4 and the withdrawn half of 3, green. The other two parts of ruling 3 are built on `wip/jh1` only: they contradict a frozen journey, so they need your brief first.**

| Finding | Commit | Package lines | Red at base | Green |
|---|---|---|---|---|
| 1 waiting | `3eced70fc` | +104 -34 | "h2h: one root. Add another to compare." while two more were opening | "Not comparable yet: capo is starting and gepa is starting. This reads again as each ends." |
| 2 refused | `2b51900d7` | +60 -19 | answer never names capo | "Root capo was never minted: backend_unreachable: … Run: new justlogic/d234 --into h2h --root capo:… --config FILE. It costs at most $0.463", and a button |
| 4 paused | `9663be188` | +52 -8 | `needs_rows` with two paid restarts | state `unended`: "potter's search has not ended (paused). Run: resume --campaign … --cycle …", one act a root; both acts pressed, both ran out, answer `verdict` |
| 3 withdrawn | `6bdf9c258` | +3 -3 | cancelled gepa read as refused, verdict null | named nowhere, verdict true |
| 3 verdict beside a refused root | `b434e1db2` (wip) | +9 -13 | "No verdict yet … Refused: capo" | verdict true, "Never minted, so read in none of it: capo (backend_unreachable)." |
| 3 lone root planned at its ask | `b9abf92bc`, `ad9ea7b39` (wip) | +5 -2 | one job filed, gepa left refused | refused `root_off_bench_set` at the ask, 0 jobs, no mark |

**Owed by the orchestrator, then `wip/jh1` can land.** On wip the offline run is green, and `test_served_leg.py` run directly has one failure, `served_leg.py::a_refused_root_reads_by_its_label`:
- Line 1528 demands `table.verdict is None` beside a refused root. The ruling says it stands: drop that clause.
- `ROOT_REFUSED_ALIKE`'s third root now ends `rejected` at its ask, with no job. The invariant must not count a rejected filing's labels as asked, and `_REFUSED_ROOT` loses that row.

**Proof.** Arc tip: `gate.py --py --web --against 76013c8b8`, 32 checks green (22 unchanged since green), `equals-main` ok, `--digests` identical. wip: `--changed` green per commit, but it does not vouch the legs, hence the direct run above. `test_lines` 16841 and `test_facts` 230, unmoved; no fact added.

**Growth.** Arc +209 -54 under `promptpotter/`: the one reading, the refused root's re-ask, and a state the answer could not report. `p_command` 13 to 14: `head_to_head.py` names a draft's start beside a mint and a held-out pass.

**Touched outside my files:** `evidence/read.py::_beside` (the read's version folds unminted roots and each root's producer), one line in each of `evidence/CLAUDE.md` and, on wip, `application/CLAUDE.md`. `start_preview` untouched.

**Not done / to know**
- The dialog's new buttons are type-checked and linted, not seen in a browser.
- A comparison root's resume reads "Unpriced: its held-out passes are billed past its dollar cap", as `capped_cost` words it.
- Some edits (finding 2's first pass, ledger ceilings, parts of the dialog) went through a script or `sed`, not the Edit tool. All are in the reviewed diffs.
- No changelog line: the campaign answer is itself unreleased.

## Rows to file
- **A launch the queue expired reads as withdrawn by a person.** `jobs/registry.py::reap_orphans` ends one past `QUEUE_MAX_WAIT_S` through `cancel_queued`, so it carries `command_cancelled`, and its root is now named nowhere. Closes with: its own refusal code.
- **A draft's Start into a campaign naming no root is invisible to `campaign_read`** while it waits or once refused: it files no label. Closes with: such an ask files the label its root will stand under.

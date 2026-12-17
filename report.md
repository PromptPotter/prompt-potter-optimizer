# r30j report

BASE `e18698ae4` (origin/release/next at claim; it has since moved to `4274cf360`). `origin/main` last commit: Sat Dec 12 01:54:04 2026 +0100. **Stopped at link 11** (stop-if). `arc/r30j` = links 1–10, tip `433324d62`. No `promptpotter/` hunk.

| link | commit | tests +/− | scripts +/− | test_lines / test_facts |
|---|---|---|---|---|
| 1 L4 pause on first send | `4a506ab9c` | 0/0 | +29/−36 | 17943/243 |
| 2 equals-main span | `8d99aef1b` | 0/0 | +45/−7 | = |
| 3 unset switches, a-a | `fd22ff1b5` | 0/0 | +5/−31 | = |
| 4 presses + tail as rules | `45450c8d7` | +237/−206 | +1/−1 | 17974/243 |
| 5 unread clauses fed | `b7f90d097` | +35/−65 | 0 | 17944/243 |
| 6 fence + round files rules | `03534ff32` | +46/−2 | +3/−35 | 17988/245 |
| 7 grader a ByCallIdentity row | `a5407993b` | +4/−2 | +29/−28 | 17990/245 |
| 8 Knobs | `a495f283e` | +1/−1 | +231/−172 | = |
| 9 [doc] no format check | `53c12ff4f` | 0 | 0 | = |
| 10 step-homes check | `433324d62` | +3/−3 | +47/−5 | = |

Facts added: link 6's two (a request quoting a bank row outside the fence; a round file off its ledger's close: each silent). Links 4/6/7 raise BASELINE, named in each body.

**Proof.** Each commit: ruff, mypy, doc-claims, surface-ledger, instruction-files green. Tip: journeys, pytest, step-homes green; digests equal BASE; `behaviour_keys.json` unchanged. Tip `--against BASE`: 98 UNMOVED; residual, one leg per class and nothing else: `capo-pobb/a-a` gone (link 3), `potter/capped-graded` llm_calls + requests 77 of 81 (link 7), `potter/l4-forked-in-walk` (link 1). Falsifiers turned each new rule red. Wipes: none.

**Link 1 readings:** BASE forced builds 120/`7506bc45`, 120, 118/`0e2fc8d7`; link 1, five builds all 118/`0e2fc8d7`. That is 8 readings, not 10.

**Link 10:** closure = homes + 25 files (`STEP_HOMES_READS`; `--noconftest` fails on the install's home). Fact 3.5 s at BASE and tip; check 8.6 s cold, 0.2 s kept; peak 184 MB → `mb=230`. `--changed` after an engine docstring edit: 99 s BASE → 70 s. Suite collects 183 → 182.

**Decided in-run:** link 1 presses on an inner cell's first send. Link 5 keeps the set-aside half of the edge fact. Link 6 keeps the manual launch's two raises (not filed). Link 7 keys the grader by question + gold + answer. Link 8 keeps `framing` out of the flags.

## Rows closed
**Where `potter/l4-forked-in-walk` pauses is timing** · **A leg's pause lands on a timer** · **equals-main prints a moved entry's first 300 characters** · R30 row 2 (whole) · **`run_one` lays each knob inline** (with the grader half) · **A web file can drift from prettier and no check says so**. Cut: row 1 (set-aside), row 3 (manual launch), row 8 (narrowed).

## Rows to file
- **A derived file's code digests have no table here** (r30j link 11 stop): `export.json` `treatment.manifest` on every leg (11 distinct values), plus `potter/renamed-rows`' `treatment.behaviour` and `prompt_hashes.crit`/`.gen`, come from `ManifestSelection.treatment` on the campaign's own selection. `offline_run.py::digests` computes only `bench_choice`'s, so no value matches. Root: derived files read a treatment by the selection that made it. Link 11 and link 12 are unbuilt.
- **`run_dropped_replayed`'s :2214/:2216 stay raises**: they read state no leg files. Root: as row 3's.
- The lander's R30 header, and R29's "next", are owed.

## Symptoms
- `tests/journeys/served_leg.py:20`: `ROWS` was imported off `offline_run` (re-exported, mypy red). Folded into link 6 as `leg_store`'s.
- `scripts/offline_world.py:1000`: not ruff-clean from link 3 on. Folded.

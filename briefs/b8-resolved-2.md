# b8-resolved-2: one selection, one config (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `2e7c212c8`. It holds b7-resolved (`5f3e0c6d6`: the session carries its resolution).

**Why.** A Start decides its optimizer selection more than once, and the resolution states its config twice. Each
reader re-decides what the session already carries.

**Links.** Each link is one commit.
1. **`Resolution.config` goes.** It equals `Resolution.cycle.config`.
   - Every reader reads `cycle.config`. There are at least 10 read lines in 4 files, a lower bound by variable name;
     find them all by type, not by name.
   - Done when `class Resolution` has no `config:` field.
2. **One selection per Start.**
   - `pipeline_resolve.py:416` re-selects after `:408`'s `selected_config`, which already selected at
     `authored.py:214`. `selected_config` returns its selection, and the second select goes.
   - Find the third select, either `pipeline_resolve.py:572` or `initialization/wiring.py:285`. Remove it the same way,
     or name why it selects a different input.
   - Done when `git grep -n "select_optimizer(" -- promptpotter/application/pipeline_resolve.py
     promptpotter/application/datasets/authored.py promptpotter/application/initialization/wiring.py` reads 2, down
     from 4. If the third select is a different input, it reads 3 and you name the input.
   - In passing: `laid_config` names two functions, `pipeline_resolve.py:401` and `domain/pipeline_manifest.py:30`.
     Rename the one whose name no longer describes it, with its doc lines.
3. **The bank and the plan are carried, not re-fetched.** This link is recon first, then the cut.
   - `resolve_cycle_plan`, `fetch_bank`, `held_bank` and `basis_source` have 17 call lines across 8 files. List which of
     them sit beside a session or a `Resolution` that already holds the bank or the plan.
   - Those read what is held. A call line at a process door, where nothing holds the bank yet, stays.
   - Done when each remaining call line is a door, which you name in the report.

**Owns:** `application/pipeline_resolve.py`; `application/datasets/{authored,loaders,startability,origin_resolve}.py`;
`application/initialization/mint.py`; `application/inner/spawn.py`; `application/pipeline_responses.py`;
`application/views/measurement_log.py`; `application/bench/export.py`; `application/initialization/wiring.py:285`
and `:311`; and the test lines that name these defs.

**Not yours:** `jobs/holds.py`, `infrastructure/llm/spend_book.py`, `config/paths.py`, `infrastructure/store/*`. Other
chains own them.

**Data.** No SURVIVOR is touched. If a moved fact moves a digest, name it old → new. Every leg must read UNMOVED on
decisions and requests.

**Done when:** each link's grep reads its target, the full gate is green, and the net in `promptpotter/` is negative.

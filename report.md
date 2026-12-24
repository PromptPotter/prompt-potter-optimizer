# ep1: potter's race threshold back to 0.05 — STOPPED on a holdout scenario

**Status:** the link is built whole at `wip/ep1` (b470b29); one journey is red by the new value, and it judges a scenario I may not edit. `arc/ep1` is not pushed (no green prefix). Base `f58f37ca1` (`origin/arc/ln18`, as the stub names it; not an ancestor of `release/next`). `origin/main`: Fri Dec 18 12:00:05 2026 +0100.

**The red:** `tests/journeys/test_resume.py::test_an_l4_seat_reads_alike_whether_it_asks_first_or_replays_its_sibling`, "one seat asks first in both orders". Green at base, run in this session.
- Its first assertion holds at 0.05: every seat reads alike in both orders. The second, that the scenario is not empty, fails.
- Cause: `offline_run.py::LEVER_ARMS` 2 and 3 differ by `pobb.stops_on: off` alone. At 0.02 their inner runs made the same optimizer requests, so whichever asked second replayed them all. At 0.05 the inner races cut more (`l4-authored` 41 -> 61 arms, `l4-levers-reversed` 31 -> 46), the two diverge, and all 8 of their seats send a call of their own in both orders.
- Needed, briefed apart: a pair of lever arms that still share every request at 0.05. Candidate, untested: `transcript_rounds: 2` with and without `next_parent: crowned`, since the `crowned` arm alone sent nothing in either order at both values.

**Link:** `epsilon` and `epsilon_floor` 0.05 in potter's manifest; `candidate-elimination.md` (new table of the shipped-size replay, the knob's line), `roadmap.md` and CHANGELOG say the value and the measurement; `behaviour_keys.json` and `served-values.generated.ts` remade. The ledger states no ε, so it is untouched. The replay numbers are the brief's; I did not re-run it. I read "main's race" as `per_round`, `rolling`, ε 0.05, as main's manifest has it.
- Lines under promptpotter/tests/webapp: +29/-29, all values. `test_lines` 16908, `test_facts` 231, no test touched.

**Gate** (`--py --web --against f58f37ca1`): 32 checks, 2 red: `journeys` (the fact above alone) and `equals-main` (the intended moves).
**Moves:**
- Treatment digest: potter alone, `67bad9599bdd13c1` -> `c440f18e145fb106`. Behaviour key: potter alone, `b8313af81ec5d121` -> `e51bb2bc04176cf6`.
- Straight capo, capo-pobb, gepa and levi legs: unmoved. Potter's legs, `nested` included: decisions and requests move.
- Not potter's own, and moved: `controlled/arm-capo`, `arm-gepa` (backend cells, θ levels, 9 of 30 requests) and `lone` (θ levels). They read the ruler and cells of the potter campaign run before them in that home. In `controlled-bare`, without that campaign, capo and gepa move only `backend_cells`. No round decision of theirs moved in either.

**Asked by the brief:**
- **The floor:** equal to `epsilon` it means nothing, `PoBBCheck.epsilon_at` returns `epsilon` at every depth. It is not a dead knob: it bites as soon as `epsilon` alone is raised above it, which an outer run may do (`param_keys` lists `epsilon`, not the floor). `promptpotter-self/family.yaml` runs 0.15 over 0.05. Nothing deleted.
- **The lever menu:** `pobb.epsilon` has no `param_allowed_values` at base, so there is no list of two values to keep; an outer run may write any value in (0, 0.5), 0.02 and 0.05 included.
- **capo-pobb:** declares its own 0.05/0.05, now equal to potter's, shared by no mechanism. Left alone. Its comment ("Its ε is its own: potter's was chosen on potter's rounds") still holds.

**Facts added:** none. **Wipes:** none. **Paid calls:** none. **Rows closed / to file:** none.

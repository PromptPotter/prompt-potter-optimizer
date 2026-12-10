# fx-night-b: the paired-lift ladder reads only what an election could read

**BASE:** `e97656ecf` (release/next with wb1-electionc, t1-tiers-2, t2-journeys and fx-night-a landed; t1-tiers-2
filed `lift_levels`' rule table, and journeys are `tests/journeys/` facts run by the `journeys` check).
`common.md` binds you; where it differs, this brief wins.
**SPEC:** a review of `facbbd4c8` (wb1-electionc) read these off the code. **Each is a claim: reproduce it first**
as a failing row of `lift_levels`'s rule table, or by a quoted line at BASE. Fix the root, and drop and name any
claim that does not hold.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** ship the root, never the patch. One rule in one place.

## Findings

1. **A rung from any two-cell pairing.**
   - `domain/run_standing.py::lift_levels` (`:182-184`) takes every `ReadPair` in `Election.vs_reference`. That
     includes an arm the election refused: `runner/measure.py:235,240` reads every arm, and a collapsed one "keeps
     its reading".
   - A `ReadPair` needs two shared cells (`scoring/paired.py:179-180`), while the election admits a subject only
     above `coverage_floor` (`optimizers/potter/election.py:65`).
   - An arm cut after 2 cells that hit where the adopted missed sits at adopted + 1.0, and outranks a sibling read
     on 120 cells in every decider: `variation/members.py:94-96`, the fork, recombination, and L4's
     `final_lift`/`peak_lift`.
   - Root: one rule. A pairing is a rung only where the round's election could read it, by the same predicate the
     election uses; below it the individual stays absent, never zero. The election and the ladder share that
     predicate, so name it once.
2. **A round-0 fork with an edited origin gets no level.**
   - `mask/load.py:83` passes `on=ladders[parent]` to any in-campaign fork (`cycle_index.py:74-76`).
   - `run_standing.py:180-181` zeroes the adopted origin only when `on is None`.
   - So an operator-steered fork whose origin X' is not on the parent's ladder reads `None` for every arm and
     round, and its `fork_proposal` is declined `NO_LEVEL`, while `cycle_state.py:326` (`on=None`) reads the same
     cycle with levels.
   - Root: one zero rule. An adopted origin absent from the ladder it climbs on is that line's 0. After that,
     `cycle_state.py` and `mask/load.py` read one ladder per line, so check whether `cycle_state`'s own call
     should pass its parent's.
3. **`hold_up` differences θ(rnd) − θ(rnd−1)** (`domain/ruler.py:366-370`), but is worded "over the parent it beat"
   (`views/render/phase.py:218`, `OuterSignalPanel.tsx:142`). Arms are read against the adopted
   (`runner/measure.py:214-215`), so under `next_parent: not_lost` the pair is one never read. Root: difference the
   pick against `Election.adopted` (or the ladder's level), and word it "over the adopted pick".
4. **θ leftovers beside the ladder:**
   - `domain/l4/proxies.py:181` computes `mean_round_delta` off θ beside the ladder-fed `final_lift`/`peak_lift`.
   - `optimizers/race.py:726` seats PoBB's row ground on θ with a centre default
     (`self._round_theta = 0.0 if seated is None else seated[0]`): an unobserved θ read as 0.
   - Decide each one: it reads the ladder, or it is reported only and worded so, or it goes. An unread value is
     never 0 (architecture §0).
5. **The gate's scheduler reads the process table once per running check, under the lock every finishing check
   needs.**
   - `scripts/gatehouse/graph.py:541-546` sums `headroom` over the running checks inside `with moved:`.
   - On Linux, `scripts/processes.py:150` `Job.used_mb` runs `ps -A` per job, so N checks mean N table reads per
     beat while `moved` is held.
   - A failing `ps` raises through the scheduler thread, the shape `a2adc1f96` fixed for one cause.
   - Root: one table read per pass, off the lock. A failed read makes that job's use unknown, which counts its whole
     cap, never 0.
6. **`scripts/processes.py::Job` collides with `promptpotter/domain/job.py::Job`.** Rename the gate's job for what
   it is (an OS job object, a metered process group), with its holders.
7. **`MeasurementRole.ADOPTED` also files GEPA's minibatch parent read** (`bench/node_context.py:329`,
   `optimizers/gepa/members.py:178`). fx-night-a held this claim and deferred it for `scripts/offline_run.py`'s
   reads. Give the proposer's read a role of its own, with one landing step for the archive.
8. **A run's end releases its job before its stop's `void_inbox`** (`close_cycle` → `release_run`), so a pause
   filed between them names no holder. fx-night-a fixed the same shape for a rebase and a pass. Root: the end voids,
   then releases.
9. **Leftovers:**
   - `maintenance/migration.py:64` `StepTree.lines` splits on `splitlines`; split on `"\n"` as
     `dataset_hub.py` now does.
   - `optimizers/race.py:591,763,767` and `row_policy.py:110` still say "top-up".
   - `maintenance/reset.py:179` says "the account's charges hold its spend", against decision 0011.
   - `hold_group(..., job_id: str | None)` and `campaign_store.py`'s hand-spelled lease rule stay only because tests
     seat a claim with no job (`edges/` identity facts, `factories.py::run_holding`). Re-seat them through the
     door and delete the option.

## Owns
`domain/run_standing.py`, `domain/ruler.py`, `domain/l4/proxies.py`, `application/optimizers/race.py`,
`application/optimizers/potter/election.py`, `application/mask/load.py`, `domain/cycle_state.py`,
`views/render/phase.py`, `webapp/components/dashboard/scoring/OuterSignalPanel.tsx`, `lift_levels`' rule table, their
docs (`docs/methods/verdict-resolution.md`, `docs/concepts/l4.md`) and the code-debt rows these close; for findings
5 and 6, `scripts/gatehouse/graph.py`, `scripts/processes.py` and every holder of the renamed `Job`.
For 7-9, also the files they name, their tests and one landing step. `fx-night-a` has landed at BASE; nothing runs
beside you.

## Proof
- `gate.py --changed` per link; the full gate once at the tip.
- equals-main: Potter's decisions may move. For each moved leg, name the decision and which finding moved it.
- Regenerate the keys and the fingerprint.

**Push:** `arc/fx-night-b`. **Report** (`out/fx-night-b-report`, ≤400 words): links as +/−; each claim held or
dropped, with its proof; Moves; Rows closed; Rows to file; Symptoms.

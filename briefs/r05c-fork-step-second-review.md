# r05c-fork-step-second-review: the fork root's last gaps before it lands (a silent wipe, facts on hand-built lines, re-chain)

**This is a resume brief.** r05 and r05b built the root "a fork's ask is its start" whole on
`origin/arc/r05b-fork-step-review-fixes` (`c3b056737`). A second independent review of the whole diff found no
blocker in the step's money, purity or idempotence, and the gaps below. Read `briefs/r05-fork-ask-is-its-start.md`
(the root, § The wipe, the SETTLED block) and `briefs/r05b-fork-step-review-fixes.md` first: both still bind you;
where this file differs, this file wins. `common.md` binds you as it says there.
**Push** `claim/`, `wip/`, `arc/r05c-fork-step-second-review` and `out/r05c-fork-step-second-review-report`; never
r05's or r05b's branches.

**WAITS-ON (check, do not ask):** `git show origin/release/next:promptpotter/application/maintenance/steps.py`
ends `STEPS` with a step that enters `3a8fc9644951b8a3` (the fates step). If the tail still enters
`437e5045d3700d5a`, stop and say so in the report: nothing else is checked.

**BASE: you make it.** Branch at `origin/arc/r05b-fork-step-review-fixes`, then `git merge origin/release/next`
(name both shas in the report). Conflicts: the generated files (`landing_key.json`, `served_contract.py`,
`types.generated.ts`, `data-root.generated.json`: take either side, regenerate with `scripts/build_specs.py` and
`scripts/build_ts_types.py`), `scripts/complexity_ledger.py`'s `BASELINE` (take release/next's side, then
`PYTHONPATH=. python scripts/complexity_ledger.py --rebaseline`), and `steps.py`'s `STEPS` tail.
**The key:** the fork step chains AFTER the fates step: it leaves `3a8fc9644951b8a3`, the regenerated key is new,
and exactly two literals move with it: `STEPS`' fork entry and `_R05` in `tests/edges/test_fork_mint_step.py` (≈ :36); never `_DRIFT_NAMES_LEAVES` in
`tests/edges/test_landing_steps.py`.
Regenerate once more and confirm the key holds. A key that is no step's `enters` stops the chain. Commit the merge
before link 1.
**What release/next gained that bears on you:** a wipe now keeps an account's charges, coupon and datasets
(`data_root.py`: `charges`, `grant`, the definition rows, `dataset file` and `upload` are survivors); the fork
step's own wipe of cycles is untouched by that. `steps.py::_mend_ledgers` / `mend_chain` read each ledger where it
is mended.
**Fenced:** `migration.py`, `landing.py`, `data_root.py`, `steps.py::_mend_ledgers` and `mend_chain`.
**The ceiling:** `package_lines` and `piece_edges` may stand where r05b left them or fall; never hand-edit a row;
`--rebaseline` in your last commit. Its body carries the reason for the WHOLE root's rise over release/next
(r05b's commit explained only its own +17 of +416), and for `piece_edges` +3.
**Model:** Opus. **No paid call. No wipe of any real home.** **FOREGROUND:** never end your turn on a running
background sub-agent or command. A link whose fact you cannot make green stops the chain on a pushed green prefix.

## Links (one commit each, in this order; cites are the arc tip's, find each def by name)

### 1. A wiped cycle's inner trees are said before they go [`application/maintenance/steps.py::_wipe_cycles`]
The `owned` loop (≈ :2100–2117) tombstones the wiped fork alone, then removes `.inner/<fork>/<account>` whole. The
product's delete banks each inner campaign first (`campaign_store.py::delete_inner_tree`), so an inner run that
ended abnormally under a wiped fork leaves `trail` with no word. The product's banking (`delete_inner_tree`,
`bank_before_removal`) writes through `CycleEventLog` and reads through `LedgerIndex`, both outside `tree`, so the
step cannot call it. Root: extract to `domain/` (beside `TombstoneRecord`) the pure stop predicate
`account_trail.py::_Trail.feed` uses and the tombstone built from run-phase records; `_Trail` /
`bank_before_removal` and the step both call it (today the step's predicate, ≈ :2077–2084, takes any state with a
`stop_reason` while `feed` takes `Paused | Ended` only: one rule after this). The step writes through `tree`: one
tombstone per inner campaign (`cycle_id` empty, `inside` = the owner path), on the wiped fork's workspace
`events.jsonl`, grouped as `delete_inner_tree` groups them, before the remove; name its timestamp rule in the
docstring. The step's `did` line counts them.
Fact: a wiped fork owning an inner tree with one inner campaign that stopped abnormally; after the step `trail`
names that stop, and its bills stand on the book. The existing test builds an empty inner dir
(`tests/edges/test_fork_mint_step.py` ≈ :139): replace it, do not add beside it.
Same def, ordering: every `spent()` and tombstone is computed before the first write (`StopReason(reason)` on an
unknown value and the bare indexes ≈ :2069–2084 must refuse with nothing removed). Fact: an unknown stop reason on
the second of two wiped forks refuses, bytes untouched.

### 2. The wipe is proven on lines the leaving code wrote [`tests/edges/fork_mint_step_home/`, `test_fork_mint_step.py`]
`_as_r05_found_it` (≈ :68–88) still builds the old mint from today's `LaidSpan` with `optimizer_narrowing: {}`,
and the committed home holds four kept forks and no wiped one, so the wipe classes, `_ForkMend`, the tombstone and
the pointer never meet a leaving-code line. Add to the fixture, minted by `afb85e8d7`'s code as r05b built the
rest (a worktree of that sha, offline, no paid call), all through `tests/world.py::World.fork` (≈ :419 there):
one drawn fork (`start` with `node_narrowing`, `fork_start`), one clear-without-candidate fork
(`pipeline_overlay={node: {param: None}}` with no `candidate_id`; `operator_start` drops it), and one
value-setting fork cut off the fixture's pick fork (a kept fork of an already-narrowed parent; a drawn parent is
wiped). The fixture today holds ledgers, `box.jsonl`, `commands.jsonl` and `campaign.json` only: it also gains the
account's charge book, the workspace `events.jsonl` and the session pointer as that code wrote them, so the
assertions below read real files. Assert on the fixture: the two wipe, each with its tombstone and its bills as
the book holds them; the pointer names a kept cycle; the existing leaving-code test's `"wiped" not in` and
`len(forks) == 4` move to the new counts. `_as_r05_found_it` then stays ONLY for the facts the fixture cannot
carry (`on_drawn` on top of a wiped fork, `took` + `rewind`, the P/F/G home, the live job, the ceiling): name them
in its docstring; every other fact moves onto the fixture.
**A kept fork's narrowing is pinned.** `_start_as_asked`'s `ran` omits `optimizer_narrowing`; the old value came
from `permitted_narrowing(stores, parent)` at the cut, today's from `campaign_config.py::LaidSpan._permitted`,
which needs the parent's whole laid config (r05 § predicate settled it a fact, not a step check). Assert it on the
narrowed-parent fork as the fixture test already does for the others (`laid.config.optimizer_narrowing == ` the
old line's). If they differ, stop and report: such a fork is neither wiped nor refused by your hand.

### 3. The step lays a cut as the product does [`steps.py`, `domain/campaign_config.py`, `campaign_store.py`]
The candidate and declared-pipeline read in `_start_as_asked` (≈ :1855–1862) restates
`campaign_store.py::cut_span`, whose only pure part is the `runs_a_config` gate plus the `LaidSpan(...)` build
(its reads are store folds); the step skips the gate today. Extract that part as a `LaidSpan` classmethod in
`domain/campaign_config.py`; `cut_span` and the step both call it. Where the leaving shape genuinely differs from
what it reads, keep the step's own read and say why in one comment line. (The stop predicate's twin is link 1's.)

### 4. Two facts made real [`tests/edges/test_fork.py`, `test_fork_mint_step.py`]
- `test_every_door_that_cuts_a_fork_mints_the_start_and_cut_its_command_filed` loops a `Door` label over one
  dispatcher with an empty rewind: every cut is `(None, {}, None)`. Ask at round 1 with `candidate_id` = a crown
  and one set value, no `keep_rounds` (`command_payloads.py::ForkCyclePayload` refuses it beside a candidate), so
  `cut.candidate`, `cut.rounds` and the typed lay are what is compared across doors.
- The ceiling fact asserts `share.spent` before == after. Add the refusal r05b's brief named: with the ceiling set
  between the kept cycles' bills and the campaign's total, a new launch refuses `campaign_ceiling_held` after the
  step exactly as before it.

## Proof
`gate.py` full, green; `--against <the release/next sha you merged>` names the same legs r05b's report named
(`capo/diverged` labels, every leg's `index.json`) and no other; potter's key unmoved (`15cec4a9a346ea1c`), else
regenerate `behaviour_keys.json` once and report old → new. Both dry runs of r05b's report repeated on the new key,
with counts wiped / translated / refused, and a second dry run after landing saying nothing to do. You file no row.

## Report
As `common.md` asks: per link +added / −deleted under `promptpotter/`; the key the step leaves and enters; each
fact by test name; every leg `--against` names; every symptom met; whether a narrowed parent's kept fork agreed.

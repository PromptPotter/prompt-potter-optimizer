# cmp1: a seat mints under the purpose it is keyed under

**ROOT: R19** (`docs/specs/code-debt-cleanup.md`), "An identity names what was measured or decided, never bytes, mtimes, a
control or a monitor". **Rows it dissolves** (neither is in the ledger; the report files both under R19 as closed):
1. **A seat is keyed under one purpose and minted under another.** `inner/spawn.py::panel_rows` plans each L4
   (self-optimization) seat under `Optimize()` for `domain/l4/cells.py::cell_key`; `_open_seat` mints it under
   `ctx.purpose`. Under a compare outer the run's root cycle id (`config_map.py::measured_address` dumps the purpose) and
   every request seed and member draw (`bench/cycle.py::Cycle.rng` folds `purpose.arm.replicate`; `node_context.py` seeds
   each request off it) differ from the keyed run's. One key, two measurements: a seat an optimizing outer bought would
   replay under a compare as a run that compare never makes.
2. **A cell of an arm reads its spawner's round-0 ruler, never the arm's frozen one.** `session.py::_round_zero_ruler`
   reads the live head until round 0 closes, so two arms minted apart seat their cells on two versions.

**One link [no key].** Model: Opus. Chain id `cmp1`. Push only `wip/cmp1` (a `wip:` commit about every 20 minutes),
`arc/cmp1`, `out/cmp1-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. Defs and counts were read at B1 (the
evaluator object and its data migration) as committed, `df33c3038`, and the guards recounted at `c06dc15fa`: **cite defs,
and recount at your base.** It waits on no other chain: no def below is e1's (an optimizer elects on a named part) or
r19e's (a paused round and an export name what was decided).

**FILE SET** (any other file is a cut): `promptpotter/application/inner/spawn.py` (`panel_rows`, `_open_seat`, one def
both call); `application/session.py` (`InnerSpawnContext.purpose`, deleted; `inner_spawn_of`); `domain/campaign.py`
(`Compare`'s docstring); `docs/concepts/l4.md` (§ Invariants: the key bullet). No generated file, no step, no served model.

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function, no designed red.** The proof is the probes, the printed throwaway (never committed),
   `gate.py --changed`, and at the tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base
   too. A red at base stops you, named.
2. **No lander file, no holdout file.** `CHANGELOG.md`, `roadmap.md` and the ledger's lines ride your report.
3. **Entry-point parity:** every entry reaches a seat through `_open_seat`; no adapter changes.
4. **Every touched def states what it does under both purposes**, beside its code (`docs/decisions.md` § 0009).
5. `--against <BASE>` builds the base's legs itself; base reads run in a scratch worktree, removed at the end. The
   co-author line names the model you run as.
6. **A moved choice is a stop; a print or a name a decision here commands is not.** A choice: an arm elected or cut, an
   order, an ending, a fork, a score, a count, which call or cell is sent. Read both sides' `trace.json`, `requests/` and
   derived files out of the leg store and compare them; never judge by `equals-main`'s colour.

**NOT LANDED:** `git grep -c "ctx.purpose" origin/release/next -- promptpotter` prints `inner/spawn.py` 1.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which; each printed so at `df33c3038` and `c06dc15fa`):

| Guard | Check | Must print |
|---|---|---|
| the key's purpose | `git grep -c "Optimize()" <BASE> -- promptpotter/application/inner` | `spawn.py` 1 |
| the cell's declared purpose | `git grep -c "purpose: Purpose$" <BASE> -- promptpotter/application/session.py` | 1 |
| two plans of a seat | `git grep -c "resolve_cycle_plan(" <BASE> -- promptpotter/application/inner/spawn.py` | 2 |
| the fence is the scope's | `git grep -c "run_scope().memory, ArmOf" <BASE> -- promptpotter/application/initialization/scoring_scope.py` | 1 |

**Where the landed tree contradicts a decision below, stop and name the def; never redesign it.**

## Proven at base
- **An L4 cell is fenced whatever its purpose**: `initialization/scoring_scope.py::run_memory`'s first branch returns the
  `ArmOf` its spawner opened (`inner/tasks.py::enter_inner_cell`). So `InnerSpawnContext.purpose` moves only the cell's
  run id, its seeds and draws, its `mint.py::run_spec` narrowing and its meter (`ceiling_meter`).
- **`cell_key` reads none of them**: the root cycle id its seat plans under `Optimize`, the rounds, the treatment digest
  and the knob's part ids (`panel_rows`). No treatment or behaviour key reads `ctx.purpose`.
- No leg runs a head-to-head on an L4 outer, so no banked cell was run under `Compare`.

## Decided
1. **A seat mints under the purpose its key was laid under.** `_open_seat` and `panel_rows` plan through one def
   (`resolve_cycle_plan(*_laid_seat(session, cells, seat, arm), Optimize(), rows)`); `InnerSpawnContext.purpose` goes and
   `inner_spawn_of` stops reading the session's. `l4.md` already says which side strayed: "an identical cell replays",
   "no within-cell noise term", and § 0009's "replaying a paid cell by content is the same measurement, admitted under
   both purposes". The key is right; the run left it.
   - **Why never the key.** Keying by `ctx.purpose` voids nothing banked and is worse: the address holds the arm's key
     (`measured_address`), so two arms of one compare would share no sample key and no seat would replay between them.
     A cell declaring itself an arm of its own voids every seat once. Neither is built.
2. **The cell's ruler is its spawner's scope's.** `InnerSpawnContext.ruler` is `ArmOf.ruler_version` where the spawner
   runs as an arm (`run_scope().memory`, laid by `session_scope` before `inner_spawn_of` is read), else
   `_round_zero_ruler`, as today: one expression in `inner_spawn_of`.
3. **Under both purposes, after:** a cell's declaration, run id, seeds, draws and meter are one, and equal what an
   optimizing outer's cell has today. Under `Optimize` nothing moves. Under `Compare` a cell the arm sends reads its
   record's ruler; a cell it replays keeps the version it was bought on, which `cell_key` never read: accepted by the lead.
4. **Words.** `Compare`'s docstring drops "and every L4 cell spawned under it". `l4.md`'s key bullet says: the seat mints
   as keyed; a cell's memory and ruler are its spawner's scope's whatever it declares; a second campaign on one arm of an
   L4 outer replays every cell, so its spread is no noise estimate.

| Probe | Before | After |
|---|---|---|
| `git grep -c "ctx.purpose" -- promptpotter` | `inner/spawn.py` 1 | nothing |
| `git grep -c "resolve_cycle_plan(" -- promptpotter/application/inner/spawn.py` | 2 | 1 |
| `git grep -c "purpose: Purpose$" -- promptpotter/application/session.py` | 1 | nothing |

## Printed throwaway (never committed; base and tip, offline, the test world)
Plan one seat of `promptpotter-self/pin` (the family's offline fixture) under `Optimize()` and under
`Compare(arm=Arm(head_to_head_id="x", arm_key="a", replicate=1))`; print each plan's `cycle_id`, `treatment.digest`, the
moved leaves of `measured_address(plan.declaration)`, and the first draw of `Cycle.rng(1, "t")` under each. Base: the ids
and the draws differ, the treatment digest and `cell_key` do not. Tip: `_open_seat` reaches no second purpose.

## What moves
Nothing filed, keyed or served: no L, T, P, B, SC, no `cell_key`, no `behaviour_keys.json` line, no `--digests` line, no
trace, request, bill or derived line on any leg (every L4 leg runs an optimizing outer). **Banked seats survive.** What an
optimizer decides: nothing; a compare outer's cell, which no leg holds, draws as an optimizing outer's does.

## Stop-if
- A trace, request, bill or derived line moves on any leg; any key above moves.
- `InnerSpawnContext.purpose` has a reader beside `_open_seat` at your base.
- The treatment digest differs between the throwaway's two plans: the narrowing then reaches `cell_key` and the key side
  is in question. Name it, build nothing.

## The chain after you
**cmp2** (a compare is one campaign that screens its declared arms; head-to-head dissolves into it) builds on your tip:
it retypes `Compare` in `domain/campaign.py`, keeps `ArmOf.ruler_version` as the compare's round-zero ruler, and edits
another section of `docs/concepts/l4.md`. lv1 (what L4 varies is a declared lever)
names `inner/spawn.py`; its defs are not yours.

## Report
As `common.md` says, and: each guard's print at your base; the probes and the throwaway at base and tip; `--digests` at
both. Rows closed: 1 and 2, with re-test `git grep -c "ctx.purpose" -- promptpotter` prints nothing. Rows to file: none.
One CHANGELOG line: a self-optimization seat runs the same whether its outer run optimizes or compares.

# sp1 report

Base `58541eb64`; `origin/main` at Fri Dec 18 12:00:05 2026 +0100. Tip `arc/sp1` = `282aa68`, three commits.

| link | commit | `promptpotter/` less json | tests | webapp |
|---|---|---|---|---|
| 1 defaults filed whole | `cd584aa` | +69/−133 | +5/−36 | +9/−11 |
| 2 cell keeps its length | `7a2fbbc` | +14/−4 | 0 | 0 |
| 3 always filed = required | `282aa68` | +70/−125 | +7/−4 | +23/−35 |

LEAN: package_lines 116050 → 115941, test_lines 17524 → 17496, test_facts 239 → 239. No fact added.

**Gate at the tip: 30 of 33 checks pass, 3 are red. It does not go green without nm1.**
- `step-homes`, `test_fork_mint_step`, `test_landing_steps` (v0.9.1 root): homes older code wrote hold `bench_defaults_pin`, a pass naming no arm, uncounted parts. No translator written, as briefed. All other pytest facts pass.
- `equals-main`: requests and decisions UNMOVED on every leg. Derived files moved on four (`capo/diverged`, `potter/rebased`, `potter/l4-forked-in-walk`, `potter/l4-forked-resumed`): `defaults_drift.bench` gone, its readout line reworded.
- `journeys`, `offline-run`: green. The judge's files are untouched.

**Landing: a root with run data from before sp1 is refused until `land-data --reset`, on the operator's word.**

**Digests.** Estimator unmoved (`e51e39f5409ce5e6`). Link 3's `Proposal.built_from` moves all five behaviour keys, by code shape alone (diffed for capo: `Proposal`, `joined_items` and what names them). Treatments:
capo `169b5079`→`d81a038f`, capo-pobb `322b22aa`→`9865efce`, gepa `50697ba7`→`85efc2bd`, levi `1762d802`→`e2fce6bc`, potter `fbd22e38`→`9b2317ec`.

**Link 1, who reads what** (from the code)
- Child and fork: their campaign's declaration, through `pipeline_resolve.py::cycle_config` → `effective_config`.
- Inner seat: declares over the install's defaults at its own mint; later seatings read that document.
- By hand: four declarations unmoved after editing the formula, an evaluator part, budget, optimizer, seed and lives. A knob the filed document lacks reads today's. A retired knob refuses, named.

**Re-tests**
- Link 2: capo's legs, ledger lines whose cell holds `target_prompt_chars`: 0 of 5011 → 5011 of 5011.

**Decided in-run**
- `RoundRemainder.spend`/`.unknown` stay nullable, `unknown` always null: `served_leg.py::arm_bills_as_filed` reads both under strict mypy. This part of B1 is not closed.
- `TokenUsageRecord` now refuses a role without an arm.
- One empty step in `steps.py`; nm1 deletes the file, so expect a conflict there and in `landing_key.json`.

**Shared defs touched:** `effective_config`, `declare_run`, `defaults_drift`, `pair_guard`, `SpendRollup`, `UserSpend`, `BankedSpend`, `RootFiling`, `joined_items`.

## Rows closed
- "A filed cell drops `target_prompt_chars`".

## Rows to file
- `RoundRemainder` serves a field always null. Root: the judge reads an unknown split no line can file. Holdout change: drop that branch, then `remainder` is a `BilledSpend | None`.

## Symptoms
- `spend.py:348` `parts_sum` is worded for counts of parts; only token bounds use it now (`spend_book.py:156`). Root: name outlived its use.
- `tests/journeys/served_leg.py:2028` cites `steps.py::_arm_unknown`, which nm1 deletes.

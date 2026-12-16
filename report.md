# r10b report

Checklist: (1) NOT RUN: link 1 waits on h10c (`a_renamed_row_runs_its_member` absent from `served_leg.py` at base), `r10d`'s · (2) run: `optimizer-plugin` red at base for its one reason (`node 'reword' names 'reword/1', which resolved_schemas does not register`), green at link 2 · (3) run: script A equal to base on every line at links 2, 3, 4 · (4) run: step homes 24 passed unedited; built leaving `88d7a519e9b05eae`, entering `3864f0423cbbe499` · (5) run: equals-main UNMOVED + derived UNMOVED on every leg at links 2, 3, 4 and tip · (6) run: script C, lines below · (7) none stopped; links 2–4 whole.

Base `4a86a9fbe` (origin/scn/r10b; its parent `96e5a65ac` is on release/next); origin/main last commit Sat Dec 12 01:54 2026 +0100.

| link | commit | promptpotter/ (py) | tests | test_lines / test_facts |
|---|---|---|---|---|
| 2 | `9594f718a` | +34 −564 (py +33 −29) | 0 | 17576 → 17576 / 231 → 231 |
| 3 | `0468fc303` | +145 −72 (py +143 −37) | 0 | unchanged |
| 4 | `2482d35c7` | +83 −24 (py +81 −22) | 0 | unchanged |

Whole chain: 20 files, +262 −660 under promptpotter/tests/webapp. LEAN: the 4 deleted `resolved_schemas.json` carry the net; Python grows +166 (BASELINE `package_lines` 106990 → 107159: link 2 +4, the schema builder moved in from the script, −44 there; link 3 +106, the step and the two row types; link 4 +59, the roster and its domain Protocol; `any_params` 29 → 30, the authored row's `mode="before"` validator). No fact added; none deleted (no census hit).

Probes: link 2 `resolved_schemas.json` in optimizer_manifest.py 2 → 0, shipped files 4 → 0. Link 3 `entry.kind is not row.type` 1 → 0; member-row `type:` lines 37 → 0 (example 4, h10b's row included); data_root door on base capo: accepted → refused ("names its member, whose kind is its type: state `member` alone"). Link 4 four probes 1 → 0.

Keys. L once, link 3: `key` `88d7a519e9b05eae` → `3864f0423cbbe499`, `optimizer manifest` `948dfc5a030f1c90` → `2bb564bf6941fb90`, `check-in manifest` unmoved (CheckinPipelineManifest stays on the resolved row). Differs from the planner's `f80e8e84…`: the authored row is a plain union (each forbids the other's key), not a discriminated one. Links 2, 4 byte-equal. B: every fingerprint UNMOVED at every link (behaviour_keys.json unchanged by offline-run). T: every digest UNMOVED (`--digests` tip = base: capo `59b062d37b278ad1`, capo-pobb `18fa9f081d40af63`, gepa `2b99b32cae956b3b`, levi `490f28c1c5edaa9c`, potter `283d96c52150a752`, estimator `e0fa60466fbdbb3b`): no paid re-ask of any banked L4 outer cell from this chain; an install optimizer's digest moves where the step rewrites its manifest. P unmoved.

Decided in-run: the folded landing item was closed at base (Appendix); no code. `fca3f95` is gone from origin: the draft applied as `git diff 462ccb4^ 462ccb4`.

Gate at the tip: `gate.py` 31 checks, 30 green, 1 red: `doc-claims` on the ledger citation (For the lander); `gate.py --against 4a86a9fbe` equals-main green, every leg UNMOVED, derived UNMOVED.

## Throwaway proofs
- Script C: `parsed: Source(recipe='card_tasks', …)` · `harbor parsed: harbor_tasks` · `refused: the definition's source: names no suit: recipe card_tasks reads it.` · `refused: panel recipe 'card_tasks' is declared twice: by connector 'stand_in' and by connector 'stand_in_2'`.
- Step tallies (scratch manifest): agreed 1 · contradicted 1 named (`row 'cut' stated type selector, and its member 'pobb' is eliminator: refused at selection before, it now selects as its member's kind`) · kind unread 1.

## Rows closed
- **A plugin node's reply model has no schema registry** (link 2): `_select` builds each row's entry off its member's `response_model` (`optimizer_manifest.py::reply_schema`); the four registries and `_schemas` go; the frozen example selects and runs.
- **A member row's `type` restates its member's `kind`** (link 3): authored `AuthoredMemberRow | AuthoredBenchRow`, resolved `ManifestNode` through `_read_manifest`; one step rewrites stored manifests.
- **A connector's recipe keys are core's** (link 4): closed on its script (script C), re-run by the lander.

## Standing under R10
- **A renamed potter row dies at render**: link 1 waits on h10c frozen, `r10d`'s; with it r10 link 2's CHANGELOG line stays held.
- **A banked L1 variant reaches the browser untyped**: `r10c`'s. R21's **An inner seat's selection refusal is typed the operator's**: `r21b`'s.

## CHANGELOG (`### Changed`)
- **An optimizer plugin's node can answer in its own structured reply**: the reply schema is read from the member that declares it, and the `resolved_schemas.json` files beside the shipped manifests are gone.
- **A manifest row that names a member no longer states a `type`**; manifests you keep in your install are rewritten by the update.
- **A connector plugin declares its own `source:` recipe**: its keys are checked from the connector's declaration, where a recipe the core did not list was refused.
(Not filed: the `land-data` line, closed at base; the re-ask line, no digest moved.)

## For the lander
- `gate.py --changed`'s one red at every link is `doc-claims` on `docs/specs/code-debt-cleanup.md:377` citing `optimizer_manifest.py::_schemas` (the ledger is yours this wave): drop that citation with row 2's closing.
- `harbor.py`'s diff is two hunks: the `panel_recipes=` literal and `Recipe` added to its `dataset_source` import (`:42`); neither touches r16b's defs.
- `pyproject.toml:207`'s package-data `assets/optimizers/*/*.json` ("each one's generated schema registry") now matches nothing; that file is not mine.
- STEPS re-chain per § SHARED: mine is the one `Step` last, leaving `88d7a519e9b05eae`.

## Symptoms
- `promptpotter/application/maintenance/landing.py:476` `_shadow_why`: already runs `check_treatment` / `checkin_manifest` on every install shadow inside `plan_landing` (on the clone too), so `land-data --dry-run` named a non-selecting install optimizer at base (scratch home, exit 3, `unloadable SURVIVOR optimizer manifest …: OperatorInputError …`, root unwritten). The brief's "two doors" premise is false; `check_every_treatment` beside it differs only in checking shipped optimizers too. Suspected root: none; the brief read `land()` without `plan_landing`.
- `docs/developer/stable-api.md:64` lists `resolved_schemas.json` as install content (now the check-in's alone); outside my `:69` hunk.
- `promptpotter/application/optimizers/potter/dispatch/schemas.py:1` docstring "regenerate via `build_optimizer_schemas.py`" is stale for optimizer models (link 1's file; a docstring edit moves potter's fingerprint): `r10d`.
- `promptpotter/application/inner/tasks.py::_lever` dumps a row under `exclude_unset`, so a field's presence in a yaml is part of an L4 outer's identity (the planner's; r02b's).
- `ManifestSelection.resolved_schemas` no longer holds `l2_context/1` and `l3_plan/1`: no row names those families (Decision 5 read them unread).

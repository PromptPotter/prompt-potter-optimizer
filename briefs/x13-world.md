# x13-world: the offline world bills what its own listing prices, by its own arithmetic, and one leg still sends unpriced

BASE: `origin/arc/x12-world` (`d6e59437f` + `a24a2a3c7`), rebased onto `origin/release/next` (8d5ad6a51) first.
SPEC: this brief. `common.md` binds the rest. Report what you rebase and every conflict.

## The fact (one), and why
The offline world is the instrument every check reads money through. The world it must model has three facts:
1. Real OpenRouter reports `usage.cost`.
2. A provider with no rate row reports nothing.
3. A production run must meet both cases.

`d6e59437f` made a rate-less send report nothing, and that is honest. `a24a2a3c7` made OpenRouter sends report a cost,
which is also right: the world's `openrouter_endpoints` listing priced every model while its wire billed nothing. Two
defects stand at `a24a2a3c7`:
- **It grades itself.** `scripts/offline_world.py::_priced` computes the bill with production's private parser
  (`pricing.py::_EndpointsPayload`, `_host_tiers`, `_host_at`). Admission's hold goes through the same parser
  (`pricing.py::_openrouter_ceiling`). A wrong tier or per-request read therefore cancels out on both sides, and no
  check can see it.
- **No leg sends an unpriced call any more** (by reading; verify by running). Potter's and the check-in's
  `pipeline.yaml` list OpenRouter first, and the fake backend's cells bill at `cell_usd`. The
  `scripts/offline_run.py::round_bills_as_filed` unpriced branch is then reached by nothing. That is the blind spot
  the last release shipped with: "the checks never saw a metered account".

## Build
1. The world bills an OpenRouter send by its OWN arithmetic over its OWN listing constants (today $0.10/M in,
   $0.40/M out, so `1000 × 1e-7 + 200 × 4e-7` per `USAGE`). Import nothing private from `pricing.py`. A constant
   shared by the listing and the bill lives once in `offline_world.py`.
2. Add one named leg, or a `FakeLLM` switch on an existing leg, whose OpenRouter sends report NO cost. It must assert:
   the served bill reads as a floor (`≥`); the count holds those sends at their bound, as unreported; and the run
   says so on its served stop or readout. Name the leg in `docs/developer/offline-run.md`'s table.
3. **Red first.** Run the new leg on `a24a2a3c7` and show it red: either no leg reaches the unpriced branch, or the
   assertions fail. Then show it green.
4. Keep `d6e59437f`'s behaviour: a rate-less provider reports nothing. Keep `a24a2a3c7`'s e2e fix: the cold launch
   goes live, because its OpenRouter sends are billed. Keep the ceiling facts' reading of the root's spent.
Name every behaviour key and served value that moves, and say why each is the honest reading.

## Owns (the fact's owner and every holder; re-run the census at your BASE and widen it if it finds more)
- `scripts/offline_world.py` (owner: `_priced`, `FakeLLM._wire`, the listing constants)
- `scripts/offline_run.py` (`banked`, `round_bills_as_filed`, the new leg)
- `docs/developer/offline-run.md`
- `tests/test_spend.py` (only the facts `a24a2a3c7` edited)
- `webapp/e2e/cold/launch.spec.ts`
- `promptpotter/assets/behaviour_keys.json` (by the offline run, never by hand)
- `webapp/lib/served-values.generated.ts` (by the gate's `offline-run` check)

Census: `git grep -nE "_priced|openrouter_endpoints|_EndpointsPayload|_host_tiers|_host_at|billed\b" -- scripts tests webapp/e2e`.
If the honest leg shows a production defect, report it with file::def, its red fact, and a proposed root. Do not
build it, because `promptpotter/` is outside this fact.

## Done when
- The new leg was red on `a24a2a3c7` and is green at your tip.
- `git grep -cE "_EndpointsPayload|_host_tiers|_host_at" -- scripts` is 0.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause.
- Equals-main moves are named per leg.
"All checks green" alone is not done.

Not yours: everything else, including `CHANGELOG.md` and `complexity_ledger.py` BASELINE. Public repo: no box ids.

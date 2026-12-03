# x17-benchrows: wave 3 of the remaining roadmap (free builds)

BASE: `origin/release/next` at its tip when you start (`434ef72d6` or later). It carries waves 1 and 2 (READS, RECS,
OPT, REFUSE, TERM, WORLD, GATE, KEY, KERN, PAGEUI, CANDUI, ADMIT, FEED, DECIDED, NODEUI), LEDGER and SCHEMA. Read
`git log --oneline -8 origin/release/next` first: each landing's body names what it changed, and a def this brief
names may have moved.
SPEC: § BENCHROWS below and `common.md`; where they differ, this brief wins. § BENCHROWS was re-read at `b2e042f76`: a count
or def marked (m) was measured there; anything else is [U] until your first link re-reads it. A **Decided:** line is
a decision already made: build it, never reopen it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper}.py`, `application/jobs/launcher/{held,opening,admission}.py`,
  `domain/{money_fold,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/wallet_store.py`,
  `infrastructure/{backend,data_root}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/inner/spawn.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **`tests/{test_security,test_spend,test_identity,factories}.py`**: add your facts under a heading of your own;
  never edit an existing test or helper there. If one must change, report it with the line instead.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own. A leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs
  it; name it in the report.
- **Five other chains build beside you** (SMALL and BENCHROWS of this wave, minus you; CONN, L4MENU, ENVDOOR and ACCT
  of the wave before, off `b2e042f76`). They share only these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `application/bench/node_context.py` | L4MENU `BenchTarget` · SMALL the two `admission_failures` call sites (l.~592, l.~645) |
| `optimizers/potter/dispatch/bundle.py` | L4MENU `l1_target_schema` · SMALL `Item` |
| `optimizers/potter/l1.py` | L4MENU the `l1_target_schema` call (l.~356) · SMALL the validator list in `parse_population` (l.~294-326) |
| `scripts/offline_run.py` | L4MENU `BehaviourTrace.inner_half`, `behaviour_keys`, `digests` · ENVDOOR the pacing setup · SMALL `outside_the_fence` only if its split breaks |
| `domain/cycle_state.py` | BENCHROWS one new projection def, nothing else |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_spend.py` | BENCHROWS its named call sites + its heading · others append |
| `tests/test_security.py` | ENVDOOR its named call sites · ACCT and SMALL their headings |
| `tests/test_{connectors,scoring,world_edges}.py` | each chain appends under a heading of its own |

  A "Decided (exception…)" line in § BENCHROWS outranks the read-only and test rules above for exactly the lines it names.

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- `scripts/gate.py --changed` and your test file are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's,
  and it runs the full gate on the merged group. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34` (about 1 in 3); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x17-benchrows` and the report as `out/x17-benchrows-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § BENCHROWS. A bench row's price and its misses are read off what ran, keyed on what ran
- **Fact**: three roadmap INVESTIGATEs (`docs/specs/roadmap.md` l.80-92, "bench — five head-to-head rows") each end as a
  rule built or a closed note. Re-read at `b2e042f76` (m): no landing since `8089a8b29` made any of them true (`git log -S` over
  `round_cells_ceiling` and `excluded_faulted` names only the landings that added the check and the coverage field; the only
  commit touching `head_to_head_price.py` is the error-type refactor `f4bec72c6`).
- **Owner**: `application/head_to_head_price.py` (m): `optimizer_round_price` l.103 prices a round per optimizer NAME over its
  newest 8 campaigns (`campaign.treatment.optimizer == optimizer`, l.108); `_arm_price` l.246 reads
  `selected.round_cells_ceiling(search)` as the round's cells (l.262) and `optimizers[selected.name]` as its calls (l.257).
- **Where the data lives**: every question is answerable here from what the offline world banks (`tests/world.py::World.campaign(
  optimizer, rounds, knobs)` runs real optimizers on `FakeBackend`/`FakeLLM`) or from tests' public fixtures. The offline world
  is synthetic: it answers the MECHANISM (what is counted, what is dropped, whether a bound holds), never the SIZE of an effect
  on a real model. Each link states what only a real run settles, and the read-only command an operator runs on their own data
  root for it. Nothing here invents a number.
- **Owns** (m, at `b2e042f76`): `application/head_to_head_price.py` (`optimizer_round_price` 2 hits in `promptpotter/`,
  `OptimizerRoundPrice|ArmPrice|HeadToHeadPrice` 12 hits across `head_to_head_price.py` 9, `read_params.py` 2,
  `presentation/cli/commands/launch.py` 3 (`_arm_line` l.514, `_human` l.524, `price_said` l.556)); `tests/test_spend.py` (add-only,
  shared: own heading "bench rows"; existing hits `optimizer_round_price` l.104, 2138; `optimizers=` l.2181-2185; `price.optimizers[`
  l.2227 are the callers the keying breaks: REPORT those lines, never edit them); `tests/test_scoring.py` (add-only, shared: own
  heading; `excluded_faulted` pins l.3257, 3693, 3816 stand). Read, never edited: `application/preflight.py::check_cap_funds_round`
  (l.78, a money check; `round_cells_ceiling|check_cap_funds_round` is 16 hits in 7 files under `promptpotter/` (m): `preflight.py`
  5, `dashboard_fold.py` 4, `head_to_head_price.py` 3, `wiring.py`, `optimizer_contract.py`, `optimizer_manifest.py`,
  `records/run_wiring.py` 1 each), `optimizer_manifest.py::round_cells_ceiling` l.378, `domain/results_health.py`,
  `domain/scoring.py`, `application/scoring/paired.py`, `infrastructure/llm/openai_compat.py`. Generated, landing-owned (regenerate
  on a `HeadToHeadPrice` shape change, never hand-edited): `docs/specs/openapi.generated.json` (12 hits), `webapp/lib/api/types.generated.ts`
  (6 hits). `read_params.py` is shared with FEED and NODEUI: this chain does not edit it (`HeadToHeadPriceParams` l.803 names the
  type only).
- **Build order** (links share the fold in link 1; 3 builds on 2): **1 -> 2 -> 3**. Link 1 is the owner's change; link 2 adds a
  measured column to the fold link 1 keys; link 3 is facts and a note.

- **Link 1 (source: "the round price keyed on treatment")**: the round price is keyed on the arm's treatment, not its name.
  STILL PRESENT (m). `optimizer_round_price(stores, optimizer: str)` pools the newest 8 campaigns whose `treatment.optimizer` equals
  the name, any knobs; `HeadToHeadPrice.optimizers` is `dict[name -> price]` (l.86, built l.186 from `{m.optimizer.name ...}`);
  `_arm_price` reads `optimizers[selected.name]`. The three `escalation_ladder` arms (`full`/`l1_l2`/`l1`, knob at
  `optimizers/potter/knobs.py` l.240, read by `escalation.py` l.112,124,132) are three `Treatment`s (`domain/treatment.py`: its
  `manifest` hashes the knobs, `optimizer_manifest.py::treatment` l.625) and read one price. **Decided:** the key is
  `Treatment.digest` of the arm's own selection, computed as the mint computes it
  (`res.optimizer.treatment(campaign_admits(res.cycle.config, res.chain), stores.block_packs)`, the inputs `mint.py` l.148,206 and
  `wiring.py` l.298 pass; `Treatment.digest` is "one treatment only where it agrees"); no digest-equal campaign has run means
  `None`, never a near treatment's price (honest traces: unobserved is unknown). "Enough campaigns" is one campaign with a paid
  round, the rule `optimizer_round_price` already has (`if not rounds: return None`); the 8-newest cap stays, per treatment.
  `HeadToHeadPrice.optimizers` is keyed by that digest and each `ArmPrice` names its `treatment` digest; the CLI's "Optimizer
  calls, as measured here" block (`launch.py::_human` l.536-543) prints one line per distinct treatment, naming the arm keys that
  carry it and the optimizer, in place of one per name. **Decided (the smell below, folded in: link 1 moves this shape
  anyway, so it moves once):** `ArmPrice.usd` is `float | None`, `None` where the arm's treatment is unpriced (today
  `optimizer_usd = 0.0`, l.258: a zero where the figure is unknown); `HeadToHeadPrice`'s total is `None` when any arm's is,
  and the CLI prints "unpriced: no campaign of this treatment has run" in place of a dollar figure, keeping today's
  "its arms leave its own calls out" line beside it.
  [U] pricing-time and mint-time digests agree for one arm: the module docstring says price and mint read one config
  (`mint.py::arm_config`), `merge_outside_run` lays it, but only a test settles it: fact (b) below.
  **Red at base**: (a) in `tests/test_spend.py` under "bench rows": mint two potter campaigns through `_minted(stores, net, layer)`
  (l.500; its `layer` lays `{"optimization": {"nodes": {"escalation": {"config": {"escalation_ladder": "full"}}}}}` and `"l1"`,
  the `nodes.<node>.config` shape `scripts/offline_run.py::campaign_config` l.470-475 lays), bill each a round at a different cost
  with `factories.py::billed_call` (as `_billed_optimizer` l.2133 does), then price each arm's treatment: the two prices differ and
  each equals its own campaign's round; at base `optimizer_round_price(stores, "potter")` returns ONE pooled figure for both
  (assert red). (b) the digest `_arm_price` computes for an arm equals the minted campaign's `Campaign.treatment.digest`
  (`mint.py` l.620). (c) a treatment no campaign ran prices `None` while a sibling treatment of the same optimizer prices.
  Grep: `git grep -n "treatment.optimizer == optimizer" -- promptpotter` 1 -> 0.
  **Decided (exception to the head's test rule, these lines only):** `tests/test_spend.py` l.104 (the import), l.2138
  (`optimizer_round_price(stores, "potter")` becomes a call on a treatment), l.2181-2185 (`optimizers={"potter": held,
  "capo": None}` is keyed by name), l.2227 (`price.optimizers[arm.optimizer]`) and any assert there on an unpriced arm's
  `usd == 0.0` are this chain's call sites: edit them mechanically to the new key and `None`, nothing else in those tests,
  so the tree is green. Generated spec files regenerate (landing-owned).
- **Link 2 (source: "a CAPO arm is admitted on its round CEILING")**: a plan prices a round at what it measured, and says when it
  could not. STILL PRESENT (m). `_arm_price` l.262 passes `selected.round_cells_ceiling(search)` (arms x panel + the parent's reads,
  `optimizer_manifest.py` l.378-391) to `_search_bought` as `per_round`, so an arm's `rounds` and `search_cells` are the ceiling's, shown
  as bought; the optimizer's calls beside it are measured (link 1). Admission on the ceiling is a different rule and stays:
  `check_cap_funds_round` (preflight.py l.78) is a money check, a mint refuses an arm whose cap cannot fund the worst round
  (`refuse_arm_below_round` l.~210 asks it), and the roadmap's figure (CAPO: 4,230 cells on 310 search rows) is that ceiling. This chain
  reports and never edits it. **Decided:** (1) the bound is pinned as a fact, since a ceiling a round can exceed is a hole in the
  admission: on `world.campaign(optimizer="capo", rounds=2)`, every closed round's walked cells (the sum over its
  `RoundClosedRecord.cells` and `panel_cells`, `domain/records/rounds.py` l.46-47, `walks()` l.84) is <= the cycle's
  `RunWiringRecord.round_cells_ceiling` (`records/run_wiring.py` l.75), for all four optimizers' offline legs. (2) `OptimizerRoundPrice`
  gains `cells` (mean cells BOUGHT per paid round: the walked cells whose row is not `cached`, the split `offline_run.py` l.~366
  `CELL_ROWS, ROW_SPLIT` already reads), read in the fold beside `usd` and `seconds`. (3) `_arm_price` uses the treatment's measured
  `cells` as `per_round` where link 1's price exists, else the ceiling; `ArmPrice` files which (`rounds_basis: "measured" | "ceiling"`),
  so a ceiling-priced `rounds` never reads as a measurement. For a `usd`-bound point the total cells are unmoved (the meter cuts at the
  dollar); what moves is `rounds`, which was under-counted at the ceiling. (4) A finished CAPO round's walked/ceiling ratio on the
  offline world is a mechanism read, not evidence about real CAPO: if the world never cuts an arm early (walked == ceiling on every
  round), say so in the report and close the size question as "needs a real run"; the facts (1)-(3) still land. **Only a real run
  settles the size**: the operator reads a finished CAPO cycle's `rounds/round_NNNN.json` (`cells`, `panel_cells`) against its
  `run_wiring` ledger record, read-only; after this chain `python -m promptpotter price-head-to-head <plan.yaml>` prints the
  measured cells per round once a CAPO campaign of that treatment has run.
  [U] which existing projection yields a line's `round_closed` records beside `LINE_SPEND_BY_ROUND` (`cycle_state.py` l.1344):
  grep `RoundClosedRecord` projections in `domain/cycle_state.py`; a new projection is the chain's only addition there (FEED and
  DECIDED edit other defs of that file: name the def you add in the report).
  **Red at base**: (a) bound: passes today (a bound fact; report the walked/ceiling pair per optimizer). (b) `OptimizerRoundPrice.cells`
  absent: `git grep -c "cells" -- promptpotter/application/head_to_head_price.py` rises by the field and its reads; the test is
  a capo campaign of 2 rounds, `optimizer_round_price(...).cells == the rounds' mean bought cells` (red: no field). (c) an arm priced
  from a measured CAPO treatment reads `rounds_basis == "measured"` and one with no campaign `"ceiling"` (red: no field).
  **Report, not edit**: `preflight.py::check_cap_funds_round` — if the walked/ceiling gap proves wide on a real run, the roadmap's
  question "admit on the expected cost" is a change to this money check; the chain reports the grep and the line it would change
  (`cells = selected.round_cells_ceiling(search)` l.91), never edits it. `tests/test_spend.py` l.2200-2240 pins the plan "to within a send
  of each arm's ceiling" and `(2, 1)` rounds at l.2237: those hold while no CAPO campaign has run (ceiling basis); report if one breaks.
- **Link 3 (source: "does an errored cell bias a head-to-head?")**: closed as a note, with the pins the read lacks. Read at the tip
  (m), the roadmap's "unknown whether the row banks the answer or a miss" has four answers, one per path:
  1. A call whose first attempt ends `finish_reason=error` and then passes a schema repair banks the REPAIRED answer:
     `openai_compat.py::_one_attempt` l.~700 special-cases only `length`; `_climb_retry_ladder` l.554-660 re-asks, `LLMResponse.finish_reason`
     is the FINAL attempt's (`base.py` l.164-170) and the first's is `schema_repair_errors[0].finish_reason`.
  2. A cell is measured behind a connector: this repo sees only the backend's final `StepUsage.finish_reason` (`domain/spend.py`
     l.99; tokens are summed across every attempt), so a repaired-from-error cell reads as clean here and only its token sum shows the
     retry. That is a fact of the backend's wire, not of this repo; it is not built (no field this repo could fill).
  3. A repair that never validates is a measured MISS of the configuration, never a hole: `sample_measurement.py` l.441-458
     (`_OUTPUT_FAILURE_CODES`); a reply with no answer at all (`content_empty` transient, `NO_RESULT`) is a DEPRECATED row, scored
     0.0 and counted in the arm's level (`results_health.py::classify_result` l.~120-170; `tests/test_scoring.py` l.2796-2808 pin
     "the row is no miss" -> scored at 0.0).
  4. An errored cell is a miss where charged (`MeasuredCell.charged`: CLIENT, PARAMETER_REFUSED, PIPELINE, HALTED, UNKNOWN,
     `phases.py::ERROR_CATEGORY_INFO` l.896) and a hole where not (SERVER, CONNECTION, ...): a hole is dropped from a pair and
     counted (`GradedCell.scored` `scoring.py` l.501-505, `paired.py` l.241,273 `Coverage.excluded_faulted`, printed
     `"N errored"` by `views/render/primitives.py::fmt_coverage` l.58), and a deprecated or charged row stays in the pair as a miss.
  So an errored row biases a pair in exactly two named ways, both already served: a route that ends `error` more often scores
  lower on rows the provider dropped (misses, counted `N deprecated`, `views/render/phase.py` l.164-179), and holes thin one arm's
  rows (counted, and the pair reads `PARTIAL`, never `COMPLETE`, `paired.py` l.255-262). **Decided:** closed note, no mechanism:
  the hole-versus-miss split is a deliberate rule (`tests/test_scoring.py` l.2870-2885: a deprecated row counted as a hole "would
  halt a healthy cycle"), so the question the roadmap asked ("the hit rate of error rows against the arm's other rows") has no value
  for a deprecated or charged row (its grade is a miss by definition) and none for a hole (never graded, `dashboard_rows.py` l.96-101).
  What would show a lopsided drop is the per-arm counts the readouts already print; the chain builds the pins the rule lacks:
  **Red at base** (each a fact that fails today only where noted): (a) `tests/test_spend.py` under "bench rows": a structured call
  whose first reply is `completion('{"plan": "abc', model="m")` with `["choices"][0]["finish_reason"] = "error"` (the mutation
  `test_spend.py` l.772 uses for `length`) and whose second is valid banks the second: `response.parsed` is the second,
  `[a.finish_reason for a in response.schema_repair_errors] == ["error"]`, final `finish_reason` `"stop"` (passes today: a pin);
  the same first reply with a schema-valid body ("error" with a parseable prefix) is NOT re-asked at base (only `length` is): assert
  that, and report it as the one open shape (a `finish_reason=error` reply that parses is banked as an answer; whether a provider's
  `error` can carry a valid but cut body is a real-run question). (b) `tests/test_scoring.py` under a heading of its own, a table on
  `paired.py::read_pair` (as `_read_pair` l.3790-3816 calls it): A's row 2 charged `PIPELINE`, row 3 deprecated, row 4 hole `SERVER`;
  B answers all: `(scored, excluded_faulted)` = `(n - 1, 1)`, A's two scored misses lose to B (`flips.lost == 2`), the hole counts only
  in `excluded_faulted` (red only if the split moves). **Only real data settles** whether any arm's drops are lopsided: the operator
  reads, read-only, each arm's `deprecated` count in a finished cycle's `readout.log` and the pair's `errored` count from
  `python -m promptpotter evidence <subject>` (its coverage line); a gap in those two numbers between arms of one pair is the finding,
  and the rule it would earn (a pair that reads `SELECTED_BY_FAULT` when one member's holes exceed the other's) is NOT built until a
  real pair shows it.
  **Report** (rows to file, not edit: `roadmap.md`/`code-debt-cleanup.md` are landing-owned): close "INVESTIGATE — does an errored
  cell bias a head-to-head?" with the four paths above; file under `code-debt-cleanup.md` one row: "a cell repaired from a
  `finish_reason=error` first attempt is indistinguishable from a clean one on the connector's wire (`StepUsage.finish_reason` is the
  last attempt's); root: the backend reports the final attempt only" (a backend contract, asked of it, not built here).
- **Smell, folded into link 1**: `ArmPrice.usd` (l.269) is `cells * cell.usd + opened * optimizer_usd` with
  `optimizer_usd = 0.0` where the optimizer is unpriced (`held is None`, l.258). Link 1's Decided line closes it; every renderer of
  `ArmPrice.usd` / the plan total (grep `\.usd` in `launch.py` and `webapp/` readers of `HeadToHeadPrice`) reads `None` as unpriced.
- **Deletes / adds** `+110 / -25` [est]: link 1 `+30 / -20` (the digest key, the arm's `treatment`, the per-treatment CLI line, the
  name-keyed dict and `{m.optimizer.name ...}` comprehension go); link 2 `+35 / -5` (`cells`, the basis, one projection); link 3
  production `+0 / -0`, facts `+45` in tests. **Wipes**: none (nothing on disk reshapes: the price is a read; `Treatment` and the
  ledgers are unmoved). **Equals-main**: decisions per leg UNMOVED on every optimizer (no optimizer or scoring code is edited);
  `behaviour_keys.json` and every treatment digest unmoved; the only generated files that move are the `HeadToHeadPrice` entries
  of `openapi.generated.json` and `types.generated.ts`.
- **Deps**: none (reads only). Shares with ADMIT: nothing edited (ADMIT edits `preflight.py` defs other than `check_cap_funds_round`;
  this chain only reads it and reports); shares tests with every chain in the batch: `tests/test_spend.py` and `tests/test_scoring.py`
  (add-only, own heading each).

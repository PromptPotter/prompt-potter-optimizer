# r31d-read-loads-what-it-shows: a bench reads the filed standing, an outline hangs an inner tree as one row, only a writer lands a code move, and the boot warms what the listing opens on

## House rules
**Model: Sonnet.** **BASE: `scn/r31d`** (the orchestrator cuts it on `8baa95678` plus one holdout commit, Link 0). Every `file:line` and count below was re-read at `8baa95678`
(planned at `20b1bdf9a`; r15a `7125a58db`, r20b `8140d8aa3` and h15b `8baa95678` landed since): recount each at your base and cite ledger rows by their bold title. `briefs/common.md` binds you; where it differs,
this brief wins. **It differs:** (1) you file NO ledger row; what you cannot close stops that link on a pushed green prefix and
is said in the report, under R31; (2) `gate.py --against` takes a REVISION, your base (`scn/r31d`); (3) no xdist, no WSL gate.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r31d-read-loads-what-it-shows scn/r31d`; if
`origin/wip/r31d-read-loads-what-it-shows` exists, continue from it (common.md § successor).
**NOT LANDED:** `git log --oneline --grep "r31d" origin/release/next` prints nothing; `git grep -c "def read_entry" -- promptpotter/application/maintenance/landing.py` prints 0.
**WAITS-ON:** r22 landed (`git grep -c "lift: StandingLift | None" -- promptpotter/domain/run_standing.py` prints 1) and
r31-cold-reads landed (`git grep -c "def _catch_up" -- promptpotter/infrastructure/store/read_model.py` prints 1). Both held at `8baa95678`.

**ROOT (R31):** a read loads only what it shows; a code move is paid by a writer, never a read.
**ROWS IT DISSOLVES** (ledger § R31, all four): **An outline serves every inner round's candidates**, **The first read after a
code move or a restart refolds or resumes what it shows**, **A line's bench descends into every inner ledger for one filed
float**, **A read door lands and sweeps**. R31 leaves the ledger with them: delete its section and its table row, and
recount nothing else (name each ledger hunk in a commit body).
**FILE SET (every file the chain may edit):** `promptpotter/domain/bench.py`, `promptpotter/application/bench/line.py`,
`tests/factories.py` (one constructor), `promptpotter/application/hierarchy_subtree.py`, `promptpotter/domain/hierarchy.py`,
`promptpotter/application/mask/tree_lens.py`, `promptpotter/presentation/api/served_contract.py` + the generated contract files
(`docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`, `webapp/lib/api/types.generated.ts`,
`webapp/lib/served-values.generated.ts`, each by the repo's builder, never by hand), webapp files a probe in Link 2 names,
`promptpotter/application/maintenance/landing.py`, `promptpotter/application/embedded_run.py`,
`promptpotter/presentation/cli/main.py`, `promptpotter/application/jobs/reaper.py`, `promptpotter/application/health.py`,
`docs/operations/persistence-and-state.md`, `docs/specs/code-debt-cleanup.md` (R31's section). The judge
(`tests/journeys/`, `scripts/offline_run.py`, `scripts/gatehouse/`, `scripts/gate.py`) is NOT in it: your base carries its
one change (Link 0).

**Shared with running chains:** r15b runs beside this chain. Its files: `domain/pass_kinds.py`, `scoring/search_point_scorer.py`, `runner/measure.py`, `bench/node_context.py`, `bench/held_out.py`, `domain/optimizer_contract.py`, `initialization/origin.py`, the four optimizers' `members.py`, the example plugin, `tests/rules/test_election.py`, `docs/methods/candidate-elimination.md`, the ledger § R15, the CHANGELOG. This chain touches NONE of them: its only shared file is `docs/specs/code-debt-cleanup.md`, in § R31 and the R31 table row (a different hunk from § R15's), and it edits no CHANGELOG line. The one soft overlap is `SERVED_CONTRACT` and the generated contract files: if r15b lands first and moved the served shape, regenerate at your tip with the builders and name old -> new from the then-live value (a rebase conflict in a generated file is resolved by regenerating, never by hand).
**No paid call. No new test function** (tests/CLAUDE.md: the default is none; the legs below and `gate.py --against` are the proof).

## Re-tests, planned at `20b1bdf9a`; the code each reads did not move at `8baa95678` (read before building)
Run on a copy of the nested entry's L4 home (`.gate_cache/legs/nested/potter/<key>/potter/data`, the `l4` leg: `offline_run.py::L4`,
"the nested entry's L4 campaign"), copied to a scratch dir, `PROMPTPOTTER_HOME` pointed at the copy, current landing key `2fe054c24283340f` (unmoved at `8baa95678`). `Root.at` is gone (r20b): a script opens its root with `landing.entry_root()` once and hands it down.
Build it on your clone with `python scripts/offline_run.py --straight --l4` (the gate's `offline-run` files the same home).
1. **Outline:** `answer_read(HierarchySubtreeParams(address=<the L4 outer>))` served 63 rounds and 63 candidates below 21 inner cycle
   rows, 396,422 bytes of JSON for the whole subtree. Re-test target: 0 rounds, 0 candidates below an inner cycle row.
2. **Warm:** with `read_model._CODE` set to another string (a code move) and `file_checkpoints()` run first (a tick with no tail held:
   `LedgerIndex._registry` had 0 entries), the first `HierarchyParams(depth=1)` read folded **27,817 lines** (`_Feeder.line` calls), 0 resumed. Row says 0. A
   fresh process on valid checkpoints folded 3,503 lines and resumed 53; those are folds under `CHECKPOINT_EVERY_LINES = 500`
   (`read_model.py:223`) that `_file` never files, so a cold process refolds them whole (cheap per fold; the row's target is "0 lines
   after the warm, in the same process", which Link 4 makes true).
3. **Bench:** a cold `HierarchyParams(depth=1)` read opened 24 `LedgerIndex` entries, **21 under `.inner`**, every one first opened at
   `bench/line.py:828` `bench_line` <- `line.py:811` (in `cycle_bench :808`) <- `hierarchy_listing.py:418 campaign_entry (:404)` <- `list_hierarchy :543`
   (`campaign_store.py:314 spend`). Target: 0 inner.
4. **Door:** `answer_read(HierarchyParams(depth=1))` over a copy of the older-key home (key `fa075e04952748be`, one step pending:
   `steps.py:2386`'s row, `_bench_read_is_one_sum :2219`) **answered and moved 75 files** (every inner `.stamp`, ledger and `export.json`: a
   landing in place). Target: it raises and moves 0 files. NOTE: `enter` also sweeps (`reaper.sweep` -> `_reap` opens every
   cycle's index, inner trees too), so any measure of a listing through `answer_read` at base includes 21 inner indexes of the
   sweep's own; measure bullets 1-3 through `HierarchyParams(...).answered(Caller(stores))` after `landing.entry_root()`.
Scripts used: write your own from the above (a counter on `read_model._Feeder.line`, `_CheckpointedTail._resumed`, and `LedgerIndex.of`).

## Symptoms
1. A line's bench reads the whole line's spend to price one lift: `bench/line.py:828` `spend=stores.campaigns.spend(campaign.root_hop, LINE_SPEND).spend,`
   (read at `:403` as `line.spend.search_incurred_usd`, its only reader), though `RunStanding.search_usd` (`domain/run_standing.py:298`, "USD the
   SEARCH had incurred at this close") is filed and is the denominator `_climb` already uses (`run_standing.py:238`) beside the
   same lift. `live_cycle_run` (`line.py:776`) already loads the index and `standing` (`:779-780`).
2. An outline hangs every inner round: `hierarchy_subtree.py:573-583` `_outline_cycle` children `[*self._rounds(cycle, siblings), *cycle.unplaced]`.
   `InnerCycleOutline.children` (`domain/hierarchy.py:506`) is typed `list[HierarchyRound | InnerCampaignOutline]`, its docstring says
   "its own address serves it whole".
3. A read lands and sweeps: `embedded_run.py:71-77` `answer_read` -> `await params.answered(Caller(await enter(stores)))`; `enter`
   (`:56-65`) is `landing.entry_root` then `landing.land_at_entry(root, ...)` (both `asyncio.to_thread`, r20b) + `sweep`. The CLI lands every verb but four (`cli/main.py:174 lands_at_entry: bool = True`; `False` at `:570,659,668,701`;
   `main()` opens `root = landing.entry_root()` once (`:853`, r20b) and `:877-878` `if args.command in _LANDS_AT_ENTRY: landing.land_at_entry(root, every_treatment=False)`), its read verbs (`Verb.read` rows, `trail`) among
   the landers. The server's own read door refuses a root the boot has not landed: `presentation/api/deps.py:30` (`served_root`, `app.state.root` unset before `lifespan` lands it).
4. The first read pays the warm: `reaper.py:130-140` `periodic_sweep`'s first pass is `prices` only (`steps = prices = [...]`), the
   sweep (and `file_checkpoints`, which files only what THIS process holds, `read_model.py:1570`) waits `SWEEP_EVERY_S = 900` s
   (`reaper.py:23`). A server started after a code move holds no tail at its first tick, so nothing is filed and nothing is resumed
   (Re-test 2). Desk: a cold `list_hierarchy(depth=1)` 130.7 s, on valid checkpoints 34.9 s.
5. `/health` says nothing of it: `health.py:186-214` `probes` rosters backends, sign-in, keys, channel, page, door, `home:fold-checkpoints`;
   no probe says the warm.

## Owns (every holder, counted at `8baa95678`; recount at your base)
- `LiveCycleRun` (`domain/bench.py:229`, 7 fields): holders `bench.py` (def, `verify_admission :310`, `BenchLineFacts.run :339`), `line.py:28,164,776,791,816`,
  `tests/factories.py:637` (the one constructor outside `line.py`). Not served: no webapp or generated-file hit.
- `BenchLine.spend` (`line.py:165`): holders `line.py:403` (read), `:828` (the one `BenchLine(` constructor). `SpendRollup` import `line.py:71` is its only use there.
  `LINE_SPEND` stays imported at `line.py:50`: `line_outlay :681` is a WRITER's read (it stamps a close).
- `_outline_cycle` (`hierarchy_subtree.py:573`, 1 caller `:570`), `_rounds` (still `_cycle :599`, its children `:602`), `InnerCycleOutline` (holders: `domain/hierarchy.py:500`,
  `hierarchy_subtree.py:51,574`, `mask/tree_lens.py:18,56,141`, `scripts/build_ts_types.py:610`, `webapp/lib/api/types.ts:19,31,40,43`,
  `webapp/lib/derivations/candidate-views.ts:3,41,64`, `lineage-candidates.ts:7,39,103`, `webapp/lib/types/candidate.ts:4,35`,
  `webapp/lib/state/lineage.tsx:94`, `tests/journeys/served_leg.py:57,798-800`).
- `answer_read` (`embedded_run.py:71`): holders `tests/journeys/served_leg.py:43,248,260,273,825`, `scripts/offline_run.py:126,1155`, `read_params.py:151` (a docstring).
  `enter` (`:56`): `embedded_run.py:68,69,104,144`, `tests/edges/factories.py:28,348`.
- `land_at_entry(root, *, every_treatment)` (`landing.py:801`; `entry_root :791`; `_landed :786`): callers `main.py:74`, `worker.py:69`, `admin_bot.py:238`, `cli/main.py:878`, `embedded_run.py:61`, `tests/edges/test_api_perimeter.py:80` (6; `teleprompter.py:41` calls `entry_root` for a config check and lands nothing, not a reader of the data root: untouched);
  `Verb.lands_at_entry`: `cli/main.py:174,570,659,668,701,822` (6; `_LANDS_AT_ENTRY` itself `:822`, used `:877`).
- `periodic_sweep` (`reaper.py:130`): `main.py:107` (the one caller). `file_checkpoints`: `reaper.py:16,122`. `sweep_dead_cycles` (`:89`) tenant walk: `reaper.py:98-100`.

## The keys
- **Landing key `L`: not moved.** Nothing here changes a file's on-disk form. Check: `python scripts/build_specs.py` leaves `promptpotter/infrastructure/landing_key.json` byte-identical.
- **`SERVED_CONTRACT`** (`presentation/api/served_contract.py:4`, `4ee2748c1a8b1294` at `8baa95678`; r20b moved it from `c2cefd7159798280`) moves ONCE, in Link 2 (`InnerCycleOutline.children` narrows); name old -> new.
- Never moved: every behaviour key, built-in fingerprint, `WORLD`, treatment digest, cell address, decision, request.

## Order
Link 0, 1, 2, 3, 4. Link 4 last: its proof measures what Links 1-3 left for the first read.

## Link 0 [no key]. The holdout is your base; you do not write it
Your BASE is the scenario branch `scn/r31d` (one commit on the release/next tip, written by the orchestrator, not by you:
`tests/CLAUDE.md` § The holdout). It changes one def, `served_leg.py::outline_of`, to the contract Link 2 builds toward:
an outline hangs an inner tree as ONE row (its label, spawn, standing and deep facts, and any unplaced inner campaign);
its rounds and candidates come only on expand (the inner campaign's own address), and an outline is stamped by no lens.
`nested_reads_as_top` still equates the outer's outline with `outline_of(<own read>)` at every moment and lens it reads.
**Leave it byte-for-byte:** `git diff scn/r31d HEAD -- tests/journeys scripts/offline_run.py scripts/gatehouse
scripts/gate.py` at your tip shows only the "how the judge reaches the code" hunks your commit bodies name (an import or a
renamed call), never a changed expectation.
**Your first check, before any code (it proves the judge judges):** at your base, build the L4 legs
(`served_leg.py::_L4`: the nested entry and `l4-pin`) and run their invariants: `nested_reads_as_top` must read RED, the
outer's outline still hanging an inner cycle's rounds. Print the one line it said. A green there means the holdout judges
nothing: stop and report. Link 2 turns them green.

## Link 1 [no key]. A bench reads the filed standing
**Wrong (at base):** Symptom 1. The bench opens every inner ledger of the line to learn one float the cycle's own standing filed at its last close.
**The decision:**
- `LiveCycleRun` (`domain/bench.py:229`) gains `search_usd: float | None`, after `reelection`, commented "``RunStanding.search_usd``: the USD the search had incurred at the last close; ``None`` until round 0 closes or on unpriced tokens (unknown, never 0)".
- `live_cycle_run` (`line.py:791`) fills it: `search_usd=None if standing is None else standing.search_usd`.
- `BenchLine.spend` (`line.py:165`) is deleted with its `spend=` argument at `:828` and the `SpendRollup` import (`:71`). `read_bench` (`:403`) passes `usd=line.run.search_usd`.
- `tests/factories.py:635` constructs `LiveCycleRun(..., search_usd=None)`. A named hunk; no other test edit.
- `evidence/head_to_head.py:502` and `head_to_head_price.py:110` keep `spend(root_hop, LINE_SPEND)`: a head-to-head read prices a comparison by round (`by_round`) and opens that ledger on purpose; not a listing. Not touched.
**What it divides, stated exactly (say it in the commit body):** the bench's lift is the SELECTION'S BENCH PASS's own reading (`vs_origin.headline`, `domain/bench.py:549`), filed when that pass ran and bound to the current selection (a pass is refused while a run
is selecting, `PassRefusal.SELECTING`); it is NOT `standing.lift`, which `_climb` divides (`run_standing.py:238`), so do NOT write that the two read "the same lift". The divisor is the search incurred AT the last close, the figure `line_outlay`
stamped on this cycle's standing (`line.py:681`, the same `LINE_SPEND` read this link deletes from the listing path); before, it was the line's spend now, which also counts a round paid for and never closed. So `lift_per_usd` reads: the pick's measured bench lift per
search dollar incurred to the last close. Both are one filed standing's: `_grade_line` reads the pass OF the last close's selection (`line.py:420-421`, `passes.pass_of(standing.key)`), and the divisor is that same standing's `search_usd`. When the pass ran does not enter: it measured that pick on a fixed bench. A round that closed after the pass without re-electing moves the divisor and not the pick, so it reads as the run's spend to date for that pick. This is not a gap and is not filed. A standing `None` divides nothing: `LiftCost.of` says `UNPRICED_TOKENS`, never 0.
`bench_scored` records filed from now on carry it; no filed record is rewritten (no key).
**Holders:** Owns above. **Probes:** `git grep -cE "self\._screened else|money_on\(self\.path\)\.claimers|LINE_SPEND\)\.spend,$" -- promptpotter` 1 -> 0; `git grep -c "line\.spend" -- promptpotter` 1 -> 0;
Re-test 3: cold `HierarchyParams(depth=1)` opens inner indexes 21 -> 0 (print the new total of indexes opened).
**Parity:** one read function (`cycle_bench`) behind every door: listing (`hierarchy_listing.py:418`), `commands/measuring.py:83` (files `bench_scored`), the dashboard, `evidence/head_to_head.py:491-493`; CLI, `/potter-run`, embedded, REST and webapp read it through those.
**Keys:** none. **Ledger:** strike the **A line's bench descends into every inner ledger for one filed float** bullet.
**Proof:** `gate.py --changed`; at the tip `--against 5b47fdc33` (`scn/r31d`) names every leg whose bench `cost` moved (a leg that spent after its last close) with old -> new; a leg whose cost did not move proves nothing moved. Any other digest moving stops the link.

## Link 2 [SERVED_CONTRACT]. An outline hangs an inner tree as one row; its rounds come on expand
**Wrong (at base):** Symptom 2: 63 rounds / 63 candidates served below 21 inner cycle rows (Re-test 1; 985,807 bytes on the desk), while the type's own docstring says each inner campaign is "read whole at its own address".
**The decision:**
- `hierarchy_subtree.py::_outline_cycle` (`:573`) drops `self._rounds(cycle, siblings)`: `children=list(cycle.unplaced)`; its `siblings` parameter and the call-site argument (`:570`) go. `_outline`'s `shapes` and `_deep` stay (the row's label, spawn, standing and deep facts are the outline's).
- `InnerCycleOutline.children` (`domain/hierarchy.py:506`) narrows to `list[InnerCampaignOutline]`, described "Any inner campaign it holds unplaced; its rounds come at its own address". `HierarchyCycle.children` (`:459`) is unchanged.
- `mask/tree_lens.py`: an `InnerCycleOutline` is stamped nothing and loads no mask record: `:56` and `:141` test `HierarchyCycle` alone; the `HierarchyRound` comprehension at `:143-149` keeps its `isinstance` (a cycle's rounds).
  A lens read of an outer thus loads no inner campaign's mask. `lens_*` fields of an outline's `deep` stay `None`.
- Regenerate the contract files with the repo's builders (`scripts/build_specs.py`, `scripts/build_ts_types.py`; the gate's generated-file checks name them) and write the new `SERVED_CONTRACT`.
- **Readers, grepped at `8baa95678` (`git grep -nw InnerCycleOutline -- webapp promptpotter ':!*.generated.*'`; `git grep -nE "lens_shift|lens_fork|lens_criterion|lens_top" -- webapp promptpotter scripts ':!*.generated.*'`):**
  - Lens facts on an outline: NO reader in `webapp/lib`, `webapp/app`, CLI or engine; only the two stampers (`hierarchy_subtree.py::_deep :590-592` already writes `None`, `tree_lens.py:166-168` stamps a `HierarchyCycle`). `CycleDeep` is the one type a cycle and an outline share, so its `lens_*` fields stay (a cycle's own read serves them); an outline's are `None` by `_deep` alone.
  - An outline's children: ONE reader, `childNodes` (`lineage-candidates.ts:39`, `node.children.flatMap((c) => c.children)`), feeding `candidateBars` (`candidate-views.ts:64`, which keeps only `inner_cycle` rows, so the rounds' candidates it flat-mapped were already dropped) and `cycleOf` (`:103`). What it reads instead: a viewed run's own tree is read at ITS campaign address (`lineage.tsx:33,43`, `subtreeRead(campaignAddressOf(viewed.path))`), whose cycles are whole; an outline row is only ever a hung row of an outer's tree, drawn as a bar, so nothing reads an outline's rounds. `lineage.tsx:94` reads `e.facts.deep?.rests_on`, which stays.
  - **Decision:** the field narrows (above), no webapp field is dropped; the webapp edit is a TYPE-FOLLOW in `lineage-candidates.ts` and `candidate-views.ts` ONLY if `npm run typecheck` (the web lane's `tsc`) names an error there (the `flatMap` over the narrowed union); `types.ts`, `candidate.ts`, `lineage.tsx` are not edited. A web test that reds on served values is fixed by regenerating `served-values.generated.ts` through its builder, never by hand. Any other webapp edit is out of this link: report it.
**Holders:** Owns above. **Probes:** Re-test 1: 63/63 -> 0/0 below an inner cycle row and bytes of the outer read 396,422 -> (print); `git grep -c "_rounds(cycle, siblings)" -- promptpotter` 2 -> 1; report lines folded and indexes opened by the outer subtree read before -> after (a measure, not a gate; `_placed` still reads the inner cycles' deep facts).
Leg proof: `nested_reads_as_top` green on `(NESTED, "")` and `(FULL, "l4-pin")`; `candidates_its_own` unmoved.
**Parity:** the outline is one served body (`HierarchySubtreeParams`): REST, MCP/host, CLI `cycles`, the webapp read the same one.
**Keys:** `SERVED_CONTRACT` moves; `L` does not. **Ledger:** strike **An outline serves every inner round's candidates**.

## Link 3 [no key]. Only a writer lands a code move
**Wrong (at base):** Symptom 3 and Re-test 4: a read of a home at another landing key landed it in place (75 files moved), after which older code refuses it; and `enter` sweeps, so a first read opens every cycle's index.
**The decision. Doors that LAND (writers):** the server's boot (`main.py::_open_server`), every CLI verb that writes, `embedded_run.enter` (`run_campaign`, `run_head_to_head`, `host_dispatcher`), `worker.py:69`, `admin_bot.py:238`: unchanged (each already reads `root = entry_root()` once, then `land_at_entry(root, ...)`, r20b). `teleprompter.py:41` `compile_loop` opens a root only to state a config layer, lands and reads no data: untouched.
**Doors that only READ:** `embedded_run.answer_read`; the CLI's read verbs (every `Verb.read is not None` row, and `trail`); the server's HTTP reads (already: `deps.py:30`, they follow its boot landing). **Never landing, never refusing:** `land-data`, `reset`, `offer-extras`, `deploy-wait` (`cli/main.py:570,659,668,701`).
- **One shape at every door (r20b): the door opens its `Root` ONCE (`root = entry_root()`) and hands it to the one entry check; nothing opens it twice.** `landing.py` gains `read_entry(root: Root) -> None`, beside `land_at_entry(root, *, every_treatment)` (`:801`), same argument and same return: `if _landed(root): return` (`_landed :786`: the stamp's key is this code's), else raise `UnavailableError`, `code="data_root_unlanded"` (the code `deps.py:30` and `_refusal :496` already use), saying which key the stamp holds and which this code reads and naming the landing to run: `promptpotter land-data` (its dry run first: `NextAct(field="dry_run", ...)` as `_refusal` spells it), or the server's start. It lands nothing, sweeps nothing, writes nothing (the root is already open).
- `embedded_run.py` exact shape (`enter` keeps `entry_root`, `land_at_entry(root, ...)` and `sweep`; `answer_read` swaps the middle and drops the sweep; two private helpers hold what both share, so neither body repeats the other):
  ```python
  async def _opened() -> Root:            # the host door's one open of its root
      setup_logging()
      return await asyncio.to_thread(landing.entry_root)

  def _account(root: Root, stores: Stores | None) -> Stores:
      return build_stores(registered_or_default_identity(root), root=root) if stores is None else stores

  async def enter(stores=None):
      root = await _opened()
      await asyncio.to_thread(landing.land_at_entry, root, every_treatment=False)
      stores = _account(root, stores)
      await asyncio.to_thread(sweep, stores.root)
      return stores

  async def answer_read(params, stores=None):
      if not params.host: raise NotFoundError(...)          # unchanged, before any open
      root = await _opened()
      await asyncio.to_thread(landing.read_entry, root)
      return await params.answered(Caller(_account(root, stores)))
  ```
  Update the two docstrings (`:71-74` "past `enter`" -> "past `read_entry`, which refuses where `enter` lands"; `enter`'s mentions of "swept" stay).
- `cli/main.py`: `Verb.lands_at_entry: bool` (`:174`, comment `:171-173` rewritten) becomes `entry: Entry = Entry.LANDS` (a `StrEnum` above `Verb`, three members `LANDS`, `READS`, `AS_IS`, one comment each). r20b's `_LANDS_AT_ENTRY` set (`:822`, one boolean filter) is NOT already this split (it cannot tell a reader from a never-landing verb), so it is replaced: `_ENTRY = {verb.name: verb.entry for verb in VERBS}` (`:822`), and the `:877-878` `if` becomes, inside the existing `try`, after the one `root = landing.entry_root()` (`:853`, untouched):
  ```python
  match _ENTRY[args.command]:
      case Entry.LANDS: landing.land_at_entry(root, every_treatment=False)
      case Entry.READS: landing.read_entry(root)
      case Entry.AS_IS: pass
  ```
  `read_verb`'s `Verb(...)` (`:742`) gains `entry=Entry.READS`; the `trail` row (`:689`) gains `entry=Entry.READS`; the four `lands_at_entry=False` rows (`:570,659,668,701`) become `entry=Entry.AS_IS`. `Entry` collides with nothing: `git grep -nw "Entry" -- promptpotter/presentation/cli` must print only this class and its uses before you write it. No second set of verb names.
- **Refusal catalogue (R17):** `data_root_unlanded` is already a served code (`shared/errors.py:165` `Served503`, `deps.py:30`, `landing.py:503`); mint nothing. `read_entry` raises the same `UnavailableError` type with its own text: a stamp that is absent says "never landed", a stamp at another key names both keys, and a stamp of NEWER code says land-data will refuse too (`last_landing`'s version rule): it reads the stamp, not a guess.
- **The desk's flow still has no manual step:** pull, then the operator starts the server (`:8001`): `main.py::_open_server` (`:73-74`: `root = entry_root()`, `land_at_entry(root, every_treatment=True)`) lands the root at boot, `deps.py::served_root` answers after it, so the webapp's reads never meet `read_entry`. Only a CLI read verb run BEFORE that start (or on a box not yet restarted) refuses, naming `land-data`; `health`, `mcp` and every launching verb keep landing (`Entry.LANDS`, the default). `machine-status` is a `Verb.read` row, so it READS: on a box whose code moved and whose server has not restarted it refuses, naming `land-data`; say this in the report.
- **Homes read through `answer_read`/`read_entry`, named:** the journeys' legs (`conftest.py:108` sets `PROMPTPOTTER_HOME` to each leg root, then `ServedLeg.read`), `served_leg.py:248,260,273,825` and `offline_run.py:1155`. Each is stamped by the writer door of the tree that built it, so before building this link run, over every `legs.roots()` (`conftest.py:40`) of the store (a throwaway one-liner, not committed), `last_landing(Root(root).projects_root).key == landing_key()` and print the count `N of N`; any root not stamped stops the link and is named. `equals-main` reads NO home through a door: `offline_legs.py::equals_main` compares trace and derived-file digests of the base's entries by file (`moved_against`), the base's homes having been built and read by the BASE's own code in its scratch worktree (`base_entries`), so `read_entry` never meets them. `scripts/build_ts_types.py --served` builds stores directly (`entry_root()` + `check_every_treatment`), no door. `tests/edges/test_landing.py` is the only test that drives the CLI main; run it.
- **Journeys keep working:** the leg store's homes are stamped by the writer doors of the tree that built them, and a leg's key hashes `ENGINE_RUNTIME` (`scripts/last_green.py:16`, which names `promptpotter/`, so `landing_key.json`): a tree that moves the key rebuilds its legs. So `served_leg.py:248,260,273,825` (`answer_read(..., stores)`) read homes stamped at this code's key and pass the check; `conftest.py::otherwise_than_filed`'s "a read in place wrote its records" assertion (`:97 otherwise_than_filed`, the assertion `:112`) now holds by construction rather than after a write. A `--entry NAME=HOME` home handed at another key is refused, naming `land-data`, where it was landed in place and failed the same assertion: no journey file is edited. `scripts/offline_run.py:1155` reads after its own run, stamped.
**Holders:** Owns above (`land_at_entry` 6, `lands_at_entry` 6, `answer_read` 8). **Probes:** `git grep -c "lands_at_entry" -- promptpotter` 6 -> 0; `git grep -c "def read_entry" -- promptpotter` 0 -> 1; `git grep -nE "sweep|land_at_entry" -- promptpotter/application/embedded_run.py` the `answer_read` body names neither; `git grep -c "entry_root" -- promptpotter/application/embedded_run.py promptpotter/presentation/cli/main.py` 1 in `embedded_run.py` (`_opened`) and 1 in `cli/main.py` (`:853`): no door opens its root twice. `docs/operations/persistence-and-state.md` gains one sentence after its landing paragraph (the line beginning "**A reshape of run data's on-disk form"): a CLI read verb on a root another code landed refuses `data_root_unlanded` naming `land-data`; the server's start lands it. (The doc says nothing of a cold first read today; Link 4 adds its sentence beside this one.)
Re-test 4 on a copy of the older-key home, tree digest taken as `conftest.py::_records` takes it: `answer_read` raises `data_root_unlanded` and `moved 0` (was 75). Then `python -m promptpotter land-data` on the copy lands it; the same read answers.
**Parity:** CLI, REST (`deps.py`), embedded and MCP host door now share one rule: a reader refuses an unlanded root, a writer lands it. `/potter-run` is the CLI.
**Keys:** none. **Ledger:** strike **A read door lands and sweeps**; the CLI row's `lands_at_entry` mention in `docs/` is none (`git grep` printed nothing at base).

## Link 4 [no key]. The server's boot warms what the listing opens on, and `/health` says so
**Wrong (at base):** Symptoms 4 and 5. A restart voids every checkpoint (`read_model.py::_code_key` hashes the package, `_trailer` returns `None` on another code), and nothing files or resumes before the first user's read.
**The decision:**
- `reaper.py` gains `warm(root: Root) -> list[str]`: for each tenant dir `sweep_dead_cycles` walks (`:98-100`; lift that walk into one generator both call), build the account's stores (`build_stores(default_identity(tenant.name), root=root)`) and answer the listing the webapp opens on, `HierarchyParams(depth=1, lifecycle="all").answer(Caller(stores))` (`webapp/lib/api/reads.ts:471`: `depth=1&lifecycle=all`); then `file_checkpoints()`. A tenant it cannot read is a fault it returns, as `_reap` does. Progress (`accounts done`, `of`, `faults`) is one module-level value `reaper.py` owns and updates.
- `periodic_sweep` (`:130`): its first pass is `[*prices, warm step]` (prices first, so a restart still serves no day-old price; the warm last), each through `_recorded(root, WARM_STEP, ...)` with `WARM_STEP = "warm"` beside `SWEEP_STEP` (`:26`); later passes unchanged. The warm runs on the thread `asyncio.to_thread` gives it; a read that arrives meanwhile joins the fold in flight (`LedgerIndex._catch_up`, r31-cold-reads), so it waits at most what the warm still owes.
- `health.py`: one probe `WARM = "home:warm"` (a `Probe` with `configured=read`, as `door:mcp`) reading the value `reaper.py` owns: `held` and its words: "warming: N of M accounts" while it runs, "N accounts warm in S s" when done; `broken` only where `warm` returned a fault, "the warm pass faulted: ...", fix "see `promptpotter machine-status`". Never `unverified` (`needs_fix` would print a fix for it at the boot banner). It joins `probes` (`:186`) and its docstring. If `reaper` and `health` import each other, the probe takes the reading as a callable passed by `probes(root)`; do not add a third module.
- `docs/operations/persistence-and-state.md`: one sentence beside Link 3's (the doc names no cold first read today; do not hunt for one): the boot warms the listing, and `/health` says when.
**Locks the warm takes (read at `8baa95678`; `read_model.py` and `interlock.py` did not move), so neither a first read nor a launch waits on it past what it must:** the warm is READS plus `file_checkpoints` and takes NO file lock: not the admission gate (`interlock.py::AdmissionGate`, a file lock the warm never asks for), no cycle's run or write lock. In process it takes only: `_REGISTRIES_LOCK`
for an instant (`_catch_up :1330`, `file_checkpoints :1573`); one `catching` lock per (index, fold) it folds, which a read of that same fold JOINS (it would have folded the same lines, so the read waits for no more than it owes itself); an index's `_lock` only to seat a caught-up fold (`:1335`); and, in `file_checkpoints`, each held tail's `_lock` while it
pickles (`_file :847`; the write itself runs after the lock is released), the same hold the 900 s sweep takes today. A launch is admitted under the gate, which reads the box log tail (`line_view`, `tail._lock`) for a count: the warm's listing read resumes that tail from its checkpoint once, and `file_checkpoints` pickles it once, last; each is a small fold, held for a pickle, so a launch admitted during the warm
waits at most that and never the warm's fold of a ledger. The gate's refusal clock (`LOCK_TIMEOUT`, `admission_gate_stuck`) times the FILE lock only, which the warm never holds. Put the warm's `file_checkpoints()` LAST (as written), never between two tenants' listings, and never take the gate in `warm`. The warm runs on `asyncio.to_thread`, so the loop, a first read and `/health` are never behind it; a first read arriving first folds what it shows exactly as at base.
**Proof, the row's own re-test:** on the `l4` leg's home (Re-test 2's copy) with `read_model._CODE` set to another string: run `warm(root)`, then `HierarchyParams(depth=1, lifecycle="all")` through `Caller(stores)`: **lines folded 27,817 -> 0, resumed 0**. Then a fresh process, `_CODE` still moved, one `warm` already filed: the first read folds only the sub-500-line folds (3,503 at base on valid checkpoints) -- print it; the row stands as "0 after the warm in the process that warmed", say so. Print both numbers and the command that produced them.
**Desk measurement (the lander's, not yours):** on the desk home, after a code move, `.venv/Scripts/python.exe -X utf8 -m promptpotter land-data` first (a read verb refuses an unlanded root now). Then, with the script file your report names (kept in `.scratch/`, not committed; it calls `landing.entry_root()`, `reaper.warm(root)`, then times `HierarchyParams(depth=1, lifecycle="all").answered(Caller(stores))` once), run `.venv/Scripts/python.exe -X utf8 <that file>` and read both seconds: the warm's and the first read's (target: the first read in seconds; the section's before: 130.7 s cold, 34.9 s on valid checkpoints).
**Parity:** the server is the one process that boots and holds tails; the CLI and the embedded host are one-shot and warm nothing (no tick). `/health`, `promptpotter health`, `machine-status` and the admin bot read the probe through `briefing`.
**Keys:** none. **Ledger:** strike **The first read after a code move or a restart refolds or resumes what it shows**; then delete the R31 section, its table row and its § Nits lines naming `bench/line.py` only if this chain emptied them (`git grep -n "span.own" -- docs/specs/code-debt-cleanup.md` names three files; leave it).

## CHANGELOG (owed, `### Changed`, plain words a user reads; one line per link that a user sees)
- Link 2: an outer run's tree now shows each inner run as one row; its rounds open when you expand it.
- Link 3: after you upgrade, a read (the CLI's read commands, a host assistant's read) on data not yet moved to the
  new version refuses and names `python -m promptpotter land-data`; starting the server or any command that writes
  moves the data as before.
- Link 4: the first listing after the server starts or updates no longer waits on re-reading every run: the server
  prepares it at start, and `/health` says while it does.

## Not in this chain
- `evidence/head_to_head.py:502` / `head_to_head_price.py:110` `spend(root_hop, LINE_SPEND)`: a priced comparison reads that ledger by round on purpose. Not a listing.
- `reaper.py::_reap` opening every cycle's index (inner trees too) at each tick and each writer's `enter`: a sweep is a writer's step; it is paid in the background, never by a read. The tick's cost is its own measurement (`gate-readings.md`).
- Folds under `CHECKPOINT_EVERY_LINES` never filed (`read_model.py::_file`): cheap per fold; a threshold move is a measurement first.
- A wipe or any other landing of the desk or the box: the lander's, on the operator's word.

## Report
First line, a checklist, each item `done` / `NOT RUN: why`: [L0 falsifier red at base, its line printed] [L1 inner indexes 21 -> 0] [L1 `--against` verdict] [L2 63/63 -> 0/0, `SERVED_CONTRACT` old -> new, web lane] [L3 legs stamped N of N, older-key home refuses and moves 0, `land-data` then answers] [L3 `tests/edges/test_landing.py`] [L4 lines folded 27,817 -> 0] [L4 `/health` probe says warming then warm] [`landing_key.json` unmoved]. Then, each with its command: Re-tests 1-4 before -> after (rounds/candidates below inner cycle rows, bytes of the outer read; lines folded and resumed after the warm; inner indexes opened by a cold listing; files moved by `answer_read` on the older-key home); the `--against 5b47fdc33` verdict (legs whose bench `cost` moved, old -> new; `SERVED_CONTRACT` old -> new; `landing_key.json` unmoved); `git diff --shortstat 5b47fdc33 HEAD -- promptpotter tests webapp` as +added/-deleted per link; `complexity_ledger.py` `test_lines`/`test_facts` before -> after (no test added); every `tsc` error Link 2's type-follow closed. Open for the lander: the desk's cold-listing seconds.

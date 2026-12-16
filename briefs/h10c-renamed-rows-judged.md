# h10c: the holdout r10d meets: potter runs under rows named apart from their members, and each row renders the layout laid on it

## House rules
**Model: Opus** (one leg, one rule). **BASE: `<BASE>`** = the sha `git rev-parse origin/release/next` prints after a
fresh fetch, as it stands at dispatch (`d416abca2` or later: r10 links 1 and 2, h10b, r02b, r10b links 2 to 4 and
r30i landed; r19b lands on top); record it and use the sha everywhere. Sites in `scripts/offline_run.py` are cited
by def (its lines moved under r30i); every other `file:line` was read at `d416abca2`: recount each at your base.
`briefs/common.md` binds you; where it differs this brief wins. **It differs:**
1. This is a HOLDOUT chain (`tests/CLAUDE.md` § The holdout). You write one leg, its knob, one rule and its one
   fact. You edit **no file under `promptpotter/`, `webapp/` or `examples/`**.
2. `CHANGELOG.md`, `docs/specs/code-debt-cleanup.md` and `docs/developer/offline-run.md` are the lander's: their
   lines ride your report, verbatim.
3. No paid call; no key moves (`git diff <BASE> -- promptpotter/infrastructure/landing_key.json
   promptpotter/assets/behaviour_keys.json` empty); no existing leg's decisions, requests or derived lines move.
4. **Your one commit is RED at base by design** and lands nowhere: the lander freezes it onto `scn/r10d`, the base
   of code chain r10d, which turns it green. You may not push `scn/`.
5. `--against <REV>` builds the base's legs itself: no `/tmp/base` worktree, whatever `common.md` § Proof says.
**Trialled by the planner** (§ Symptoms): the manifest, the map, the laid layout and the re-keyed config, run
through `run_one("potter-rows")` under a stand-in for `campaign_config`, at base, under the alias and under a
sketch of r10d's fix. **Not trialled:** the knob inside `run_one` under optimizer `potter`, the ending branch,
the rule and its fact, the leg through the build's own door (`offline_run.py`'s store), any gate. Each has a
stop-if.

**NOT LANDED:** `git grep -c "renamed_rows" origin/release/next -- scripts/offline_run.py` and `git grep -c
"a_renamed_row_runs_its_member" origin/release/next -- tests/journeys/served_leg.py` both print nothing. Otherwise
stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h10c <BASE>`; if `origin/wip/h10c` exists, continue from
it (`common.md` § successor). Push only `wip/h10c`, `arc/h10c`, `out/h10c-report`. Commit as soon as your first edit
compiles, push `wip/h10c` after every commit, and a `wip:` commit at least every ~20 minutes. No xdist, no WSL gate.
**WAITS-ON (content checks at `<BASE>`; a false one stops the chain, reported):**
- r10 links 1 and 2 landed: `git grep -c "def built" -- promptpotter/application/optimizer_contract.py` prints 1.
- h10b link 3 landed (the reach joins a row's member by its class, never by the row's name): `git grep -c
  "selected.members" -- scripts/offline_run.py` prints 1 (in `unreached`).
- r10b links 2 to 4 landed (a member row states no `type`; no schema registry file): `git grep -c "_resolved_row" --
  promptpotter/application/optimizer_manifest.py` prints 3, and `git grep -c "^    type:" --
  promptpotter/assets/optimizers/potter/pipeline.yaml` prints 1 (`l1_score`, the one bench row).
- r10d NOT landed: `git grep -c "NODE_LAYOUTS" -- promptpotter | wc -l` prints 10. It prints 0: the leg is then
  green at base and lands as a green holdout; say so, build it all the same.
It waits on **no judge chain**: where another judge's appends stand beside yours, the lander merges the append
sites.

**ROOT IT JUDGES: R10** · *An optimizer is a manifest of library members*: its row **A renamed potter row dies at
render; a lever read by library name gets the floor layout** (`docs/specs/code-debt-cleanup.md` § R10). Code chain
**r10d** (WAITS-ON this chain frozen as `scn/r10d`, by content) turns the leg green: a layout is its member class's
declaration and `NODE_LAYOUTS` is deleted.
**FILE SET (every file you may edit; any other is a cut):**
- `scripts/offline_run.py`, these hunks and no other line:
  - ADDED defs: the leg's name `RENAMED_ROWS` beside the other leg names, the one row map, and one def that
    lays the renamed manifest and re-keys a config (right after `campaign_config`);
  - `run_one`, an EXISTING def, four hunks: one keyword appended last in its signature (after `even`), one
    clause of its docstring, the knob's lines right after its `campaign_config` call, and the leg's ending right
    before its `banked` call;
  - `potter_legs`: one `Leg` row appended LAST in the returned list (after `FORKED_DRIFTED`'s).
  `campaign_config`, `banked`, `leg_flags` (`RUN_KNOBS` makes the flag), `run_child_leg` and `SCALED` are NOT
  edited.
- `tests/journeys/served_leg.py`: one rule def added, its import of `RENAMED_ROWS`, and one `Invariant` row appended
  LAST in `INVARIANTS` (after `:1319`).
- `tests/journeys/test_served_leg.py`: its one fact, appended last (after `:163`).
- `scripts/complexity_ledger.py::BASELINE` and every generated file you may regenerate on your own branch for your
  gates; the lander regenerates them and merges none of their hunks.
`scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/gatehouse/*`, `scripts/gate.py`,
`tests/journeys/conftest.py`: not yours; an edit there is a stop.
**SHARED WITH RUNNING CHAINS: `scripts/offline_run.py`, by def.**
- r30i landed (`d416abca2`): its lines are your base.
- **h02b** (judge, next): appends L4 fork legs (its own `run_l4_*` defs, `Leg` rows, `leg_flags`,
  `run_child_leg`). You both append to `potter_legs`' list: the lander merges that site. You alone edit `run_one`.
- r19b, r24f, r16b2 (code chains): no judge file.

## Symptoms at BASE (the planner's trials, scratch worktrees of `e8083b394`, nothing committed; the potter package
did not move from there to `d416abca2`)
1. **A potter manifest whose every row is renamed selects and then dies at its first critique.** The shipped
   potter manifest laid as `<data root>/optimizers/potter-rows/pipeline.yaml` after the entry's landing (`name:
   potter-rows`, every row renamed in `nodes`, `pipelines` and `main`, each `member:` left), run through `run_one`:
   the origin measures, then `PAUSED · Paused by owed: round 1 crit, run 3x: 'crit'`, and `banked`
   raises `offline run: potter-rows ended adapter_output_owed`. It is a `KeyError` on the ROW name in a table keyed
   by LIBRARY name (`potter/dispatch/layout.py::NODE_LAYOUTS`, `:70`; reached from `dispatch/facade.py:141-152`,
   `DispatchHub.fill`, `node = view.ctx.node`). Loud. The landing accepts the laid file.
2. **`campaign_config("potter-rows", ...)` is not the sibling's config.** Printed: potter's node overlay is
   `adaptive_queue {sp_budget_round: 20}`, `l1_generate {n_variants: 3, k_max: 5}` (the dataset template's),
   `escalation {l1_patience: 2}` (`SCRIPTED_L2`); `potter-rows` gets `draw {sp_budget_round: 20}` alone, since for
   any optimizer but the template's the template's overlay is dropped and `SCRIPTED_L2` is gated on
   the name `potter` (both in `campaign_config`). So the leg takes the SIBLING's config and re-keys it (§ The link): no funnel in
   `campaign_config` gives the template's overlay back.
3. **Past the table, under the sibling's re-keyed config, the renamed run completes, and that is the patch.** With
   a throwaway alias of `gen`, `crit`, `steer`, `plan` onto `NODE_LAYOUTS` (a dict subclass; never committed):
   four rounds, exit 0, ledger node names `crit` 12, `gen` 12, `cut` 6, `elect` 4, `steer` 3, `ladder` 1; one L2
   request filed (`requests/L2ContextOutput_0.json`). The world answers the renamed rows unedited.
4. **The silent half, read off that run.** A layout laid on row `gen` (`config.layout: {problem_description: [the
   floor's list less budget_state]}`, which the member resolves to `budget_state` FIRST and the rest in floor
   order: an edit places a panel, it never removes one; the same order stated whole resolves to itself) is what
   `gen`'s own requests render (the panel's line `ROUND 2 of 4 · spend $...` stands ahead of `CURRENT PROMPTS`;
   on the floor it stands after), and the `steer` request's `CURRENT L1 LAYOUT` panel still shows the FLOOR
   (`budget_state` second to last):
   `injections/layer_state.py:95` (`b.layout("l1_generate")`) and `l1.py:97` hand a library LITERAL to a
   row-keyed lever read (`optimizer_manifest.py:545`, `levers`), which answers `{}` for a name no row holds. L2
   is shown a layout L1 does not render. No error anywhere. With the planner's sketch of r10d's fix in place of
   the alias, the same run shows `budget_state` first in that panel.
5. **A leg that exits 1 takes its owner's entry down:** `build` files an entry only where none of its
   legs failed. A designed red must be a rule over a leg that BUILDS.
6. **Every leg's process has its own data root** (`data_root`; each leg's process starts under `leg_env(data_root(at))`), so the
   laid folder installs `potter-rows` for this leg alone.

---

## The link: potter runs under rows named apart from their members (RED at base by design)
**First step, your own trial at base:** Symptom 1's manifest and run, by hand. Predicted: `ended
adapter_output_owed`, `round 1 crit, run 3x: 'crit'`. Another reading stops the chain, reported.
**The decision, the knob:** one `run_one` knob, `renamed_rows`, default off. On, right after `campaign_config`
answers (so the config is potter's straight sibling's, the leg's `optimizer` being `potter`), one added def:
- lays `<the process's data root>/optimizers/potter-rows/pipeline.yaml`, derived from the shipped potter manifest
  AS IT READS at the tip (`optimizer_directory(root, "potter")`: today's file renamed, never an older one rebuilt),
  `name: potter-rows`, every row renamed by ONE map in `nodes`, `pipelines` and `main` (`l1_generate` → `gen`,
  `l1_critique` → `crit`, `l2_context` → `steer`, `l3_plan` → `plan`, `pobb` → `cut`, `adaptive_queue` → `draw`,
  `paired_election` → `elect`, `escalation` → `ladder`, `mating` → `mate`, `locus_crossover` → `cross`,
  `block_pool` → `blocks_in`, `demo_pool` → `shots_in`, `l1_score` → `grade`); each `member:`, `prompt_family`,
  `schema_family`, `resolved_prompts` key and the `recombination_host` value left (`l1_score` names no member:
  its `type:` line stays);
- lays ONE non-floor `layout` on row `gen`, stated whole in the order the member resolves it to:
  `problem_description` with `budget_state` first, then the floor's other panels in floor order (the door is the
  row's `config`, `optimizer_manifest.py:929-935`; print `select_optimizer(...).levers("gen")` and say it equals
  what you laid);
- answers the sibling's config with `optimization.optimizer: potter-rows` and its `optimization.nodes` keys
  re-keyed by the SAME map. No other value of the config moves; print both overlays' keys.
One `Leg("potter", RENAMED_ROWS, ("--renamed-rows",), "rows named apart from their members")`, last in the list
`potter_legs` returns where *potter* (the legs that run the run's rounds, which L2 needs to fire).
**The leg BUILDS at base, and a rule reads red** (h16b's pattern; Symptom 5). Where its run's ending has an exit
code, the knob's leg files the ending and its `detail` verbatim through `file_read` and returns without
`banked`; where it has none, `banked` runs as on any leg. Both in `run_one`, under the knob alone: `banked` is not
edited, and no other leg reaches the branch. The precedent is `run_gated`: it files its halted
ends through `file_read` and writes no trace; `file_derived` skips a leg with none, and the journeys
read a leg's data root, not its trace (`tests/journeys/conftest.py:97-118`). A crash in `conftest.py` or the leg
store on a leg with no trace is a stop: neither file is yours.
**NOT VERIFIED by planner or critic, and yours to read first:** how `build` and the other rules of `INVARIANTS`
read a leg that paused owed and skipped `banked` (it sets no campaign label and writes no trace). The stop-ifs
below own it.
**The rule:** one invariant, `a_renamed_row_runs_its_member` in `served_leg.py`, fed by `(FULL, RENAMED_ROWS)` alone
(`held vacuously` off it, as its neighbours do), with its one `_held(otherwise_than_filed, rule)` fact in
`test_served_leg.py`. The rule knows its leg as `an_unread_band_is_filed_unread` does
(`leg.stores.root.projects_root.parent.parent.name == RENAMED_ROWS`). It holds four clauses and yields the ending
and its `detail` verbatim:
1. the run's last `run_phase` states a stop whose `stop_reason_outcome(...)` carries no exit code;
2. no `run_phase` line states an owed stop;
3. every member's records past the origin name a renamed row, none a library name the map renamed, and `steer` has
   records (L2 fired);
4. **the laid layout is the one read everywhere**, read off the cycle's `llm_call` ledger lines (`cycle.own`,
   `record_type == "llm_call"`, as `served_leg.py:1123` reads them; the payload carries the row, `node`, and the
   rendered `template_fields`, `domain/round_audit.py:76`): the `steer` line's rendered fields show, in the
   `l1_layout` panel (`injections/layer_state.py:91-104`, the text after `CURRENT L1 LAYOUT`), the layout laid on
   `gen` (`budget_state` first), and each `gen` line's past the origin render that panel where the laid layout
   places it (its `ROUND n of N` line ahead of `CURRENT PROMPTS`). This clause does not depend on the draws (a
   row's name seeds its member's draws, so no request equals the sibling's): it reads the leg's own lines against
   the manifest the knob laid. **First step for this clause:** print one such line's keys at base (the origin's
   `gen` call). If no ledger line carries the rendered fields, STOP: `conftest.py` and the leg store are not
   yours, and the harness's capture folder is no store a rule reads. Not verified on a real ledger line.
Where clause 1 or 2 yields, the rule yields that line alone (the ending and its `detail`); clauses 3 and 4 are
read only on a run that ended with no exit code.
**The loss it holds** (`tests/CLAUDE.md` § When a test exists): a row an operator renamed runs a member that reads
another row's levers or none: L2 is shown the floor layout while L1 renders the laid one; a wrong input enters a
decision with no error. Clause 4 reads it; clauses 1 to 3 read the loud stop, which alone would earn no committed
judge.
**RED at base for one reason:** the rule's line naming `adapter_output_owed` and `round 1 crit, run 3x: 'crit'`.
Print it. Every other rule reads green on the leg or holds vacuously; every existing leg builds and reads UNMOVED;
potter's entry files; the behaviour keys file prints `unchanged` (a key reads its optimizer's straight draws alone).
**The patch must stay RED (scratch only, never committed):** in a throwaway worktree, alias the four renamed LLM
rows onto `NODE_LAYOUTS` (a dict subclass mapping `gen`, `crit`, `steer`, `plan` to their library names in
`__missing__`, `__contains__` and `get`, bound in every module of the potter package that imported the table),
rebuild the leg, and print what the rule reads: clauses 1 to 3 green (`steer` fired; print the ledger's node names)
and **clause 4 RED** (the panel shows the floor order). That reading is this chain's proof that the holdout tells
r10d's root from an alias: print it in the report.
**Stop-if.**
- Clause 4 reads green under the alias, or the panel does not show `budget_state` at all (it rendered nothing, so
  `silent_l1_panels` hid it): move another floor panel that renders and is not in `L1_MANDATORY` once; still
  green: STOP and report what the panel showed.
- No `steer` record under the alias: STOP and report the ledger's node names. Never freeze a rule that reads only
  the crash.
- The laid `layout` is refused at selection (`lever_refusals`): print the refusal; lay the form it accepts once;
  refused again: stop, report the door's words.
- `build` does not file potter's entry with the leg in it, or another rule of `INVARIANTS` reads red on the new
  leg at base (it paused owed, set no label, wrote no trace): report the rule and its line;
  never edit that rule. One that reads the leg only through its ending is yours to satisfy in the knob's ending
  branch, once; a second stops the chain.
- Any wall in a file not yours: its traceback, sorted by owner (a stop if `offline_world.py`; r10d's if under
  `promptpotter/`, named).
Report which members ran under a renamed row at base (the ledger's node names up to the stop).
**Proof.** `python scripts/gate.py --changed`: green but `journeys`' `a_renamed_row_runs_its_member` on
`potter/renamed-rows` (`offline-run` itself is green: the leg builds). `python scripts/gate.py --py --against
<BASE>` at the tip: every existing leg `UNMOVED; derived UNMOVED`; the new leg prints no line (it files no
trace at base); under the alias it files one. One commit whose subject
names `h10c`; push `wip/h10c`, then `arc/h10c`, then `out/h10c-report`.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> arc/h10c -- promptpotter webapp examples scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py tests/journeys/conftest.py docs CHANGELOG.md` is empty; in
   `scripts/offline_run.py` the diff is the hunks § FILE SET names, `campaign_config` and `banked` untouched.
2. `gate.py --against <BASE>` on `arc/h10c`: every existing leg `UNMOVED; derived UNMOVED`; the new leg prints no
   line (it files no trace at base); `journeys` is red for its one reason.
3. The report's alias reading shows clause 4 RED; without it the freeze waits.
4. Freeze: `scn/r10d` = release/next's tip plus `arc/h10c`'s commit, append sites merged by hand where another
   judge landed first (`potter_legs`' list, `INVARIANTS`, the facts' tail); nothing of this chain lands on
   release/next before r10d does. BASELINE and every generated file regenerated on `scn/r10d`.
5. The ledger (R10): the row's "WAITS-ON h10c landed" reads "WAITS-ON h10c frozen as `scn/r10d`". No row is
   filed. The report's `offline-run.md` row is filed with r10d's landing.

## Report (`report.md` on `out/h10c-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) base sha; (2) the first-step reading; (3) the leg builds
and the rule's red line at base; (4) the alias reading: clauses 1 to 3 green, clause 4 RED, `steer` fired, the
ledger's node names; (5) the laid layout, `levers("gen")`, and the panel text under base and under the alias;
(6) both overlays' keys; (7) `--against <BASE>` at the tip, the behaviour keys `unchanged`. **Then the lander's
lines, verbatim:** the `offline-run.md` table row for `potter/renamed-rows`; CHANGELOG: none; any BASELINE raise and
its reason. Then the commit, +added / −deleted in `scripts/` and `tests/`, `test_lines` and `test_facts` before →
after (the one fact, its admitted loss named in the commit body), the new leg's wall. **Symptoms** (`file:line`,
symptom, suspected root): yours.

## CHANGELOG
None: a leg, a rule and the judge's own script. You do not edit `CHANGELOG.md`; say "none".

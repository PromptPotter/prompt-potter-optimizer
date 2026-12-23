# lv1: what L4 varies is a declared lever, and declaring one re-keys no seat

**ROOT: the lever** (`docs/specs/roadmap.md` § L4 closure item 9; feature work, never a debt root): *what an outer arm may
write on an inner optimizer is a value a manifest row declares, and a seat's key reads the values its run was laid
with, never the table they sit in.*
**The limit, accepted by the lead:** declaring an EXISTING knob re-keys nothing; a NEW knob, and the code that reads
it, is un-run member code and re-keys every seat through the behaviour key. So every knob the climb may want, and the
code reading it, lands before the kept seats are bought.

**Three links [L T P B SC].** Model: Opus. Chain id `lv1`. Push only `wip/lv1`, `arc/lv1`, `out/lv1-report`. No paid
call, no xdist, no WSL gate. **BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. Every
line, count and key below was read at `df33c3038` (the evaluator's map of named parts, landed), BEFORE E1, E2, i2, l2r
and r19d: **cite defs, and recount at your base.** A critic ran throwaways at `df33c3038`; "ran" below marks them.

**NOT LANDED:** `git grep -c "exclude_defaults" origin/release/next -- promptpotter/application/optimizer_manifest.py`
prints nothing.

**WAITS-ON** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| E1 landed (an optimizer elects on a named part) | `git grep -c "class Parts" <BASE> -- promptpotter/application/optimizer_contract.py` | 1 (0 at `df33c3038`) |
| E2 landed (potter's crown, field and ruler read named parts) | `git cat-file -e <BASE>:promptpotter/domain/crowning_bar.py` | an error |
| i2 landed (the treatment reads no world label) | `git grep -c '"world": keys.world' <BASE> -- promptpotter/application/optimizer_manifest.py` | nothing (2 at `df33c3038`) |
| r19d landed (the behaviour key reads what un-run code means) | its own NOT-LANDED check, read off its report | landed |
| a knob default is keyed | in a scratch copy change `L1GenerateKnobs.n_variants_steer_cap`'s default; print potter's whole un-run material (`unrun`), edited and unedited | they differ; equal: STOP (decision 5 fails) |
| the tail is current | the last `Step`'s to-key equals `landing_key.json`'s `key` | true |
| the dump is whole | `git grep -c "manifest_values" <BASE> -- promptpotter` (less `maintenance/steps.py`) | `optimizer_manifest.py` 4, `inner/tasks.py` 2, `domain/treatment.py` 1 |
| levers are llm code | `git grep -c "outer_levers" <BASE> -- promptpotter` | `optimizer_manifest.py` 4, `domain/l4/cells.py` 3, `inner/tasks.py` 1, `optimizer_contract.py` 1, `potter/members.py` 1, `dispatch/injections/registry.py` 1 |
| potter declares no lever | `git grep -c "param_keys" <BASE> -- promptpotter/assets/optimizers` | `potter/pipeline.yaml` 1 (a comment) |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function, no new leg.** Proof is the probes, each link's printed throwaway, `gate.py --changed` per
   link, and at the tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **The holdout is not yours** (`scripts/offline_run.py`, `offline_world.py`, `leg_store.py`, `gatehouse/*`, `gate.py`,
   `tests/journeys/*`). A leg this root owes is named in § Report for the lander.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` lines ride your report. Generated files
   (`*.generated.*`, `landing_key.json`, `behaviour_keys.json`, served values) you regenerate for your gates only.
4. **Entry-point parity:** every entry reaches these defs through `select_optimizer` and the `promptpotter` connector;
   no adapter changes.
5. **Data migrates** by one pure tail `Step`; no reader takes two shapes.
9. **A moved choice is a stop; a print, a name, or a move § Expected moves lists is not.** A choice: an arm elected or
   cut, an order, an ending, a fork, a score, a count, which call or cell is sent, a request's bytes.

## Symptoms
- A new knob re-keys every seat of its optimizer: it is a new name in the one hashed dump. E2 pays it three times
  (`paired_election.elects_on`, `pobb.{cuts_on, bound_on}`), each with a line added to every account's shadow manifest.
- L4 cannot vary a knob. The roadmap's "keep rule, selector, race" are knobs of potter rows (`paired_election.{crown,
  next_parent}`, `pobb.{epsilon, stops_on, row_choice, refit, shape, dispatch}`), yet `InnerCells.pipeline` serves llm
  rows alone (`else: continue`) and `CellOptimizer.levers` says "the knobs are left out".
- A lever is declared in member CODE (`LlmNode.outer_levers`), so opening one moves a behaviour key.
- **Two levers declared today never reach the proposer** (ran): `l2_context.layout` and `l3_plan.layout` are offered
  by `param_offers` and absent from L1's wire, because `l1_wire_schema.py::build_l1_response_schema` keeps only the
  nodes `schema.view` draws, and the view draws walks. Its own comment says the opposite ("an off-chain escalation
  node is what L4 tunes").
- The row's `optimizer` block, a menu of what may be written, is hashed into every treatment (`optimizer: null` too).
- `InnerCells.own` drops an arm's value equal to the cell's own only for a prompt field.
- `potter/knobs.py:1`, `row_policy.py:39` ("No knob carries a default") and `Omittable` are two rules for one question.

## What a lever is at BASE (evidence, read at `df33c3038`)
1. **One channel.** An arm is `{node: {key: value}}`: `inner/spawn.py::promptpotter_wire_adapter` →
   `optimizer_prompt_overrides` → `InnerCells.own` → `arm_edit` → the `outer_arm` layer over
   `optimization.nodes.<node>.config` → `select_optimizer`. A knob edit already rides it; only the SERVING is missing.
2. **What is served as writable** (`InnerCells.pipeline`): each inner llm node's prompt fields less `INJECTED_FIELD`;
   `LlmNode.outer_levers` by wire schema (`LayoutNode`'s `layout`, `L1Generate`'s rename).
3. **How each reaches `cell_key`.** `cell_key(root_cycle_id, rounds, treatment, parts)` is laid on the seat UNARMED
   (`inner/spawn.py::panel_rows`). Of the four only `treatment` reads the manifest table: the root id hashes what a
   seat's config STATES (`measured_address`), `parts` the role parts, `rounds` a budget. `Treatment.manifest` is ONE
   hash of `ManifestSelection.manifest_values()`: the rows dumped whole (less prose and `config`) beside
   `{node: knobs.model_dump()}`. A prompt field, a member lever and a call setting are `prompt_hashes`'s. An arm's
   values ride the outer row's params and `inner_campaign_id` (`resolved_overrides`), never the seat key.
4. **The outer row's address hashes every chain node, an empty one too** (`PipelineSchema.node_configs`,
   `pipeline_params.py::laid_chain`). Ran: `paired_election` joined to the outer's `default` moves the origin's
   address `0a90fbdb` → `4c6b1152`; served off every walk with `fired_on`, as `l2_context` is, the address is equal.
5. **A manifest row's `optimizer.param_keys` opens the key on the optimizer's OWN schema** (`parse_manifest`). Ran:
   `l1_critique: [layout]` is refused ("name no type"); a declared `crown` turns an ordinary campaign's setup screen
   (`optimizer_setup` → `node_config_schema`) from `movable_by: []` to `['proposer']`. No in-run reader decides or sends
   off it. `param_allowed_values` feeds `_effort_floors`, whose result is a laid call setting, so in `prompt_hashes`.
6. **The same dump has two more readers:** `ResolvedInnerPanel.measured_values` (both sides computed now, filed
   nowhere) and `manifest_laid` → `pipeline_resolve.py::defaults_drift` (`RunWiringRecord.manifest_laid`, FILED,
   compared leaf by leaf by `_moved_leaves`).
7. **The behaviour key** (`scripts/offline_run.py::_unvouched`) keys every statement outside a function body of a
   member or toolkit file, so a knob field and its default are keyed; after r19d an engine binding un-run code reads
   (`optimizer_contract.py`'s `LlmNode`, `Omittable`) is keyed by its definition for every built-in that reads it.

## Decided
1. **A lever is a key a manifest row names in `optimizer.param_keys`** (`pipeline_manifest.py::NodeOptimizerBlock`):
   any row, llm or member; a knob of its member, or a key its member gives a wire schema for (`layout`, the rename).
   A name that is neither is refused at selection, by row and key. No new field.
2. **The block is read off the manifest, never laid into the optimizer's own schema.** `parse_manifest` lays no row's
   `param_keys` into the schema it builds; the selection reads `manifest.nodes[n].optimizer`. So a declaration opens
   no axis on an ordinary campaign and a key with no laid value loads (closes evidence 5, both halves).
3. **The `optimizer` block is a permission and leaves the hash,** beside the row's prose (`ROW_PROSE`, renamed for
   its contents). It stays in no filed record either (the step, below).
4. **A lever's wire schema, any type.** A knob's is its model's field schema with `default` off the CELL's
   `node_knobs` (`_carrying_knobs` reads the manifest before the overlay: ran, `crown: sign_test` laid, schema default
   `paired_point`); a member key's is the member's. `LlmNode.outer_levers` becomes `NodeMember.lever_schemas`;
   `CellOptimizer.outer_levers` becomes `lever_schemas`. `param_offers` sends a stated schema for a scalar too (today
   `{"type": …}`): the proposer reads a lever's start, range and meaning there.
5. **A member row is served off every walk, with `fired_on: [the walks it runs on]`,** as `l2_context` and `l3_plan`
   are. Why this shape: it is the one that moves no outer row's address (evidence 4), and it needs no sampler beside
   a served `pobb` (ran: on a walk, `_check_member_structure` refuses "eliminator has no sampler before it"). Member
   rows are declared before the llm rows, so `scored_node` stays the terminal llm node.
6. **A served lever reaches the wire.** `build_l1_response_schema`'s `reachable` reads the schema's running nodes
   (walked or fired), not the view. This MOVES the L4 outer's L1 requests: once here for the two layouts that were
   offered and never sent, and once per lever in link 3. Allowed, once, before the kept seats; § Expected moves.
7. **The hash reads said values; the record keeps what ran** (the lead's ruling). `Treatment.manifest` and
   `measured_values` hash `knobs.model_dump(exclude_defaults=True)` (`Seat.pin`'s rule: "a default is one key spelled
   or not"); `manifest_laid` files the dump whole, so a record always says which default a run ran. A knob a shipped
   manifest states has no code default and is always hashed. A knob added later is `Omittable`: its code default is
   what the member did before the knob existed. Price, accepted: one drift line (`null → <default>`) on a campaign
   standing when a knob is added.
8. **The origin's start is no edit, for any lever:** `InnerCells.own` drops a key whose value, validated as the
   knob's model validates it, equals what the cell's own selection resolves. And an arm's knob stays in the inner
   campaign's identity: in `resolved_overrides`, `held` (dropped, then re-added resolved) is the member-rendered keys
   alone; a declared knob passes as laid. Else two arms on one knob would be one campaign.
9. **Never a lever, refused by name at the same door:** the measurement row, the evaluator, a seed, the split, a
   pool's `active`/`packs`, the ruler (`docs/concepts/l4.md` § Invariants). And no spend lever now (the lead).

## Link 1: a row declares its levers; a declared lever is served, sent and identified
**Owns:** `domain/pipeline_parsing.py::parse_manifest`; `domain/pipeline_manifest.py::NodeOptimizerBlock` (docstring);
`application/optimizer_contract.py::LlmNode` (`outer_levers` → `NodeMember.lever_schemas`; `resolved_levers`,
`lever_refusals` with it); `potter/members.py` (`L1Generate`; the comment at `:401` on `l1_generate`'s empty
`param_keys`, now false); `potter/dispatch/injections/registry.py::LayoutNode`;
`potter/dispatch/l1_wire_schema.py::{param_offers, build_l1_response_schema}`; `application/optimizer_manifest.py`
(`ManifestSelection.{outer_levers, levers, ROW_PROSE, manifest_values}`, `_select`'s `levers` and `node_levers`,
`_carrying_knobs`, `_steer_levers`, `resolved_overrides`); `application/inner/tasks.py::{cell_optimizer, _lever}`;
`domain/l4/cells.py` (`CellOptimizer`, `InnerCells.{pipeline, own, owners}`);
`assets/optimizers/potter/pipeline.yaml` (the one `&node_menus` anchor splits: `l1_generate` states the rename, the
other three llm rows `layout`; the "`param_keys` stays empty" comment goes); `maintenance/steps.py` (the tail step);
docs: `l4.md` § Invariants, `developer/node-standard.md` (`param_schemas`: any type), `concepts/dispatch-hub.md` if it
states the filter.
**The change:** decisions 1-6, 8, 9. `_lever` keeps `ladder` as it is (`tests/edges/test_mint.py` reads it, unedited)
and adds the resolved value of each knob the row declares, so `owners` refuses two cells that run one DECLARED lever
at two values and compares no other knob.
**Probes:** `git grep -c "outer_levers" -- promptpotter` → 0 · `git grep -c "the knobs are left out" -- promptpotter`
→ 0 · `git grep -c "pipeline_schema.view" -- promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py` → 0.
**Throwaway (print, never commit):** on the `promptpotter-self/smoke` panel, at base and at the link's tip: each
seat's `cell_key` inputs (root id, rounds, `Treatment` field by field, part ids); `InnerCells.pipeline()`; the
origin's outer address (`sp_hash`); `param_offers` and L1's wire schema. Then, on a scratch manifest declaring
`paired_election: [next_parent]`: the same, plus `own(...)` and `inner_campaign_id` for no arm, an arm at the seat's
own value, and two arms at two other values.
**Proof:** shipped manifest: `pipeline()` and every origin address equal to base's; the wire gains exactly
`l2_context.layout` and `l3_plan.layout`. Scratch declaration: every seat's `cell_key` and `Treatment` equal to the
tip's without it; the origin address equal; `pipeline()` gains one node off the walks; the wire gains
`paired_election.next_parent` with its schema and the cell's default. The arm at the seat's value: `own` is `{}` and
the campaign id is the unarmed seat's; the two other arms: two ids. An ordinary potter campaign's `optimizer_setup`
is equal to base's. An arm on an undeclared knob is refused by row and key, as its author's.
**Stop-if:** any outer row's address moves; any request moves but the L4 outer's L1 call; a decision moves on an L4
leg for a reason other than its scripted reply now laying an offered key (name the leg; that leg is the lander's);
`owners` refuses a shipped panel; a reader of the optimizer's own schema `param_keys` that decides or sends.

## Link 2: the treatment hashes said values
**Owns:** `optimizer_manifest.py::ManifestSelection.{manifest_values, manifest_laid, treatment}` (the hashed dump and
the filed dump become two reads of one walk; never `treatment`'s signature, E1's); `domain/treatment.py` (the
`manifest` comment); `inner/tasks.py::measured_values`; `optimizer_contract.py` (`Omittable`'s docstring, `_validate`'s
message); `potter/knobs.py:1`; `optimizers/row_policy.py:39` (toolkit: a docstring, B by r19d's print).
**The change:** decision 7.
**Probes:** `git grep -c "exclude_defaults" -- promptpotter/application/optimizer_manifest.py` → 1 ·
`git grep -c "code defaults in" -- promptpotter` → 0 · `git grep -c "No knob carries a default" -- promptpotter` → 0.
**Throwaway:** in a scratch copy add one `Omittable` knob with a default to `ElectionKnobs`, stated nowhere; print each
seat's `Treatment.manifest`, `cell_key` and `manifest_laid`; then lay it on one seat's `inner_nodes` off its default;
then spelled at its default.
**Proof:** unstated: every `Treatment.manifest` and `cell_key` equal to the tree without the knob; `manifest_laid`
gains the leaf at its default. Off its default on one seat: that seat's `manifest` and `cell_key` move, no other's.
Spelled at its default: `Treatment.manifest` equal to unstated (the seat's root id moves, as any stated node config
moves `measured_address`: said, not claimed equal). A shipped `pobb.epsilon` edit still moves every seat not laying it.
**Stop-if:** a knob model holds a defaulted field not marked `Omittable` at your base.

## Link 3: the first climb's levers are declared (values only)
**Owns:** `assets/optimizers/potter/pipeline.yaml` (`optimizer` lines); `docs/concepts/l4.md` (the levers, by row).
**The change:** `paired_election: [next_parent]`, `pobb: [epsilon, stops_on]`. `paired_election.crown` too ONLY if,
at your base, it is declared with the row's own `optimizer.param_allowed_values` holding E2's three shipped crown
texts and nothing in a `.py` file moves; else it is filed (§ Report). No `.py` file in this link.
**Proof:** `git diff --stat` names no `.py`; link 1's throwaway on the shipped panel: every `cell_key`, `Treatment`
and origin address equal to link 2's tip; `pipeline()` and the wire gain exactly the listed rows and keys.
**Stop-if:** a listed key is refused by decision 9; `.claude/skills/potter-self/SKILL.md:34` is not yours (print
whether `promptpotter-self/{run, dev}` resolve before anyone edits it; report the print).

## The data step (one tail `Step`, link 1's)
- A filed `run_wiring.manifest_laid` and a filed `defaults_drift.manifest` drop every `nodes.*.optimizer*` leaf
  (potter files `nodes.<llm row>.optimizer.param_allowed_values.{provider, reasoning_effort}`): link 1 stops emitting
  them, and a leaf left behind is a drift that never was on the next resume. The knob leaves stay as filed.
- An account's shadow of a shipped manifest (`$PROMPTPOTTER_HOME/optimizers/*/pipeline.yaml`, a switch's
  `swap.<node>`) gains the `optimizer.param_keys` line of each shipped row it shadows; a row whose member the step
  cannot place: `StepRefusedError(path, …)`, naming the row. No `examples/` plugin implements `outer_levers` (grep).
- **No filed root cycle id, treatment digest or cell key is recomputed.** Count the L4 seats bought again, for EVERY
  optimizer (each bank row whose `source_pin.kind` is `seat`, its `instrument`, its inner campaign's billed cost or
  "cost unknown"), as `did` lines.

## Keys and expected moves
L: the landing key and its step · T: treatment digests, so banked L4 cells that stop replaying · P: requests ·
B: behaviour keys · SC: `SERVED_CONTRACT`, regenerated, never hand-merged.

| Link | L | T | P | B | SC |
|---|---|---|---|---|---|
| 1 | the step | capo, capo-pobb, gepa, levi, potter, once (ran: `optimizer: null` leaves every row's dump) | the L4 outer's L1 calls gain `l2_context.layout`, `l3_plan.layout`; every other leg's requests equal | every built-in r19d's print names (`LlmNode` is an engine binding all read; `members.py`, `registry.py`, `l1_wire_schema.py` for potter) | `param_offers`' scalar schema, if served |
| 2 | none | potter (`n_variants_steer_cap` at 3 leaves the hash) | none | every built-in the print names (`Omittable`'s and `row_policy.py`'s docstrings) | none |
| 3 | none | none | the L4 outer's L1 calls gain each declared lever | none | the L4 outer's served graph gains two rows |

**Expected, never a stop:** every optimizer's treatment digest and every seat name by value; on L4 legs
(`potter/l4-*`, the nested leg) the outer's L1 request bytes, and whatever its scripted reply then does with an
offered key, read and named per leg; `behaviour_keys.json` by the print. **Every L4 seat of every optimizer is bought
again once at this landing** (T), and nothing here is a second purchase. Not traced: a standing L4 outer's resume
after its seats' keys move; print it on the step home that holds one.

## Shared (landed under you; edit only what is named)
- E1: `ManifestSelection.treatment` takes the campaign's `Grading` (its E9); you edit the dump it hashes, beside E9's
  additions. `potter/members.py`: E1 and E2 edit the selectors; you edit `L1Generate` and one comment.
- E2: `potter/knobs.py` (`NextParent`, `LadderRung`, the crown table; you edit line 1), the `pobb` and
  `paired_election` rows' `config` (you add `optimizer` lines), `optimizer_contract.py::Selection`.
- i2: `optimizer_manifest.py::behaviour_key`, `optimizer_contract.py::BehaviourKeys`, `inner/tasks.py`, `l4.md`'s
  key lines; it edits no `prompt_hashes`. You edit none of its defs; in `l4.md`, § Invariants' lever lines only.
- l2r (L2's reply shape is stated once by the wire schema): the `l2_context` row's `config` and prompt; you add
  that row's `optimizer.param_keys` line. r19d: `unrun`, `_unvouched`, a comment in `optimizer_contract.py`; read only.
- `maintenance/steps.py`: tail only, after theirs. `research/datasets/promptpotter-self/family.yaml`: not yours.

## Lander's checks
`gate.py --against <BASE>`: the moves of § Keys and no other; read each L4 leg's outer L1 request diff. Regenerate
`landing_key.json`, `behaviour_keys.json`, the served contract. The freeze check before the seats prints each seat's
`cell_key` inputs: link 1's throwaway is that print.

## For the lead
Decided and written in: the `Omittable` default with the record kept whole; the list (`next_parent`,
`pobb.{epsilon, stops_on}`, `crown` on its condition); the limit; no spend lever; L with the wider step; R06's knots
dropped (another root). **One thing stands that design does not close:** on the L4 legs, once a lever is on the wire
the offline world's scripted outer reply may or may not lay it. If it does, an L4 leg's decisions move and only a
judge edit can say whether rightly; that leg is the lander's, and link 1 stops there with the diff.

## Report
Symptoms closed, each with its probe before → after. The throwaway prints, verbatim. Roadmap lines for the lander:
`:426` and `:446` (both name `LlmNode.outer_levers`), § L4 closure item 9, § "One measuring loop" (its switches are
knobs; which are levers). CHANGELOG, a user's view: "An L4 run can vary an optimizer's settings, not only its
prompts: a manifest row lists the settings an outer run may write." **To file, each under the lever root:**
- spend levers (`adaptive_queue.sp_budget_round`, `l1_generate.{n_variants, recombine}`, `mating.offspring`): not
  until L4 is read per dollar; and `sp_budget_round` first needs `tasks.py::overrun_split` asked of the ARMED plan at
  the arm's door (today its one caller is `panel_rows`, unarmed: an arm above 120 would crown on rows its line read);
- the behaviour key's two halves (a knob's field, and the branch reading it at a new value): new behaviour as a new
  member in a file the roster does not reach, picked by the row; R19's successor, its own chain;
- nothing refuses a shipped manifest that states an `Omittable` knob;
- `crown` as a lever, if link 3's condition failed; #97's window × fidelity value and NPO's point (no knob today);
- a holdout for the lander: an L4 leg whose authored arm writes a declared knob (`potter/l4-authored`, `next_parent`);
- `family.yaml`'s `checkin` narrowing names no node (inert).
Every stop taken, with its def.

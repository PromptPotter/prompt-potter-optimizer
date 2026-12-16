# h24d: the holdout r24d's links 7 and 8 meet: a fork press is the ask's moves and nothing else, and a draft's Start press is priced on the keys it mints

## House rules
**Model: Opus** (no leg behaviour below was run by the planner: every reading is your own first step, and two of them
decide what a clause can say). **Trialled by the planner at base:** nothing was run; every `file:line` below was READ
at `838b8db73`. **Not trialled:** the leg whole (its root run, the pipeline read at a candidate, a draft opened
offline off the leg's dataset), both designed reds, the fork falsifier. Each has a stop-if.
**BASE: <BASE>** = `origin/release/next` = `838b8db73`. Recount every `file:line` at your base.
`briefs/common.md` binds you; where it differs this brief wins. **It differs:** this is a HOLDOUT chain
(`tests/CLAUDE.md` § The holdout): you write one scenario and the two journey facts that read it; you edit **no file
under `promptpotter/`, `webapp/` or `examples/`**; you edit neither `CHANGELOG.md`, nor `docs/specs/`, nor
`docs/developer/offline-run.md` (another chain's this wave), nor `tests/CLAUDE.md` (another chain's this wave): their
lines ride your report, verbatim. No paid call; no landing key moves
(`git diff <BASE> -- promptpotter/infrastructure/landing_key.json` empty); `scripts/offline_world.py::WORLD` stays as
it is.
**BOTH FACTS READ RED AT YOUR BASE ON PURPOSE** (§ Why nothing here is green at base). Each reads red for its one
designed reason, printed; every other check is green.
**NOT LANDED:** `git grep -c "SERVED_PRESSES" -- scripts tests` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h24d 838b8db73`; if `origin/wip/h24d`
exists, continue from it (common.md § successor).
**WAITS-ON (content checks at your base; a false one stops you):**
- `git grep -c "press" -- promptpotter/application/pipeline_responses.py` prints nothing (r24d's link 7 has not landed);
- `git grep -c "start-preview" -- promptpotter` prints nothing (r24d's link 8 has not landed);
- `git grep -c "def run_forked_origins\|def asked_arms\|def file_read\|def leg_read" -- scripts/offline_run.py` prints 4;
- `git grep -c "PARAMS_FOR_READ\[read\] = cls" -- promptpotter/application/read_params.py` prints 1.
**Push:** `wip/h24d` after every commit (a plain fast-forward) and a `wip:` commit at least every ~20 minutes of work;
commit as soon as your first edit compiles. At the end `arc/h24d` and `out/h24d-report`. Push
nothing else (never `scn/`, never `main`, never `release/next`). The lander freezes your arc as `scn/r24d-bdn`.

**ROOT IT JUDGES:** **R24** · *One wire model per subject; a surface words nothing; a served field has a reader*, its
clause "the server serves the number, word or body; the browser derives nothing", the command-body half: after code
chain r24d's links 7 and 8 the fork preview serves the `fork-cycle` body Confirm posts and a draft's start preview
serves the `start-checkin` body Start posts with its price, and the browser posts what it was served. Those links
delete the two webapp facts that pin today's browser-built bodies (`SteerForkPanel.test.tsx` "sends every edit the
operator made, and only those"; `HeadToHeadArms.test.tsx`'s `startOptions` fact). The loss they held is `tests/CLAUDE.md`
§ When a test exists, **A wrong payload is sent**; once the server owns the body, a leg can carry it (rung 5), and
this chain is that leg. r24d names them its holdouts 2 and 3; its links 7 and 8 do not land before this arc is frozen.
**FILE SET (every file you may edit; any other is a cut):** `scripts/offline_run.py` (one constant, one builder, one
`Leg` row, one flag, one branch) and the NEW file `tests/journeys/test_served_presses.py`.
`scripts/complexity_ledger.py::BASELINE` and every generated file you may regenerate on your own branch for your
gates: the lander regenerates them after the cherry-pick and merges none of their hunks, so they are no shared file;
your BASELINE raise (`test_facts` +2, `test_lines`) names its reason in the report: the admitted loss above, two
webapp facts falling for it at r24d's links 7 and 8. `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`,
`tests/journeys/conftest.py`, `scripts/offline_world.py`, `scripts/leg_store.py` get NO edit: the facts read what the
builder filed (`offline_run.py::leg_read`, as `tests/journeys/test_straight.py:40,56,68` do), never
`served_leg.py::INVARIANTS`. An edit there is a defect: stop and report what forced it.
**Why a new test file:** the admitted loss is "A wrong payload is sent"; rung 2 (the server serves it) holds only the
browser's half once r24d lands, rung 5 needs a leg that does not exist, and § The holdout allows a scenario that
needs the code to be "written first and frozen on its own branch" ("it was red at base" under § Never a reason is a
different rule: it forbids redness as the REASON for a test). The canonical home of both rules is
`served_leg.py::INVARIANTS`; the module stands apart only because that file is h16b's this wave. **Judge chain r30h**
(WAITS-ON h16b and r16 landed; it already edits `served_leg.py`) folds the two rules into `INVARIANTS` and deletes
the module, so `leg_read` facts beside `INVARIANTS` are not a second mechanism by silence: carry that line in the
report.
**SHARED WITH RUNNING CHAINS:** ONE file, `scripts/offline_run.py`, with each of two judge chains.
- **h16b** (base `origin/scn/r16`) adds a constant after `FORKED_ORIGINS` (`:370`), a builder beside
  `run_forked_origins` (`:1596`), `Leg` rows after `FORKED_ORIGINS`'s (`:2980`), a flag after `--forked-origins` and a
  branch beside `args.forked_origins`, and edits `run_one`/`capping`/`run_l4`. Keep yours apart: your constant after
  `WEB_USD` (`:366`), your builder after `head_to_head_read` (ends `:1980`, before `FLOAT_DP`), your `Leg` row after
  `GATE_LOST`'s in `potter_legs`' first table (`:2943`), your flag after `("--gate-lost", ...)` (before
  `--banked-arms`), your branch before `elif args.banked_arms:`: an untouched row stands on each side of every h16b
  hunk. h16b's `--replayed-outer` sits after `--authored-outer`; its two hand-listed flags (`--dropped-replayed`,
  `--arms-unread`) and `run_arms_unread` have no stated place: the lander orders them at the cherry-pick. It also owns `served_leg.py`, `test_served_leg.py`, `test_spend.py` and `tests/CLAUDE.md`:
  never open them for writing.
- **r30g** edits the derived-file machinery only (`BehaviourTrace.derived`, `derived_files`, `file_derived`,
  `_PROSE_CLOCK`, `_UNSHARED_KEYS`, the `seed-1` row's words) plus `scripts/gatehouse/`, `scripts/gate.py`,
  `scripts/last_green.py` and `docs/developer/offline-run.md`: none of them is yours.
- Code chains r16, r10, r24d and r02 touch no holdout file. r24d builds links 7 and 8 without waiting on you; only
  their landing waits.

## Why nothing here is green at base
At `838b8db73` the browser builds both bodies and no Python def does: `fork_preview`
(`application/commands/launching.py:157-171`) takes an overlay alone and answers no body
(`pipeline_responses.py::ForkPreviewResponse`, `:189-194`); no read is mounted at `/drafts/{draft_id}/start-preview`;
no leg reaches `CommandKind.START_CHECKIN` or `ReadKind.CYCLE_FORK_PREVIEW`
(`git grep -n "start_checkin\|StartCheckin\|ForkPreview" -- scripts/offline_run.py` prints nothing). So there is
nothing on the server for a leg to judge until r24d's code exists, and a fact over the bodies a leg builds by hand
would judge the leg (no edit under `promptpotter/` could turn it red). Both facts are therefore **frozen**: written
now, against the names r24d's brief fixes, red at base because the server serves neither body.

## The names this judge reaches the code by (r24d's brief fixes each; you invent none)
| name | where r24d puts it | how the builder reaches it |
|---|---|---|
| `ReadKind.CYCLE_FORK_PREVIEW`, `read_params.py::ForkPreviewParams` | stand at base | imported |
| the fork ask's body: `ForkCyclePayload`'s own field set (`round`, `candidate_id`, `start`, `budget`, `mode`, `keep_rounds`, `reason`, `lookahead`) beside the route's `campaign_id`, `cycle_id` | link 7 | `ForkPreviewParams.model_validate({...})`, the dict dumped from a `ForkCyclePayload` |
| the fork answer's `press` (a `ForkCyclePayload`, null only where `steer` is `refused`) | link 7 | read off the dumped answer by key |
| the route `/drafts/{draft_id}/start-preview` | link 8 | `next(p for p in PARAMS_FOR_READ.values() if p.route == ...)`: its `ReadKind` and class name are not fixed, the route is |
| the start ask's body: the launch's own fields as `start-checkin` takes them (`StartCheckinPayload` declares `budget`, `LaunchPayload` `lookahead`: `command_payloads.py:217-230, 611-616`), then `head_to_head_id` and `arms` (a list of `ArmRequest`, empty for one campaign) | link 8 | the launch half is `StartCheckinPayload(draft_id=, budget=, lookahead=).model_dump(mode="json", exclude_unset=True)`, never a retyped key list; `head_to_head_id` and `arms` are added to it; then that class's `model_validate` |
| the start answer's `press` (a `StartCheckinPayload`), `unsent` (a list), `price` (a `HeadToHeadPrice` or null) | link 8 | read off the dumped answer by key |

**The frozen scenario is not fitted to the code after it is seen.** r24d's runner may not open
`scripts/offline_run.py` and builds without seeing this leg; at the replay the LANDER may make only a 1:1 rename of
a key a clause reads (`press`, `unsent`, `price`), each named in the landing's commit body (`tests/CLAUDE.md` § The
holdout: "only how the judge reaches the code moves with it"). A reach that needs more than a rename stops the
landing and goes back to a judge chain; what a clause asserts and what an ask sends never move. So the builder
decides at run time, off the code it meets, the two things r24d leaves open, and files each:
- *`head_to_head_id` with no arm:* `start_alone` sends `head_to_head_id` only where the found row's
  `model_fields["head_to_head_id"].is_required()`, and files `sent_head_to_head_id: true|false`.
- *the door:* a row declaring `host=False` is refused by `answer_read` (`embedded_run.py:82-86`), so the builder
  branches on `params.host`: `answer_read(params, stores)` where it is true, `params.answered(Caller(stores))` (the
  same call, past the host check) where it is not, and files which.

## The rule the chain is held to
- **No existing leg moves.** At the tip `python scripts/gate.py --py --web --against 838b8db73` reads every existing
  leg UNMOVED (decisions, requests, derived) and the new leg `no base`; `python scripts/offline_run.py --digests`
  unmoved. The sources of `scripts/offline_run.py` re-key every stored entry, so every leg rebuilds once: the base
  cost of a holdout chain, not a move. No act and no read is added to an existing leg.
- **The builder never judges and never crashes on the base's shape.** It asks, and files per ask what it asked and
  either the answer or the refusal's text; it raises `SystemExit` only where the LEG is broken (its root run, its
  candidate, its draft), never where the code under judgment is absent or wrong. The facts hold every assertion.
- **A red is the designed red alone.** At base each fact prints its one line (below) and nothing else is red:
  `python scripts/gate.py --only journeys` shows exactly two failures, both in `test_served_presses.py`. A crash, a
  third red or another message is not this judge: stop.
- **A first step is your trial at base, before the builder is written:** print its reading in the report. Where the
  reading is not the one predicted, take the stop-if; never bend a clause to it.

## Symptoms at BASE (read, not run)
1. `application/commands/launching.py:165`: the preview's money preflight runs on
   `ForkCyclePayload(**dict(hop), start=CycleStart(pipeline_overlay=overlay))`, never the body Confirm posts.
2. `webapp/components/searchpoint/SteerForkPanel.tsx:111-133`: the `fork-cycle` body is built in the browser by four
   client diffs; the only fact on "every edit, and only those" is a vitest over that component.
3. `webapp/components/ingest/HeadToHeadArms.tsx:34-60`: one draft is spelled as two bodies; the price is asked on a
   plan whose arms mint as `{arm}-s1` under `{id}-point` (`domain/head_to_head_plan.py:47-62`) while Start mints the
   arm keys under the id, so the price the operator saw is read on keys Start never mints, and one arm starts unpriced.
4. No leg opens a draft: `git grep -n "OpenDatasetDraftPayload\|open_dataset_draft" -- scripts tests/journeys` prints
   nothing. The leg below is the first.
5. `scripts/offline_run.py::file_read` (`:430`) dumps with `default=str`: a model handed to it whole is filed as its
   `repr`. The builder dumps every model itself (`model_dump(mode="json")`) before filing.

---

## Link 1: the leg `potter/served-presses` (the one scenario; builds at base)
**The decision:** one leg, one root run, then READS only: nothing is forked and nothing is started, so the leg mints
one campaign and one draft and no existing rule over a leg's cycles meets a new shape. What Start and Confirm then
do with a body is the command's own (`CycleMintedRecord.start` files a start as sent; `_arm_act` mints the key its
seat names) and is not what r24d moves.

**First steps (each printed in the report):**
1. *The whole ask.* On a scratch copy of the stored `potter/forked-origins` home (or a one-round potter run through
   `run_campaign` as `run_forked_origins` runs it), read what the editor is served for round 1's crown: the pipeline
   read at that candidate (`read_params.py::CampaignPipelineParams`, `at` = the candidate's searchpoint subject, the
   one `SteerForkPanel` asks its `/pipeline` with; find its grammar at `domain` `Subject.parse`) gives
   `node_config_schema`: per node, rows of `key`, `kind`, `value`; the crown's prompts are
   `closed_round(...).arms[key].individual.prompts` (`offline_run.py:1608-1612`). Print the node names, each node's
   non-prompt keys with their values, and which values are null. Print beside each key its value at the campaign
   ROOT (`CampaignPipelineParams(at="")`): `fork_unnamed` is cut against what the fork starts from with no arm
   named, not the crown, so its key must read the same at both. And print, per overlay key of `whole`, whether
   `ForkCyclePayload(campaign_id=, cycle_id=, round=1, candidate_id=str(key), start=CycleStart(pipeline_overlay={node:
   {key: value}}))` validates and `launching.py::fork_refusal` passes on it at base (through `fork_laid`, as
   `fork_preview` does, `:165-166`): a served value the overlay does not admit as sent (a coerced number, a key no
   start may carry) is left out of `whole`, named.
2. *A draft offline.* In the same scratch home dispatch `OpenDatasetDraftPayload(dataset_name=DATASET)` through
   `CommandDispatcher(stores).answer(campaign_acts.open_dataset_draft, CommandCall(..., door=Door.TERMINAL))`, then
   `reopen_draft(stores, draft_id)`. Print `turn_owed` and whether `launching.py::_checkin_served`'s
   `assert_origin_ready` passes on it (call `owned_draft`, `source_served`, `draft_pipeline`, `assert_origin_ready`
   as it does, `:564-567`).
3. *The steer.* Ask TODAY's preview (`ForkPreviewParams(campaign_id=, cycle_id=, pipeline_overlay={node: {key:
   <the moved value>}})`) and print `steer`. After link 7 a `refused` steer answers a null press, which fact 1 would
   read as "serves no press": pick a key and value whose steer is `clean` or `babysit`. This is YOUR trial only,
   printed: the builder asks no such read (a base-only path in a frozen builder would be a reader of two shapes).
   The filed answer holds its own `steer`, and fact 1 (a) reads a refused one as the leg's fault, in its own words.
4. *The journeys over a root that holds a draft.* Build the leg whole (link 1), then run
   `python scripts/gate.py --only journeys` BEFORE writing any fact. This data root is the first to hold an open
   draft and an `open-dataset-draft` command line; `conftest.py::otherwise_than_filed` runs `ServedLeg.read` and
   every `INVARIANTS` rule over it. Green: go on. Red or a crash there: the builder DISCARDS the draft through the
   dispatcher (`DiscardDraftPayload`, `campaign_acts.discard_draft`) after its last start ask, and you run it again.
   Still red: stop the START half (stop-if 2's way) and report the rule and its line; never edit `served_leg.py`.

**The builder:** `async def run_served_presses(workspace: Path, *, rows: int) -> None`, after `head_to_head_read`.
- Root: `config = campaign_config("potter", 1, bench_trigger="at_end")`, then exactly `run_forked_origins`' opening
  (`:1600-1613`): harness, stores, `stand_in_fetch`, `run_campaign`, `closed_round(stores, hop, 1, ...)`, its
  `ended_on` key, one prompt node and field. No round 1 closed: `SystemExit`, as `:1610`.
- `whole = CycleStart(origin_prompts=<every prompt node of the crown, verbatim>, pipeline_overlay=<per node, every
  non-prompt row of first step 1 whose value is not null, at its served value>)`. A null value is left out: in a
  start `null` CLEARS the candidate's value (`records/lineage.py::CycleStart.cleared`), which is an edit.
- `moved`: `whole` with that one prompt field's text + `" Anew."` (as `:1614`) and ONE overlay key set to another
  value its row admits (a number row: prefer `AUTHORED_TEMPERATURE` where the node has `temperature` and its value
  differs, else half the served value). The node, field, key and both values are filed.
- The fork asks, each `ForkCyclePayload(campaign_id=, cycle_id=, ...)` dumped `mode="json"` and handed to
  `ForkPreviewParams.model_validate`, answered at the door `params.host` names (§ The names: `answer_read(params,
  stores)` as `:1221` does, else `params.answered(Caller(stores))`):

  | ask | body |
  |---|---|
  | `fork_whole` | `round=1, candidate_id=str(key), start=whole` |
  | `fork_moved` | `round=1, candidate_id=str(key), start=moved, keep_rounds=True, reason="held by h24d", budget=Budget(rounds=0), lookahead=PRESS` |
  | `fork_unnamed` | `round=1, candidate_id="", keep_rounds=True, reason="held by h24d", start=CycleStart(pipeline_overlay={node: {key: <its served value>}})`, the key one whose value first step 1 read EQUAL at the crown and at the campaign root; none equal: an empty `start` is asked (`keep_rounds`, `reason`, `round` still judged), said in the report. The terminal's `resume --rewind 1 --steer node.key=<its own value>` (`presentation/cli/commands/launch.py:361-380`) |
- The draft: first step 2's dispatch on this leg's stores; then the start asks, each a dict handed to the
  `model_validate` of the `PARAMS_FOR_READ` row whose `route` is `/drafts/{draft_id}/start-preview`, answered the
  same way. Each body's launch half is `StartCheckinPayload(draft_id=, budget=, lookahead=).model_dump(mode="json",
  exclude_unset=True)` (§ The names); `head_to_head_id` and `arms` are added to it. `arms` are built as `asked_arms`
  builds them (`:1771-1782`: an `ArmRequest` per optimizer with that optimizer's own `nodes`), for `("potter", "capo")`:

  | ask | launch half, then what is added |
  |---|---|
  | `start_alone` | `budget=Budget(usd=2.0), lookahead=PRESS`; `arms=[]`, and `head_to_head_id="duel"` only where the row requires the field (§ The names), filed |
  | `start_arms` | `budget=Budget(usd=2.0)`; `head_to_head_id="duel", arms=[potter, capo]` |
  | `start_one_arm` | `budget=Budget(usd=2.0)`; `head_to_head_id="duel", arms=[potter]` |
  | `start_arms_ahead` | `start_arms` plus `lookahead=PRESS` |
- Per ask the builder files `{"asked": <the body as sent>, "answer": <the answer's model_dump(mode="json")>}` or
  `{"asked": ..., "refused": "<type>: <message>"}`: it catches `pydantic.ValidationError` and `PotterError` around
  the validate and the answer, and files `"refused": "no read answers /drafts/{draft_id}/start-preview"` where no
  row holds the route. Then `banked(stores, session, result, harness, workspace, name=SERVED_PRESSES,
  bench_trigger="at_end")`, the `off_script` check as `:1627-1629`, and LAST (as `run_controlled` files after its
  `banked`) `file_read(workspace, presses={...}, moved={...}, addressed={"campaign_id", "cycle_id", "candidate_id",
  "draft_id", "dataset": DATASET})`.
- Constant `SERVED_PRESSES = "served-presses"` after `WEB_USD` with its one comment line ("the bodies the fork
  preview and a draft's start preview serve, asked and filed, nothing pressed"); flag `("--served-presses",
  {"action": "store_true"})` after `("--gate-lost", ...)`; branch `elif args.served_presses:` before
  `elif args.banked_arms:`; row after `GATE_LOST`'s (§ House rules, SHARED: the one statement of each anchor): `Leg("potter", SERVED_PRESSES, ("--served-presses",), "the fork and start bodies the server serves")`.

**Probes:** `git grep -cw SERVED_PRESSES -- scripts/offline_run.py` 0 → ≥ 4; `python scripts/offline_run.py --optimizer
potter` builds the leg at base, its `read.json` holding seven asks, each `refused` (the fork asks on the base's
`pipeline_overlay` field, the start asks on the missing route). **Decisions and requests of every existing leg:
unmoved.**

**Stop-if.** (1) First step 1 finds no served value for any non-prompt key at the candidate (the pipeline read at a
searchpoint serves no `value`): build `whole` on prompts alone, drop the overlay half of `moved` and `fork_unnamed`,
and say so; the facts' overlay clauses then name themselves unbuilt. (2) First step 2: a resolver turn is owed or the
draft is not origin-ready offline (the world scripts no check-in reply): try `OpenOriginDraftPayload` on the root
run's origin once; if that is not ready either, stop the START half (the four start asks and fact 2), push the fork
half, and report what the draft lacked. Never script a check-in reply into `offline_world.py` here. **The START
half then has a named owner: judge chain h24e** (WAITS-ON this report's first-step-2 reading; files
`scripts/offline_run.py` and `tests/journeys/test_served_presses.py`): r24d's link 8 waits on it, link 7 does not.
Say so in the report's first line. (3) An ask at
base raises anything but the two caught kinds (the read door crashes on the new body): file its type and text as the
refusal only if it is raised by validation or a refusal; a crash inside `promptpotter/` is a finding, reported, and
that ask is left out. (4) The leg's wall (the gate's per-leg timing) passes the slowest existing potter leg's: report
it; cut nothing.

## Link 2: the two facts (`tests/journeys/test_served_presses.py`; RED at base, frozen)
One module, two facts, each reading `leg_read(legs("potter", SERVED_PRESSES))` and nothing else; models are validated
from the filed JSON (`ForkCyclePayload`, `CycleStart`, `StartCheckinPayload`, `HeadToHeadRequest` from
`promptpotter.domain`). Each fact collects EVERY failing clause as one line and asserts the list empty, so a landing
that turns all but one clause reads that clause by name. Module budget: `tests/CLAUDE.md` § Budget per test.

### Fact 1: `test_a_fork_press_is_the_asks_moves_and_nothing_else`
**The loss:** Confirm (and the terminal's steered `resume`) posts a `fork-cycle` body other than the edits the
operator made: an unmoved key recorded as an edit, a moved one dropped, a `keep_rounds` or `reason` lost on the way.
Silent: the fork runs. **Clauses**, on `presses`:
- (a) *served:* each of the three fork asks holds an `answer` whose `press` is not null. **Red at base, the designed
  line, once per ask:** `fork_whole: the fork preview serves no press (<the filed refusal>)`. Where the filed
  answer's `steer` is `refused`, the line is instead `fork_whole: the leg's steer reads refused (leg broken)`: a null
  press there is the leg's fault, never the code's. Where (a) fails for an ask, that ask's other clauses are skipped,
  not listed: at base the fact prints three (a) lines and nothing else.
- (b) *only those:* `CycleStart.model_validate(fork_whole.press["start"]) == CycleStart()`: an ask holding the
  candidate's own start whole moves nothing. Line: `fork_whole: press.start names <keys> the ask left as the candidate's`.
- (c) *every edit:* `fork_moved`'s `press.start.origin_prompts` has exactly the one node of `moved`, its prompt the
  asked one; its `pipeline_overlay` is exactly `{node: {key: <moved value>}}`; `config_overrides` and
  `node_narrowing` are `CycleStart()`'s. Line: `fork_moved: press.start is <dump>, the ask moved <node.field> and <node.key>`.
- (d) *as sent:* `fork_moved`'s press with its `start` set aside equals the asked payload with its `start` set aside
  (`round`, `candidate_id`, `budget`, `mode`, `keep_rounds`, `reason`, `lookahead`, `campaign_id`, `cycle_id`).
  Line names each field that differs, asked → served.
- (e) *no candidate named:* `fork_unnamed` holds a press (never null there), its `start` is `CycleStart()`, and
  `keep_rounds`, `reason`, `round` are as asked. Line: `fork_unnamed: ...`. (r24d link 7's stop-if 4 stops that LINK
  where nothing says what the start is cut against; this clause is what it stops on.)
- *vacuity:* `moved` names a prompt field and (unless link 1's stop-if 1 fired) an overlay key whose two values
  differ; else `held vacuously: the leg moved nothing`.

### Fact 2: `test_a_start_press_is_priced_on_the_keys_it_mints`
**The loss:** Start posts a `start-checkin` body other than the form showed, or the price beside it was read on other
keys than the ones Start mints (Symptom 3). Silent: the arms run, on a price that was another plan's. **Clauses:**
- (a) *served:* each of the four start asks holds an `answer` with a non-null `press` on the leg's `draft_id` (that
  it is a `StartCheckinPayload` is the answer model's own type, restated nowhere here). **Red at base, the designed line, once per ask:** `start_alone: no start preview is
  served (no read answers /drafts/{draft_id}/start-preview)`. Skips the ask's other clauses, as fact 1's (a).
- (b) *one campaign:* `start_alone.press` is `StartCheckinPayload(draft_id=, budget=Budget(usd=2.0), lookahead=PRESS)`,
  `head_to_head` null; `price` null; `unsent` empty.
- (c) *arms on the launch's bound:* `start_arms.press.head_to_head` equals `HeadToHeadRequest(head_to_head_id="duel",
  arms=<as asked>, budget=Budget(usd=2.0))`; `unsent` empty. (A named `press.budget` beside arms is refused by the
  payload itself, `command_payloads.py:624-629`: not a clause.)
- (d) *priced on its own keys:* `start_arms.price` is not null; `[a["arm_key"] for a in price["arms"]]` equals the
  press's arm keys, in order; every `price["arms"][i]["head_to_head_id"] == "duel"`; every `price["heads"][i]
  ["head_to_head"]` validates equal to `press.head_to_head`. Line: `start_arms: priced <id>/<keys>, Start mints duel/<keys>`.
- (e) *one arm is priced:* `start_one_arm.price` is not null and holds that one key under `duel`. (r24d link 8's
  stop-if 1 stops that link where one arm cannot be priced; this clause is what it stops on.)
- (f) *the unsent is said:* `len(start_arms_ahead.unsent) == 1`: the dropped look-ahead is said (that the press
  carries none beside arms is the payload's own refusal).
- No vacuity line is needed: (a) fails where an ask is missing.

**Probes:** `git ls-files tests/journeys/test_served_presses.py` 0 → 1; `git grep -c "def test_" --
tests/journeys/test_served_presses.py` 2. `python scripts/gate.py --only journeys` at your tip: exactly these two
red, each printing its designed line; print both verbatim in the report.

**The falsifier at base (fact 1; scratch only, never committed):** a frozen fact has no code to falsify, so prove
its clauses discriminate against a WRONG press. In a throwaway `git worktree add` of your tip, give
`ForkPreviewParams` the fork ask's fields and answer `press` = the ask, uncut (an echo: a few lines in
`read_params.py`, `pipeline_responses.py` and `launching.py::fork_preview`); rebuild the leg; fact 1 must read
(a) green, (b) and (e) red ("names … the ask left as the candidate's"), (c) red too (the uncut start holds more
than the two moves), (d) green. Second echo, the press with an EMPTY `start`: (b) green, (c) red. Third echo, the
uncut press with `reason=""` and `keep_rounds=False`: (d) red, the rest as the first. Print each clause's line
beside each scratch edit; `git diff --stat <BASE> HEAD -- promptpotter` stays empty. A clause that stays green under
all three is judged by nothing: delete that clause and say so.
Fact 2's falsifier needs a mounted read and is the lander's (§ Lander's checks 3).

**Stop-if.** (1) The echo needs more than those three files (a generated contract check refuses the scratch field):
skip the falsifier, name it NOT RUN with the refusing check; it becomes Lander's check 3's. (2) A gate check other than `journeys` reads red at your tip for the new leg (a doc table that must
list every `Leg`, a ledger row): name it in the report; where its fix is `docs/developer/offline-run.md`'s row, the
row rides the report and the red is the lander's; any other, stop and report.

## Not in this chain (each said in the report, none filed)
- **What the browser does with a served press** (posts `previewed.press` unchanged; Confirm and Start disabled until
  the read of the current state answers): `tsc` over the generated contract holds the type, r24d's Lander's check 1
  shoots it; no leg reaches a browser.
- **The terminal door's own wiring** (`cmd_resume` dispatching the press it was handed, never the payload it built):
  clause (e) judges the def the terminal asks, with the terminal's own body; a leg through `resume --rewind --steer`
  in a real CLI would hold the last hop. Not built here: it is green at base only while the steer's value is a moved
  one, and what it would pin (a raw `--steer` string or its typed value on the filed command) is exactly what link 7
  changes. Name it in the report as the one hop unjudged.
- **A press dispatched and its fork or arms read back:** the command files a start as sent and mints the seat's key;
  r24d moves neither (`ForkCyclePayload`, `CycleStart`, `StartCheckinPayload` unchanged, its key L unmoved).
- **The narrowing half of the deleted webapp fact is unheld** (a held param the operator opened is sent open on its
  node alone; an ask holding every node's rows as drawn answers no narrowing): at base the only reading of a node's
  drawn rows is the browser's `seededIntents`, a judge that rebuilt it would be a third owner, and a clause that
  holds whether link 7 cuts the narrowing or passes it through judges nothing. No ask narrows. The report says it
  under R24, verbatim: "the narrowing half of the deleted webapp fact is unheld".
- **r24d's holdout 1** (a tail resumed after any `sequence`): another judge chain's.

## Order and refs
1. Link 1, then link 2: one commit each on `arc/h24d`. Link 1 alone is green at base (a leg, no
   fact); link 2 adds the two designed reds.
2. `scripts/complexity_ledger.py::BASELINE`: regenerate (`--rebaseline`) for your gate, the raise's reason in the
   commit body and the report. Never merged by hand.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat 838b8db73 <arc> -- promptpotter webapp examples` is empty; `-- tests/journeys/served_leg.py
   tests/journeys/test_served_leg.py tests/journeys/conftest.py tests/CLAUDE.md scripts/offline_world.py
   scripts/leg_store.py scripts/gatehouse scripts/gate.py docs CHANGELOG.md` is empty.
2. Freeze the arc as `scn/r24d-bdn`; r24d's links 1-6 may land ahead of it. Replay r24d's links 7 and 8 onto it:
   `git diff scn/r24d-bdn <r24d tip> -- tests/journeys scripts/offline_run.py` shows nothing (r24d never opens
   them). Your one licence there is a 1:1 rename of a key a clause reads (`press`, `unsent`, `price`), each named in
   the landing's commit body; a reach that needs more than a rename stops the landing and goes back to a judge
   chain. Fact 1 turns green at link 7, fact 2 at link 8; a clause still red is that link's, read by its name ((e):
   link 7's stop-if 4; fact 2 (e): link 8's stop-if 1), and the link does not land on it. **Positive control:** fact
   1 (b) is compared with r24d's own scratch proof (a) (its link 7 § Proof: the ask holding the candidate's own
   start whole answers an empty start) on the same leg; where they disagree the LEG's `whole` is wrong: back to a
   judge chain, never a lander edit. Where h24d stopped its START half, link 8 waits on judge chain h24e; link 7
   does not.
3. On that replay, once, in a throwaway: (i) if the runner's echo falsifier was NOT RUN, make link 7's press def
   return the ask's `start` uncut: fact 1 (b) red; (ii) make link 8's read price `plan.heads()` in place of the
   press's head: fact 2 (d) red; (iii) drop `budget` from the head link 8's press builds: fact 2 (c) red. A clause
   green under its edit is deleted before the landing.
4. `gate.py --against 838b8db73`: every existing leg UNMOVED, `potter/served-presses` `no base`.
5. File the report's `offline-run.md` row; regenerate BASELINE and every generated file after the cherry-pick.

## Report (`report.md` on `out/h24d-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) first step 1's reading (nodes, keys, values at the crown
and at the root, nulls, each overlay key's validation and `fork_refusal` at base, `fork_unnamed`'s key or its empty
start); (2) first step 2's reading (`turn_owed`, origin-ready; the START half built, or stopped for h24e), first
step 3's `steer`, first step 4's journeys reading (draft kept or discarded), the door taken and whether
`start_alone` sent `head_to_head_id`; (3) the leg builds at base, seven asks filed, each refusal's text; (4) fact 1
red at base on (a) alone, printed; (5) fact 2 red at base on (a) alone, printed; (6) the three echoes' lines, or NOT
RUN and why; (7) `--against 838b8db73` every existing leg UNMOVED, `--digests`
unmoved; (8) `git diff --stat <BASE> HEAD -- promptpotter webapp examples` empty. **Then the lander's lines,
verbatim:** the `offline-run.md` table row for `potter/served-presses` (after which existing row it goes); the R24
line "holdouts 2 and 3 of the command-body clause are frozen on `scn/r24d-bdn`", the R24 line "the narrowing half
of the deleted webapp fact is unheld", the line "judge chain r30h folds `test_served_presses.py`'s two rules into
`served_leg.py::INVARIANTS` and deletes the module", plus anything a stop-if left unheld (the overlay half; the
START half, owned by h24e), each under R24; CHANGELOG: none; the BASELINE raise and its
reason. Then: per link its commit, +added / −deleted (`git diff --shortstat`) in `scripts/` and `tests/`,
`test_lines` and `test_facts` before → after, the leg's wall from the gate's per-leg timing, the probes before →
after with their commands. **Symptoms** (owed even if empty: say "none met"): each smell in a file you own, fixed
there, and each elsewhere as one line (`file:line`, symptom, suspected root).

## CHANGELOG
None: no user-visible change (one leg, two journey facts). You do not edit `CHANGELOG.md`; say "none" in the report.

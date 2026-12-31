# Persistence, state and recovery

Work lives in `.promptpotter/`: one campaign per `campaigns/{campaign_id}/`, every cycle (root, forks) flat under its `cycles/`; a campaign is paused, resumed, rewound or forked, never finished.

## Five entities on disk

The on-disk shape of [`../architecture.md`](../architecture.md) § Five entities.

| Entity | On disk | Id |
|---|---|---|
| Workspace | `projects/{tenant}/` | the tenant |
| Dataset | tenant upload `projects/{tenant}/datasets/{slug}/` first, then shipped template `promptpotter/assets/datasets/{name}/` | its content; the slug is a label |
| Campaign | `campaigns/{campaign_id}/campaign.json` | a root's `{dataset}__{6 hex}`, fresh per `new` (`campaign_store.py::CampaignStore.claim_campaign_id`); an L4 inner campaign's `{dataset}__{12 hex}`, its content (`inner/spawn.py::inner_campaign_id`); a nested name's `/` is written `.` |
| Cycle | `campaigns/{campaign_id}/cycles/{cycle_id}/` | `cycle_{content_hash[:12]}` (+ `_fork_`); a path resolves as `(campaign_id, cycle_id)` |
| Campaign by name | no file of its own: each root's last `CampaignRootRecord` on the account's `commands.jsonl` (`CampaignStore.roots`) | its `campaign_name`, the operator's; a root's name there is its line's `name`, never its manifest's `label`; a start's `into` files it `joined`, and `edit-campaign` `joined` or `left` (its draw stays its manifest's, so one that leaves and rejoins is the same measurement); what the campaign says of its roots is folded at each read, never filed (`evidence/head_to_head.py::head_to_head`); filed under the admission gate, in the step that asks its jobs (`initialization/mint.py::minting`) |

### The hierarchy address

Every served entry (`GET /hierarchy`, [`webapp/CLAUDE.md`](../../webapp/CLAUDE.md) § The served hierarchy) is keyed by an address the server mints and never renames:

```
campaign := [inside "~"] campaign_id                 bbeh__7c2e9a
cycle   := campaign "::" cycle_id                   bbeh__7c2e9a::cycle_7f3a
round    := cycle "/r" round_n                      bbeh__7c2e9a::cycle_7f3a/r2
candidate:= round "/" arm_key                        bbeh__7c2e9a::cycle_7f3a/r2/<ArmKey>
step     := cycle "/@" offset                       bbeh__7c2e9a::cycle_7f3a/@418
inside   := cycle ("~" cycle)*                     the L4 inner-tree chain, its owner cycle's address
```

A step's offset is the line index in its cycle's own ledger. A fork is stored as a sibling cycle, served as a child cycle.

## The latest launch

The latest launch is the box log's fold, never a file (`records/box.py::Box.latest_launch`, read by `cycle_addressing.py::latest_launch`): of the campaign launches started in a workspace (`new`, a browser Start, a fork, a resume, from any door; a launch refused before its run starts names nothing), the newest started's cycle, while its cycle dir stands and its campaign is active; one archived, deleted or cleaned up names nothing, never an older launch. It is what a verb given no address acts on ([`stable-api.md`](../developer/stable-api.md) § 5. CLI flags — `new` and `resume`). What a follower shows (`/sessions/active`: `/stage/`, an unpinned webapp) is `followed_cycle`: a cycle a run holds, the latest launch's first, else the latest launch, else the head of the host's exhibit for an account with "Try & learn" on ([`access-model.md`](access-model.md) § The perimeter).

## Verbs

`python -m promptpotter <verb> --help`. What `--help` does not say:

- **`delete-answers` and `land-data` are the only verbs that can destroy a measurement**: `land-data` drops each banked answer this code cannot read, counted by its `--dry-run`. `delete-answers --apply` (one dataset's answers, whole; refused while a campaign stands on one, naming it) is irreversible.
- `land-data`, `deploy-wait` and `deploy-starts` are the data-root verbs — [`../decisions.md`](../decisions.md) § 0011.
- Nothing the loop decides reads the noise floor (`CampaignConfig.origin_replicates`). A held-out pass holds a machine slot and an account reservation: refused `409 cycle_busy` on a taken cycle, it waits in its own process for the slot and its campaign's other runs.

## Layout

Every file under the data root is a row of `infrastructure/data_root.py::KINDS`: its paths, its shape and its fate; `land-data` is that table applied ([`../decisions.md`](../decisions.md) § 0011). What the table does not say is which file of the RUN data a reader should open:

```
projects/{tenant_id}/
  older_runs/{campaign_id}/           # a run (or check-in, by its draft id) this release cannot read, set aside whole; `inner/` holds its L4 inner runs
  .workspace/
    events.jsonl                      # workspace ledger — commands with no cycle, uploads, refusals
    commands.jsonl                    # the account's command log
  drafts/{draft_id}/                  # an open check-in, until Start or Discard
  campaigns/{campaign_id}/
    campaign.json
    cycles/{cycle_id}/                # root + forks, ALL FLAT
      dashboard.json  index.json  export.json  optimized.txt
      readout.log
      rounds/round_NNNN.json
      .runtime/
        cycle_events.jsonl            # append-only spine
        job.log                       # a detached launch's stderr
```

**No data is migrated**: a landing loads every file, whichever landing key wrote it, and stamps the root. A run or an open check-in one file of which does not load is moved whole into `older_runs/`: listed, deletable, read by nothing; a file in it no row names moves alone, and the run stays. A cache under `.cache/` that no code reads is dropped. A cached reply or a banked answer that does not load is dropped by `land-data` alone: a process's start refuses, naming the verb, and `land-data --dry-run` prints how many and the dollars they state. An account's dataset that does not load stays byte for byte, lists as blocked and starts nothing until it is edited. A log that does not load, or a file no row names, moves into its account's `.unnamed/`, else into `.unnamed/` at the root's top, and the landing says what a log begun anew is without: the command log's comparisons, the box log's launches of the day. Any other file that does not load refuses the landing, named; an account dataset's origin is read beside its definition and its evaluator's reply form as Start reads them, and one whose scored node only its backend's graph names is counted `unproven`, neither refused nor proven. The report counts each kind of file on one line; `--json` names each file. Each archived answer that loads and every survivor row stay untouched. An archived campaign stays in `campaigns/`, hidden by `lifecycle_status`.

A CLI read verb, or an embedded host's read, on a root another code landed refuses `data_root_unlanded` and names `promptpotter land-data`; the server's start lands it, and a writer lands it at its own entry, each unless that would drop a paid answer. The server's boot also warms the listing the webapp opens on (`maintenance/periodic.py::warm`); a fault it meets stands in the box log, where the `home:warm` probe reads it from any process.

## File reference

Each file's contract is its model; this says only what the type cannot. Every file of a cycle's folder follows its log, whoever appends the line (`cycle_log.py::CYCLE_FILES`): the run, or a sweep, a skip or a fork past its end.

| File | What the type does not say |
|---|---|
| `campaign.json` | One editor. The origin's locked criterion is a record on the root ledger, never written back. |
| `dashboard.json` | A fold of the ledger; a read serves the fold, never the file. |
| `index.json` | One writer, no reader — readers fold the ledger. |
| `rounds/round_NNNN.json` | The round's last statement, for the operator; a round resumes from its close on the ledger, never from its file. |
| `readout.log` | The run folder's text, for a reader with no browser: each round's block at its close (`render/phase.py::render_round_block`, off the served round, the optimizer's review among its facts), and at each stop the spend per kind, pass and node, each hold on the last scale, the schema repairs and the hard samples. Appended, never rewritten. The per-node I/O is served at `GET …/rounds/{n}/audit`; no file holds it. |
| `optimized.txt` | What the run has in hand, for the same reader: the prompt it last crowned (the start prompt until one is), how good it was read and on which rows, the model and settings it runs on, and the prompt itself, never wrapped. Written whole off the ledger by `bench/export.py::ExportProjection`: as the origin's walk opens, at each round's close and bench, and as the run stops or ends. `export --tier prompt` prints the prompt alone. |
| `.runtime/cycle_events.jsonl` | The only surface saying which optimizer node RAN (`llm_call` records); an `arm` record carries the individual's whole lineage. |

**The cycle runs on ledger records read over the fork chain**: the bank partition is appended at mint and a fork reads its parent's; `resolved_run`'s `read` (the search SPACE, `PipelineRead.declaration`) last wins, its `experiment` (the CELLS) is each launch's own and the chain's first stands (`STANDING_ROSTER`; `panel_moved` says a launch resolved another); a backend revision drift since the resumed run's own launch refuses the resume `revision_moved`.

## Diagnosing a live or stuck run

**Ledger tail → `cycles` → process table by command line → only then mtimes.**

1. **Ledger tail** (`.runtime/cycle_events.jsonl`) — the chronology; what the loop was asked is the account's `.workspace/commands.jsonl`, each `command`'s `command_ack`: `accepted` (armed, for the hold its `StandingEffect` names), `applied` (taken), `rejected` (no loop will), `voided` (its run ended untaken; where the run forks its own line, a `presses_carried` line moves its pause and its look-ahead onto the fork (`command_log.py::RUN_PRESSES`), and only a skip or an arms answer ends there; `auto` is a mode and stands for no run; a look-ahead press with `auto` off ends it at its own ack; the book reads a look-ahead press its slot no longer holds `voided` before any ack says so), `cancelled` (its act was interrupted).
2. **`python -m promptpotter cycles`** — derived `run_phase`, the producer reading, the pause cause.
3. **Process table, by command line** — which process holds the cycle.
4. **Mtimes** — only to date what the above explained.

A command is taken at the next **per-sample** checkpoint, so a pause asked mid-candidate looks like a freeze for seconds.

### Phase and liveness

`run_phase` is derived from the ledger and the cycle's holder, never written. **A cycle's hold is its job's claim** (`holders.py::holder_of`): the job whose claim the account's book filed last, while it is in flight on that cycle (`holders.py::in_flight`, its producer's token; a run moved onto a fork holds the fork alone); **attached is that job started and nothing else** (`CycleHolder.producing`), and no lock file under the cycle stands for it. `live` / `wedged` is graded off the LEDGER's mtime, never `dashboard.json`'s (written at a round's close and a drain alone). The reaper stamps `producer_vanished` only on a `running` or gate-holding cycle no job holds, asked under the admission gate.

### No control file; the budget rides the ledger

`.runtime/` holds no control file. The standing budget is the cycle's own `standing_budget` patches folded in order of arrival, each naming only what it changes; its money axes are the campaign's: what it was given is a `hold` on the account's book found by the campaign's directory (`CampaignStore.given_ceiling`), what the operator asked past the coupon beside it (`Hold.asked`); the budget a run brought to join another in flight is the bound of its job's `hold` claiming the cycle, open on each axis the run draws on the campaign's ceiling; and the ceiling a page shows is read off the two (`CampaignStore.read_campaign_ceiling`).

Every call holds the most it can cost: the text it sends, or its node's served input cap where the backend writes some of it, and the longest reply its cap lets it, on each attempt, at the dearest host that may answer. A book admits one send while any of its ceiling is left, so a run stops AT its ceiling and may pass it by what that send bills (the stop's `counted − cap`), and the stop names the cap a resume runs another cell under, or that it is not known (`spend_rows.py::StopSpend.raise_words`); `set-limits --overshoot on` (the standing record's `overshoot`, off by default) holds a call at its node's mean billed cost in the run once one has billed (`spend_book.py::SpendBook.expected`), a bill past it drawn on every hold above and served as the dashboard's `overshot`.

### Where the error text is

A failed cell's `ErrorCategory` and message land in the latest `rounds/round_NNNN.json` and `readout.log`. A death with no terminal record is machine-sleep or session-end class. Only a hard kill leaves containers behind; the next run on that backend sweeps them.

## Recovery: resume, rewind, fork

| Workflow | Command | Effect |
|---|---|---|
| Resume | `resume` | Continue the active cycle from its latest closed round. |
| Rewind | `resume --from N` | Same `cycle_id`; rounds after N displaced; resume at N+1. Admissible only if round N closed. |
| Operator rewind | `resume --rewind N` | Fork a sibling lifting rounds `0..N-1`, continue at N under the fork's start. |
| Fork on divergence | `resume --on-divergence fork` | Mint a sibling cycle rooted at the divergent round and continue (`accept` runs on past it; `halt`, the default, stops). |

Until an L1 round closes, a resume re-enters round 0 and asks the origin gate again; an origin the gate halted, resumed still unhealthy, passes on that resume. Refusals, from every way in: `409 cycle_busy`; `409 config_drift` (the dataset no longer resolves to the minted origin, unless policy-only, or its panel no longer holds a row the cycle drew: `mint.py::resolve_resume`); `409 ledger_unreadable` (remedy `land-data`, which names the file). **Which edits need a fork** is a knob's `Scope`: `POLICY` resumes in place; `DATA` and `IDENTITY` run divergence detection and halt rather than drift — revert, or fork. **A panel fork off a candidate that edits nothing inherits that candidate's measured C0** and buys no origin re-measure; a steer or seed re-measures it.

### The primitive

A fork is a new cycle whose first record names its parent, the offset and the rounds it LIFTS (`0` = clean offshoot). Nothing is copied: the parent's prefix is walked. What a cycle keeps of the one it begins from is one rule (`pipeline_resolve.py::run_start`): money and tokens are the campaign's, given anew to a copy alone; the rounds and clock standing on the parent ride the fork's mint (`CutRead.budget`), under any its start names, an offshoot's and a rebase's rounds being what the cap has left. A fork a run cuts itself goes on under its overshoot rule and its step too, the step's rounds counted on (`bench/fork.py::cut_run_fork`).

**A cut has a DIRECTION**: a steered fork is an `offshoot`, its parent running on beside it under the one ceiling; `scoring_divergence`, `operator_rewind` and an L2/L3 rebase **supersede**, pausing a parent still running and retiring it at the cut; the trigger alone implies it (`domain/fork.py::FORK_DIRECTION`), so no record stores it ([`../../promptpotter/infrastructure/store/CLAUDE.md`](../../promptpotter/infrastructure/store/CLAUDE.md) § The lineage tree).

### Human in the loop

HITL is the fork primitive: the webapp **Steer & fork**, a draft on the setup page until its Start, and the terminal's `resume --set config.PATH=VALUE` / `--rewind` fork a sibling; `keep_rounds` picks the act, the shape an applied mask takes ([`mask-projection.md`](mask-projection.md) § Applying one). The button and `pause` fire `pause` on one cycle; the first Ctrl+C is the `cancel` of the start its terminal asked, as every door's: each run it holds is paused, and a root holding no cycle yet ends cancelled, nothing minted (`launching.py::cancel_launch`). **The arm gate** (`optimization.arm_gate`: `off` · `review` · `author`) holds a round before any arm is measured; `submit-arms` answers it (naming no arm, it lists the drafts: index, title, edits, each param's old and new value, the prompt fields it changed), an arm naming its `draft` starting from that draft instead of the parent, banked so a resume re-holds only where no answer stands. The round judges it before its door answers: one arm that cannot run refuses the whole answer, and the round still holds. An operator's title is their own word: only potter's generator must name in its own every lever it moves. An inner cycle stops when its owner does (cause `enclosing`).

## Will a config change re-score? — the measurement cache

The measurement key is `node_configs` (overlay-merged `pipeline_params`, model included) plus the sample's content, never its dataset or position; a change at node *N* re-measures every sample whose pipeline ran past *N*. A running campaign runs its minted DECLARATION: editing `dataset.yaml` changes no existing campaign. Two campaigns on one dataset+config share a root `cycle_id`, so key a surface by `(campaign_id, cycle_id)`. **On L4 the identity inputs are read live** — land config fixes before an origin is measured. **Concurrent walks buy a cell once**: claim by OS file lock, share the row when it returns; a fresh pass (`pass_kinds.py::Pass.fresh`) claims nothing. **A cell holding several rows replays its first deliberate one** (a live row before a deprecated one, grade A before B, then the oldest), so a fresh diagnostic rescore files beside the run's answer and never displaces it.

## Changing the composite formula — fork, never swap

The evaluator compiles once at run init: edit `campaign.json::evaluator`, then `resume --on-divergence fork`; a mid-cycle swap makes the composite incomparable to its own past. The composite part is what θ is fit on, the route a latency, cost or reliability term reaches the race (the winner is picked by `round_ending.py::chosen`); keep correctness in the fitness part. `target_prompt_chars` is a fact about the CANDIDATE, so a length penalty's normaliser is a constant in the formula — the evaluator id hashes no candidate's facts (`evaluator.py::closure_id`).

## Lifecycle — archive, delete

`archive-campaign` is a flag, restorable by `unarchive-campaign`; `delete-campaign` removes the tree, or with `--keep-results` spares the keepsake. Both refuse only while a cycle is LIVE, record on the **workspace** ledger first, and never touch the measurement store. A surface missing from the data-root table is deleted by `--keep-results`.

# r10f: a call is joined to what it made: a reply is kept once its kind accepts it, a round's audit holds every call, and an arm files the reply items it was built from

## House rules
**Model: Opus** (four links; the landing key moves twice, the served contract twice, behaviour keys at links 3 and 4).
**BASE: `<BASE>`** = `origin/scn/r10f`, which the coordinator freezes at dispatch: `origin/release/next` plus one
judge hunk, **h10f**, which drops the `"candidate_idx": "candidate_idx"` pick from `scripts/offline_run.py`'s
`LEDGER["llm_call"]`. Record the sha and use it everywhere. Every def below was read at `655ae9cb9` (r10e, r16c and
seven other chains landed; r18e not yet). **Cite defs, never lines, and recount every count at your base.**
`briefs/common.md` binds you; where this brief differs, it wins.
**It differs:**
1. **No judge exists for this chain past h10f, and you add none, nor any test.** The proof is each link's probes,
   `gate.py --changed`, the steps on the committed step homes, and the tip's `--against`. A test that pins a mechanism
   a link replaces goes in that link; a test setup a link breaks is rewired there (`tests/factories.py::arm_state`).
2. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`): their lines ride your report, verbatim.
3. `gate.py --against` takes a REVISION: `python scripts/gate.py --against <BASE>`; no `/tmp/base` worktree. No xdist,
   no WSL gate. The co-author line names the model you run as.
4. **Data (operator, 2026-12-17): "its fine if any data is gone. we want a clean beautiful codebase."** A step
   translates what translates into the one shape and drops the rest, counted in its `did`; it never holds a landing.
   Never a legacy field, value or reader. The one unknown a step writes is `built_from: None` (link 3): architecture
   §0's unknown, which a default would counterfeit, not a legacy value.
5. "Prints N" below means `git grep -c` prints a line ending in `:N`; "prints nothing" means no line.

**NOT LANDED** (any false: say which link is on release/next, build from the first one missing):
`git grep -c "hash_call(" <BASE> -- promptpotter/application/scoring/judges/call.py` prints 1 (link 1);
`git grep -c "def newest" <BASE> -- promptpotter/domain/round_audit.py` prints nothing (link 2);
`git grep -c "built_from" <BASE> -- promptpotter` prints nothing (link 3);
`git grep -c "check_ids" <BASE> -- promptpotter` prints a count (link 4).
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r10f <BASE>`; if `origin/wip/r10f` exists, continue from it
(`git log`, `git show` first). Pass `-c core.longpaths=true` on a git command that writes the step homes; never set it
in a config file. Push only `wip/r10f`, `arc/r10f`, `out/r10f-report`. Commit as soon as a link's first edit compiles,
push `wip/r10f` after every commit, a `wip:` commit at least every ~20 minutes. **Each link ends:** its probes read,
`python scripts/gate.py --changed` green, one commit `type(scope): title` whose body names `r10f link N`, its step and
each key old → new, `git push origin HEAD:refs/heads/wip/r10f`.

**WAITS-ON (content checks at `<BASE>`; any false: stop, build nothing, say which):**
- **h10f is the base:** `git grep -c '"candidate_idx"' <BASE> -- scripts/offline_run.py` prints nothing (`655ae9cb9`:
  1).
- **r10e landed:** `git grep -c "def _lever" <BASE> --
  promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py` prints nothing.
- **r16c landed:** `git grep -c "unread_sends" <BASE> -- promptpotter/infrastructure/llm/reuse_cache.py` prints a
  count (`655ae9cb9`: 2), and `git grep -c "closed_unread" <BASE> --
  promptpotter/infrastructure/llm/spend_book.py` prints a count (`655ae9cb9`: 3).
- **r18e landed whole:** `git grep -c "def _start_as_asked" <BASE> --
  promptpotter/application/maintenance/steps.py` prints nothing (`655ae9cb9`: 1; r18e's link 4 deletes it with
  `_stood_at_cut`). Why: r05's `_start_as_asked` validates a fork's filed arm through the live
  `LaidSpan.candidate: ArmState | None`; with `_Arm.built_from` required, `test_step_homes` goes red on home
  `437e5045d3700d5a`'s fork payloads until r18e makes that step pure.
- **r13g landed whole** (the lead, 2026-12-17): `git grep -c "class _Stated" <BASE> --
  promptpotter/domain/narration.py` prints a count (`655ae9cb9`: nothing). r13g edits `cycle_state.py`,
  `dashboard_fold.py` (the same def, `DashboardFold.composed`), `dashboard_rows.py` and `steps.py`: four files of
  yours, so r10f runs after it, never beside it. Re-read each of those defs at `<BASE>`.
- **Where the landed tree contradicts a decision below, stop that link on the green prefix and name the def and the
  contradiction; never redesign it.**

**The freeze's key move.** h10f drops a field from the judge's ledger trace, so the `estimator` behaviour key and
`assets/estimator_corpus.json` (each `optimizer_calls` entry holds `candidate_idx`) move with it, and any fingerprint
whose material holds `optimizer_calls` alike. Where `<BASE>` left them unregenerated, the first link whose gate rewrites
them commits them, each named old → new as h10f's; anything else in the corpus moving is a stop.

**ORDER (planner, 2026-12-17).**
- After r10e, r16c and r18e (the WAITS-ON). r16c's link-2 step cleared the reuse caches, so no step here translates a
  bank.
- **Beside r16g** (running): you share `promptpotter/application/maintenance/steps.py` alone. r16g owns its two steps
  at the `STEPS` tail (its links 1 and 2) and their defs; you own your two steps (links 2 and 3) and their defs. Both
  append at the tail; the lander re-chains `from`. No other file of r16g's is yours, nor yours r16g's.
- **The overlap probe**, at each link's start, for `wip/r16g` and any chain the coordinator names beside you at
  dispatch: `git diff --stat <BASE>...origin/wip/<id> -- <§ File set minus steps.py>` prints nothing, and r16g's
  hunks in `steps.py` touch no def of yours. A hit stops the link that owns the file, named.
- **`steps.py`'s rule is r18e's** (its module docstring): a step is pure, spelling the shape it reads as raw keys (dict
  walks), never a live model's; a domain constant it reads is frozen in `steps.py` as the literal it held at the key
  the step leaves. Your steps import no live model, add no line to `steps.py`'s import block, and append at the tail
  only.

## ROOT IT CLOSES

**R10 · An optimizer is a manifest of library members; a plugin completes every registry**
(`docs/specs/code-debt-cleanup.md` § R10). This chain's part: **the call a member made is joined to what it made,
on the line that filed each: a reply is kept only once its kind accepts it; a round's audit holds every call it made,
each naming its `call_id`; a proposal carries, and its arm files, the reply items it was built from, for every member
that builds off a reply, every reply item an arm or a refusal; every surface reads the join off served keys. With it
goes the R10 residue in files this chain owns.**

Rows, all four IN, each closed whole (re-run each re-test at your base first: one already closed is named, not
built):
- **A reply its kind refuses stays banked and replays its refusal** (link 1). Re-test: a reply its kind refuses
  leaves no `<reuse>/<key>.json`; and a banked reply its kind now refuses is re-sent, never replayed.
- **A node calling once per candidate keeps its last call alone in a round's audit** (link 2). Re-test: a CAPO
  round's served `audits` hold one block per `llm_call` line of the round.
- **An arm does not file the reply variant it was built from** (link 3). Re-test: every `arm` line of a potter round
  whose proposal `l1_generate` wrote names that call's `call_id` and its item (`variants.N`); `L1Variants.tsx` shows
  the shown variant's arm by it.
- **A rename naming one wire name for two fields repeats its refusal once per field** (link 4). Re-test: an
  `output_schema_field_names` edit naming one wire name for two fields files one refusal.

And the R10 Nit (§ Nits, owner r10f): `git grep -cE "is NodeKind.LLM" -- promptpotter/application` reads 4 at
`655ae9cb9`, not the 5 filed. Only `optimizer_manifest.py::_llm` reads a schema; the other three
(`optimizer_contract.py::Calls.refusal`, `RoundWalk`'s `proposer` property, `optimizer_manifest.py::row_members`) read a
member's or a row's own kind, a different subject, and stand. Link 4 closes it 4 → 3; the report hands the lander the
re-worded target.

**R10 after you.** You do not mark R10 DONE: you report what stands. Read § R10 at base: at `655ae9cb9` it holds these
four rows and no other (r10e filed the rename row here and one row under R21). A row beyond these four is not yours:
name it. The heading's probe (`git grep -cE "optimizer_contract\.Proposer\)" -- promptpotter`, 7 / 4 files at
`655ae9cb9`) counts `Proposer` subclasses and has no zero target; you neither add nor delete one: report it before →
after.

## Census (no commit; its output opens the report; recount every line at base)

1. Every `Calls` read and its callers: `git grep -nE "\.(ask|ask_each|answer)\(" -- promptpotter/application
   examples` minus `cache.answer`: `capo/members.py::CapoInit.propose`, `gepa/members.py::GepaReflect.propose`,
   `levi/members.py` (`LeviSeed`, `LeviParadigmShift`, `LeviRefine`), potter `l1.py::l1_generate` and
   `::distil_critique`, potter `members.py::_run_transition`, `rewrite.py::Rewrite.propose`,
   `examples/optimizer-plugin/example_optimizer/members.py` (two). The bench's: `bench/node_context.py::BenchCalls`;
   `bench/llm_call.py::answer`'s two callers (`BenchCalls.answer`, `bench/task_context.py::run_checkin`).
2. Every child writer: `git grep -nE "\.child\(|\.edit\(|\bProposal\(" -- promptpotter/application examples tests`:
   `capo/members.py` (`CapoInit`, `PopulationRejoin`'s bare `Proposal(individual=m)`), `rewrite.py::Rewrite.child`,
   `::rewrite`, potter `l1.py::l1_generate`, `::_recombined`, `variation/members.py`, `runner/round.py::operator_arms`
   and the defs it calls, `bench/node_context.py::BenchChildren.child`, `::edit`, `tests/rules/test_l1_edits.py`,
   `tests/edges/test_inner_tasks.py`.
3. Every arm-state constructor: `git grep -nE "Proposed\(|Measuring\(|Measured\(|Cut\(" -- promptpotter tests`:
   `optimizer_contract.py::Proposals.arms`, `bench/node_context.py` (a reference's `Proposed`), `origin.py`,
   `runner/measure.py` (the adopted's), `scoring/arm_states.py::measuring`, `tests/factories.py::arm_state` (21
   callers in `tests/`). `arm_states.py::_CARRIED` is derived off the fields and needs no edit.
4. Every reader of a round's audit by node: `git grep -nE "\.nodes\b" -- promptpotter` narrowed to `RoundAudit` /
   `CurrentRound` holders: `domain/cycle_state.py` (`_start_own`'s `_calls`, `_audit`, `closing_audit`,
   `dashboard`), `domain/dashboard_fold.py` (`CurrentRound.nodes`, `DashboardFold.composed`), potter
   `behavior_checks.py::_l1_block`, `::_l2_reply` (and `ValidatorContext`'s comment), `inner/transcript.py::_fired`,
   `views/render/repairs.py`; webapp `lib/hooks/useRoundNodes.ts`, `components/node-surface/NodePane.tsx`.
   `scripts/offline_run.py` dumps `round_audits` into each leg's `served.json` and reads no field of them.
5. Every caller of `LLMReuseCache.answer` and `hash_call`: `bench/llm_call.py::llm_call`,
   `scoring/judges/call.py::ask`, `tests/edges/test_search_point.py`, `tests/rules/test_search_point.py`
   (`hash_call` alone). Each caller hands the cache the request AND its hash.
6. Every filed model nesting an arm state or a proposal: `git grep -nE
   "\b(ArmState|Concluded|Proposed|Measuring|Measured|Cut|Proposal)\b" -- promptpotter/domain`, kept where a record
   kind holds it. At `655ae9cb9`: `domain/records/rounds.py` (`ArmRecord.state`, `RoundProposedRecord.proposals`,
   `RoundClosedRecord`'s arms), `domain/records/run_phase.py` (`drafts`). `campaign_config.py::LaidSpan.candidate` is
   never filed (built on read from the parent's `ArmRecord`s, `campaign_store.py::read_laid_spans` / `cut_span`; no
   home holds `"candidate": {`); `round.py`, `narration.py` and `cycle_state.py` hold arms in memory or in derived
   checkouts. Also each `l2_memory` slice on the committed step homes (`tests/edges/step_homes/*`): 39 at
   `655ae9cb9`, every one `"recombinations": [], "for_round": null`.
7. `llm_call` lines on the committed step homes: 34 at `655ae9cb9`, each holding `candidate_idx`, none with an empty
   or missing `call_id`.
8. Every table keyed by `ValidationReason` (`git grep -nE "ValidationReason\." -- promptpotter webapp/lib`): link 3
   adds two values.

## File set (every file this chain may edit; any other is a cut, one line under "Rows to file")

- link 1: `promptpotter/infrastructure/llm/reuse_cache.py` (`LLMReuseCache.answer`, `_replay`, `Answered`, the
  read that moves in), `promptpotter/application/bench/llm_call.py` (`llm_call`, `_answered_record`, `_filed_reply`,
  `_parsed_dump`, `answer`), `promptpotter/application/scoring/judges/call.py` (`ask`'s one call),
  `tests/edges/test_search_point.py` (its `cache.answer` call), `promptpotter/infrastructure/llm/CLAUDE.md` (one
  line), `promptpotter/application/scoring/judges/CLAUDE.md` only where a line goes stale.
- link 2: `promptpotter/domain/round_audit.py`, `promptpotter/domain/records/llm_calls.py`
  (`LLMCallRecord.call_id`, `.candidate_idx`), `promptpotter/application/bench/llm_call.py` (`LLMCallContext`,
  `_call_record`), `promptpotter/application/bench/node_context.py` (`BenchCalls._context`),
  `promptpotter/domain/cycle_state.py` (`_start_own`'s `_calls` line, `_audit`'s `LLMCallRecord` case,
  `closing_audit`, `dashboard`'s `nodes=` argument; no other line), `promptpotter/domain/dashboard_fold.py`
  (`CurrentRound.nodes`, `DashboardFold.composed`'s `nodes`), potter `behavior_checks.py`,
  `promptpotter/application/inner/transcript.py::_fired`, `promptpotter/application/views/render/repairs.py`,
  `webapp/lib/hooks/useRoundNodes.ts`, `webapp/components/node-surface/NodePane.tsx`, `webapp/lib/CLAUDE.md` (the
  audit's row of § Display-data sources), `steps.py` (one step).
- link 3: `promptpotter/domain/arms.py` (`ReplyItem`, `Replied`, `Proposal`, `_Arm`), `promptpotter/domain/failures.py`
  (`ValidationReason`, two values) and every table census 8 finds, `promptpotter/application/optimizer_contract.py`
  (`Calls`, `Children`, `Proposals.arms`), `promptpotter/application/bench/node_context.py` (`BenchCalls`,
  `BenchChildren`, the reference `Proposed`), `promptpotter/application/bench/llm_call.py` (`_Call`, `llm_call`,
  `answer`), `promptpotter/application/bench/task_context.py::run_checkin` (reads `.said`),
  `promptpotter/application/runner/round.py::_one_arm_each`, `runner/measure.py` and `origin.py` (their one `Proposed`
  each), `promptpotter/application/scoring/arm_states.py::measuring`, potter `l1.py` (`l1_generate`, `_recombined`,
  `distil_critique`), `members.py` (`L2Context.parse`, `L3Plan.parse`, `_run_transition`), `records.py`
  (`Recombination`), `promptpotter/application/optimizers/rewrite.py`, `capo/members.py`, `gepa/members.py`,
  `levi/members.py`, `promptpotter/domain/dashboard_rows.py::ServedArm`, `webapp/lib/derivations/` (one def),
  `webapp/components/node-surface/{L1Variants,NodePane}.tsx`, `examples/optimizer-plugin/example_optimizer/members.py`
  and its `README.md` (row "The round, inside a member" and row "An arm, from a reply"),
  `docs/developer/node-standard.md` (the `Children.child` clause), `tests/rules/test_l1_edits.py` (its `Proposal`),
  `tests/factories.py::arm_state` (`fields` gains `"built_from": []`, a setup rewire), `steps.py` (one step).
- link 4: potter `members.py::L1Generate.lever_refusals`; `promptpotter/application/optimizer_manifest.py` (`_llm`
  deleted, its callers `_effort_floors` and `_select`); `promptpotter/domain/pipeline_schema.py` (one property beside
  `llm_node_names`); `optimizer_contract.py` (`RoundWalk.walked`, `RoundWalk.steps`, `ReviewReading.check_ids`);
  `runner/round.py` (the two `walk.walked` reads); potter `l1.py` (the `check_ids=` writer).
- every link: `scripts/complexity_ledger.py::BASELINE` and the generated files (`landing_key.json`,
  `docs/specs/*.generated.json`, `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`, the
  served contract, `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`), by their
  scripts only.
- Read, never edited: `scripts/offline_run.py` and the rest of the holdout, `application/bench/children.py`,
  `domain/opt_search_point.py`, `domain/campaign_config.py`, `tests/journeys/served_leg.py` (r16g's hunk).

## Symptoms (read at `655ae9cb9`; each is fixed in the link named)

1. `reuse_cache.py::LLMReuseCache.answer` saves a reply right after `send()`; `bench/llm_call.py::_answered_record`
   reads it by its kind only afterwards (`_filed_reply`), and `llm_call.py::answer` binds it to the request's model
   after that (`reply.model_validate`). A refusal of either is kept and replayed on every later ask. Link 1.
2. `llm_call.py::_parsed_dump` reads "a fresh send's model and a replay's dict alike": a reader of two shapes, there
   because the bind happens after the keep. Link 1: it goes.
3. Each cache caller hands the cache the request AND `hash_call(request, provider=…)`: one rule spelled at each caller.
   Link 1: the cache hashes the request it is handed.
4. `domain/cycle_state.py::CycleState._audit` keys `_calls[rnd][record.node]`: a node's second call in a round
   replaces its first, and a resumed round that re-asked keeps the re-ask alone. Link 2.
5. `domain/records/llm_calls.py::LLMCallRecord.call_id: str = ""`: a default no writer uses, for the one key a
   call is joined by. Link 2: required.
6. `LLMCallRecord.candidate_idx` (copied from `LLMCallContext.candidate_idx`, set by `BenchCalls._context`) is read by
   nothing in the package; its one reader was the judge's ledger trace, which h10f dropped. It is the older,
   call-side half of the join link 3 files on the arm. Link 2 deletes it from both models.
7. `inner/transcript.py::_fired` prints one entry per node off the audit's one block: a node called N times in a
   round reads to an L4 outer as called once, with its last call's repairs and error. Link 2.
8. `runner/round.py::_one_arm_each` merges a proposal held twice (unioning `parent_ids`), and
   `optimizer_contract.py::Proposals.arms` merges again with `setdefault` on a list it is always handed merged: two
   doors into one merge, each keying an invalid proposal by a different index. Link 3: one door.
9. `webapp/components/node-surface/L1Variants.tsx::GroundedArms` lists every grounded arm of the round because no
   variant knew its arm: r10c's stand-in for the join. Link 3 deletes it.
10. Potter `l1.py::_recombined` drops a spec it cannot build into a `dropped` list nobody reads: a reply item that
    became neither an arm nor a refusal, with its cause lost, a state the run enters and cannot report. Link 3: a
    refused child that files why.
11. `bench/llm_call.py::llm_call` mints `call_id` inside and returns only the response, so no caller can name the call
    it made. Link 3: it returns the id with the reply.
12. `Children.child(..., hosted_by=…)` names the node whose reply decided a child, beside the reply item that names
    the same call: two doors for one fact. Its one caller passes a literal (`l1.py::l1_generate`'s
    `_recombined(..., host="l2_context")`), potter's default L2 row name, so under renamed rows a hosted child's
    `Variation.node` names a row the manifest does not hold. Link 3: the item names its node; `hosted_by`, the
    literal and `_recombined`'s `host` go.
13. `L1Generate.lever_refusals` words one refusal per field whose wire is taken twice. Link 4.
14. `optimizer_manifest.py::_llm` filters a schema's declared nodes by kind where the schema owns that read. Link 4.
15. § Nits, in files this chain owns: `runner/round.py` reads `walk.walked[2]` beside a tuple unpack
    (`git grep -cE "walked\[[0-9]\]" -- promptpotter` 1 → 0: `RoundWalk.walked` returns named fields read by name);
    `ReviewReading.check_ids` and its writer `l1.py` are read by nothing (`git grep -c "check_ids" -- promptpotter`
    2 → 0). Link 4.

Elsewhere (for the lander to file, each with its root):
- R29, owner r29c: `scripts/offline_run.py::Canon` masks every 32-hex value and dict key as `<id>` because
  `llm_call` mints uuid4 call ids, so a map keyed by call ids collapses to one entry in every compared file (why
  link 2 files lists). Root: the offline world mints its own call ids, as it owns its clock and order.

## What the planner read, and did not run

Read at `655ae9cb9`: every def cited here; the offline judge's canon and `LEDGER` picks; r18e's and r16g's briefs
(their `steps.py` defs); the committed step homes (census 6, 7). Nothing was built, sketched or run: no gate, no
leg, no probe, no key or digest.

## Link 1 [no key expected]. A reply is kept once its kind accepts it

**The decision.** The cache owns its keep, so it reads before it keeps; it is handed DATA, never a callable or a flag.
- `LLMReuseCache.answer(send, *, node, kind, provider, request)`: `key` goes and the cache hashes the request it is
  handed (`hash_call`, its module's); `llm_call` and `judges/call.py::ask` stop hashing.
- **On a miss**, the reply is read before `_save`: where `request.response_model` is set, bound to it (the one bind
  `answer` makes today: the client's parsed model, else `content` through `try_parse_json`) and filed under the kind
  that model files (`_filed_reply`, moved beside the cache as its one reader). A refusal of either raises
  `OptimizerPromptParseError` carrying the reply's content, usage, model, finish reason and attempts, as
  `_answered_record` raises it today, and nothing is kept. `claim_call_price(key)` stays right after the send (the
  send metered itself); `llm_call`'s `except` files the failed line as today.
- **On a hit**, `_replay` reads the kept reply the same way, BEFORE `replay_price`, `request_bound` / `replay_bound` /
  `refuse_unbounded_replay`, `claim_call_price` and `emit_replay_usage`: a kept reply its kind refuses is a miss, as
  an unreadable entry is (logged the same way), so it meters nothing, is claimed by nothing, and is sent; a fresh
  reply that reads replaces it.
- `Answered` carries the bound reply and its `FiledReply`; `_answered_record` files `Answered`'s, `answer` returns
  `Answered`'s bound reply: its `model_validate` / `try_parse_json` lines and `_parsed_dump` go. A request with no
  `response_model` (the judge's) is read by nothing and kept as today. `llm_call`'s pre-send refusal of a model that
  files no kind (`_reply_kind`) stays where it is.
- Wording (distinct from r16c's `unread_sends` / "its bill never read" in the same file): "kept once its kind accepts
  it", in the docstring, the commit and the `infrastructure/llm/CLAUDE.md` line.

**Proofs.** A scratch probe (never committed), printed whole, through `llm_call` on a scratch cache and ledger with a
stub send: make a kind refuse in the probe's process alone (patch `REPLY_KINDS.parse` to raise a `ValidationError`
for one kind; no shipped shape refuses what its request model bound, so no leg reaches this). (a) A fresh reply its
kind refuses raises one `OptimizerPromptParseError`, leaves no `<reuse>/<key>.json`, and its failed `llm_call` line
holds the reply's usage: base the file exists → tip absent. (b) Keep a reply that reads, then make its kind refuse
that reply alone and ask again, the stub answering a different one: tip, one send, no replay usage emitted, and the
cache holds the new reply; base, no send and the refusal replayed.

**Keys.** L, P, T: unmoved. B: name each fingerprint's verdict (an unrun line may move one); no request or decision
moves on any leg.

## Link 2 [L, P]. A round's audit holds every call it made

**The decision.**
- `domain/round_audit.py`: `NodeBlock.call_id: str` (its line's, stamped by `build_node_block`);
  `RoundAudit.nodes: dict[str, list[NodeBlock]]`, each node's calls in firing order; one read,
  `RoundAudit.newest(node) -> NodeBlock | None`, the node's last call. **Lists under the row, not a map keyed by
  `call_id`**: the judge's canon reads every 32-hex dict key as `<id>`, so a map keyed by call ids collapses to one
  entry in every derived file the judge compares; a block's `call_id` value canonicalizes alike and the list keeps
  every block.
- `LLMCallRecord.call_id: str`, required (Symptom 5). `LLMCallRecord.candidate_idx` and
  `LLMCallContext.candidate_idx` go (Symptom 6); `BenchCalls._context` keeps `idx` for its seed alone.
- `CycleState`: `_calls: dict[int, dict[str, list[NodeBlock]]]`; `_audit`'s `LLMCallRecord` case appends;
  `closing_audit` and `dashboard` hand out copies. `CurrentRound.nodes` and `DashboardFold.composed`'s `nodes` take
  the same type (one shape in both homes, the module's docstring).
- Readers: potter `behavior_checks.py::_l1_block` and `::_l2_reply` read `audit.newest(row)` (a re-ask after a
  resume is the call the round's arms came from), `ValidatorContext`'s comment follows; `views/render/repairs.py`
  sums every call's repairs.
- `inner/transcript.py::_fired` (Symptom 7) reaches an L4 outer's prompt (`Connector.cell_transcript`, potter's
  `dispatch/injections/panels.py`):
  - one entry per node: `node` for one call, `node ×N` for N;
  - `repaired` sums every call's repairs; `FAILED` names how many calls failed, with the newest failure's error;
  - a node called once prints byte for byte as today.
- Webapp: `useRoundNodes.ts` serves `Record<string, NodeBlock[]>`; `NodePane.tsx` hands `CallRun` the node's calls
  and shows one, picked through `components/ui/Select` ("call k of N"), newest first; a node with one call shows no
  picker; the pick resets in the render phase when the node or the round changes (`webapp/CLAUDE.md` § State reset).
  `webapp/lib/CLAUDE.md`'s audit row reads "per-call LLM I/O, by node".
- **The step:** one, at the `STEPS` tail, from your base's key, under r18e's rule (raw keys, no live model). Over every
  `llm_call` line it drops `candidate_idx`, and it drops a line whose `call_id` is missing or empty (none on the
  homes; any on the desk or the box is dropped, never held). Its `did` counts both. It bites on every home
  (census 7); zero lines rewritten over every home is a stop, named. `dashboard.json` and `rounds/*.json` are derived
  checkouts no landing parses: left.

**Proofs.**
- On the CAPO leg's home (`python scripts/offline_run.py --optimizer capo`, or the home `--against` builds), per
  round: `llm_call` lines beside the blocks in `served.json`'s `audits`. Base: one block per node. Tip: equal to the
  lines.
- The same home's `dashboard.json` bytes, base → tip: `CurrentRound.nodes` now serves every call's prompt and reply,
  and `dashboard.json` is rewritten on every persist. Print both; the lander weighs them.
- `test_step_homes.py` green, the step's counts printed per home.

**Keys.** L: MOVES, one step (name each ledger row it touches from `landing_key.json`). P: MOVES (`RoundAudit`,
`NodeBlock`, `CurrentRound`): regenerate `scripts/build_specs.py` and `scripts/build_ts_types.py`, name
`SERVED_CONTRACT` old → new. B: name each fingerprint. T: unmoved.
**A paid re-ask.** An L4 outer request whose inner round called a node more than once now reads `node ×N`, so its
reuse key moves: on a user's home, the next ask of each such outer call is sent again and billed. Name it in the
commit and the report.
`--against`:
- Every leg's trace is UNMOVED except an L4 outer request whose inner round called a node more than once (its
  transcript line reads `node ×N`; expected, name each such leg).
- Derived `served.json` and `dashboard.json` MOVED on every leg serving an audit (the reshape, expected and named);
  `readout.log` moves only where a round called a node twice: name each such leg.
- A leg that fails, or any other request that moves, stops the link.

## Link 3 [L, P, B; T expected unmoved]. An arm files the reply items it was built from

**The decision.**
- **The item.** `domain/arms.py::ReplyItem(FrozenModel)`: `call_id: str`, the `llm_call` line that answered; `node:
  str`, the row that call was filed under (`LLMCallContext.node`); `item: str`, where in that call's reply: a filed
  reply's dotted path (`variants.2`, `recombinations.0`); for a text reply, the index of the text its member read off
  it where one reply made several children, else empty, the reply whole.
- **The proposal carries it, the arm files it.** `Proposal.built_from` and `_Arm.built_from`:
  `list[ReplyItem] | None`, REQUIRED, no default (`domain/CLAUDE.md` § Tolerance: a scoring model's field is
  required). Every constructor in census 3 passes it, `Proposals.arms` copies it, `arm_states.py::measuring` carries
  it. Its description:
  - a list holds the reply items that wrote it, in the order they wrote it;
  - `[]` means no reply wrote it: the origin, a reference re-read, an operator's arm, a deterministic variation, a
    rejoined population member;
  - `None` means unknown: filed before arms named their reply items. Only the step writes it (architecture §0: the
    unobserved is unknown, never a default; r16c's `unread_sends` reads `None` on rows filed before, alike). No code
    path builds `None`.
- **Not on `IndividualLineage.variations`**: lineage rides the individual across rounds and into every population
  slice (a rejoined member, `capo/members.py::PopulationRejoin`, would name a call no reply of its round made), and
  of two proposals merged into one arm it keeps the first's alone. The reply item is a fact of the round's proposal.
- **One merge.** `_one_arm_each` unions `built_from` beside `parent_ids` (order kept, no item twice; `None` if either
  is `None`: a draft filed before can be resumed into a round). `Proposals.arms` builds one `Proposed` per proposal:
  its `setdefault` and its "proposed twice" sentence go (every caller hands it `_one_arm_each`'s list:
  `round.py::announce_population`, `measure.py::_walk_population`).
- **The call names itself** (Symptom 11). `llm_call` keeps minting the id per call (`_Call.call_id`) and returns it
  with the reply: `domain/arms.py::Replied[T]`, a frozen dataclass, `said: T`, `call_id: str`, `node: str`,
  `def item(self, item: str = "") -> ReplyItem`. `llm_call -> Replied[LLMResponse]`; `llm_call.py::answer -> tuple[
  Replied[M], int]`; `task_context.py::run_checkin` returns `.said` with the repairs. `Calls.ask -> Replied[str]`,
  `Calls.ask_each -> list[Replied[str]]`, `Calls.answer -> Replied[M]`; `BenchCalls` builds each from `llm_call`'s
  return. A context reused across two calls files two ids.
- **A child names it.** `Children.child(..., built_from: Sequence[ReplyItem] = ())` and `Children.edit(...,
  built_from=…)` (appended; `None` stays `None`): one name for one fact, and the parameter cannot carry the field's
  unknown. `hosted_by` goes (Symptom 12): a child built from another row's reply item takes
  `Variation(node=node_source(<optimizer>, item.node), mode="llm")`, every other child the member's own `_variation`,
  as today. Sites:
  - potter `l1.py::l1_generate`: variant `i` of `generated.said.variants[:n_variants]` names `variants.i`; its own
    recombination `i` is stored as a `Recombination` naming `recombinations.i` of this call;
  - potter `records.py::Recombination.source: ReplyItem`, required; `members.py::L2Context.parse` stamps each of L2's
    with L2's call (`layer.parse` takes the `Replied`, `_run_transition`); `L3Plan.parse` reads `.said`;
    `distil_critique` reads `.said`;
  - **`_recombined` (Symptom 10, the lead's decision, 2026-12-17: a state the system can enter is reported):** it takes the round's parent, loses
    `host` and `dropped`, and every spec is an arm or a refusal. A spec that fails a test becomes one refused child
    (`children.child([main if main is a population member else parent], failures=[ValidationFailure(axis=
    "recombinations", value=<main>+<donor>: <from_donor>, reason=…)], changes_description=spec.changes_description,
    built_from=[spec.source])`), with a new `ValidationReason` per test: `RECOMBINATION_PARENT_UNKNOWN` (a main or
    donor its id head names no measured individual, or a main outside the population) and
    `RECOMBINATION_TAKE_OUT_OF_RANGE` (`take` outside `0 < n ≤ most_donated`); every table census 8 finds gains its
    rows (L2 heals off a reason);
  - `rewrite.py`: `Rewrite.child`, `Rewrite.rewrite` and `Rewrite.landed` take the `Replied[str]`; a reply out of form
    still names the proposal it refused; `Rewrite.propose` zips `ask_each`'s replies;
  - `capo/members.py::CapoInit.propose`: child `n` names its text's index in `listed`; draw the indices
    (`rng.sample(range(len(instructions)), k)`, the same draw `rng.sample(instructions, k)` makes: verify that no
    decision moves); the out-of-form child names the reply whole;
  - `gepa/members.py::GepaReflect`, `levi/members.py` (three members), the example plugin's two members: hand their
    `Replied` on;
  - `PopulationRejoin`, `variation/members.py`, `runner/round.py::operator_arms`: no reply, `()`.
- **Served.** `ServedArm.built_from` (`ServedArm.of`, off the arm); `LiveCandidate` inherits.
- **The browser reads the join off two served keys** (`ServedArm.built_from`, `NodeBlock.call_id`): a lookup, as arms
  are joined on `reading.arm.key`, merging no series (`webapp/lib/CLAUDE.md` § Display-data sources). One def in
  `webapp/lib/derivations/`: the round's arms whose `built_from` names a call (and an item). It is the one reader of
  `None`: where any of the round's arms reads `None`, it answers "not filed for this round". `NodePane.tsx::CallRun`
  names, for EVERY optimizer's call, the arms it built (`webapp/CLAUDE.md` I11), reading `useRound` for every
  optimizer block (today only for `l1`). `L1Variants.tsx` takes the block's `call_id`, names the shown variant's
  arm(s) and each recombination's (a refused one shows its failure), and shows the joined arm's
  `evidence_grounding.field` (its panel) beside the citation; `GroundedArms` goes (Symptom 9).
- **The step:** one, at the `STEPS` tail, under r18e's rule (raw keys, no live model, no import line). Each count goes
  in its `did`:
  - `"built_from": null` into every filed arm state and proposal (census 6: `arm` lines' `state`, `round_proposed`
    proposals, `round_closed` arms, `run_phase` drafts);
  - each stored `l2_memory` slice: `"recombinations": []`, `"for_round": null` (a spec filed before names no reply;
    0 on the committed homes);
  - `did`: "an arm or proposal filed before reads its reply items unknown; a pending L2 recombination filed before is
    dropped".
- Docs: `docs/developer/node-standard.md`'s `Children.child` clause gains "and its arm the reply items it was built
  from"; the plugin README's row "The round, inside a member" says what `ask_each` returns, and row "An arm, from a
  reply" what `self.child` takes.

**Proofs.**
- On the potter straight leg's home: of the `arm` lines of rounds ≥ 1 whose proposal `l1_generate` wrote, how many
  name an `llm_call` line of that node in the same ledger with `item` `variants.N`: base 0 → tip all; the served
  round's `candidates[].built_from` alike. On the CAPO leg's home: every `capo_mutate`-built arm names its call.
- On the `crossed` legs: every recombination spec of every reply is an arm or a refused arm naming it.
- **No call id reaches a request**: on every leg's tip home, the `llm_call` lines whose request text holds any
  `call_id` of the same ledger: 0. A hit would move a reuse key per run while the judge's canon masks it as `<id>`.
- `test_step_homes.py` green, the step's counts printed per home.

**Keys.** L: MOVES, one step (name each row). P: MOVES (`ServedArm`, `ReplyItem`, the two `ValidationReason` values).
B: potter, capo, capo-pobb (`extends: capo`), gepa and levi move, each named; commit the regenerated keys; another
moving is a stop. T: run `--digests` at base and after the keys are regenerated; each expected unmoved; one that
moves: name the hashed value, and for `treatment:potter` say a banked L4 outer cell of a potter seat is asked again,
paid.
`--against`:
- Traces UNMOVED on every leg except, expected and named: the `crossed` legs (`CROSSED_HOSTS`) and any leg where a
  recombination spec fails its test (a refused arm is added, so `position.idx` and `total` move after it, and L2's
  request reads its failure); the `renamed-rows` and `l4-renamed-rows` legs' lineage where a hosted spec fires
  (`Variation.node` now names the renamed L2 row).
- Derived round files, `served.json` and `dashboard.json` MOVED on every leg (`built_from`, expected and named).

## Link 4 [B]. The R10 residue in files this chain owns

**The decision.**
- `L1Generate.lever_refusals` (Symptom 13): a wire name taken by two or more fields is one refusal, naming the fields.
- `optimizer_manifest.py::_llm` (Symptom 14) goes: `PipelineSchema.declared_llm_nodes`, a property returning its
  declared llm nodes in declaration order, which `llm_node_names` reads; `_effort_floors` and `_select` read it.
  Never `llm_nodes`: `optimizer_contract.py::llm_nodes` and `SelectedOptimizer.llm_nodes` hold that name.
- `RoundWalk.walked` returns a named tuple (`seeds`, `proposers`, `seated`), read by name in `RoundWalk.steps` and
  both `runner/round.py` reads; `ReviewReading.check_ids` and its writer in potter's `l1.py` go (Symptom 15).

**Proofs.** `git grep -cE "is NodeKind.LLM" -- promptpotter/application` 4 → 3; `git grep -cE "walked\[[0-9]\]" --
promptpotter` 1 → 0; `git grep -c "check_ids" -- promptpotter` 2 → 0. A scratch probe of `lever_refusals` on a rename
naming one wire for two fields: base 2 refusals → tip 1.

**Keys.** L: unmoved (no filed shape). P: unmoved unless `ReviewReading` is served: name it. B: potter moves (named);
another moving is a stop. `--against`: traces UNMOVED, except a leg whose rename names one wire twice (its refusal
text moves: name it).

## Stop-if (each: stop that link on the green prefix, named)

- A request or a decision moves on any leg, except the movers each link's `--against` names.
- A `call_id` appears in any request text (link 3's probe).
- A link needs a callable, a flag or a second door passed into the cache, the bench or a member.
- `CapoInit`'s draw by index picks other texts than the draw by value.
- A step imports a live model or reads a shape through one; a step's walk on a committed home refuses a line, or
  rewrites nothing over every home.
- `test_step_homes` goes red on `_start_as_asked` or `_stood_at_cut` (r18e has not landed whole: the WAITS-ON lied).
- A fingerprint or digest moves that § Keys does not name.

## Lander's checks

1. `git diff --stat <BASE> arc/r10f` names only § File set; the holdout's diff is empty.
2. **Seen rendered** (`webapp/CLAUDE.md`: a display field is not done until seen; a cloud chain cannot): the private
   screenshot harness on the potter offline home (the shown variant names its arm; the panel beside the citation; a
   refused recombination shows its failure) and on the CAPO home (a node's calls picked one at a time, each naming its
   arm).
3. `docs/specs/code-debt-cleanup.md` § R10: delete the four rows; § Nits: the `NodeKind.LLM` line re-worded to its
   standing target (4 → 3, the three member and row reads standing) and closed, the `walked[N]` and `check_ids` lines
   deleted; file the R29 row under § Symptoms' Elsewhere.
   - DONE needs both the report's word that no other row stands AND the coordinator's call on the heading's probe
     (`Proposer` subclasses, 7 / 4 before and after, no zero target; the ledger's rule 6).
   - Otherwise R10 stays PARTLY, naming what stands.
4. The key moves, named to the operator before the landing: the landing key twice with its two steps, the served
   contract twice, each behaviour key (h10f's `estimator` move included), any digest, and the paid re-ask of link 2.
5. Re-chain both steps' `from` across r16g's two; `land-data --dry-run` on the desk home: print each step's counts
   (an `llm_call` line with no id is dropped there, counted).

## Report (`report.md` on `out/r10f-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` or `NOT RUN: <why>`: [base sha; WAITS-ON; h10f's key move] [census, eight
classes, counts at base] [each re-test at base] [link 1: probe (a), (b)] [link 2: CAPO blocks per round, base → tip;
`dashboard.json` bytes; the step's counts] [link 3: the potter, CAPO and crossed counts; the request probe; the step's
counts] [link 4: the three greps; the refusal probe] [§ R10 at base: rows beyond these four, or none] [the heading's
probe before → after] [`--against`: per leg, trace and derived] [landing key old → new, per link] [`SERVED_CONTRACT`
old → new, per link] [each behaviour key old → new] [`--digests` base and tip] [the tip's diff]. Then per link the
commit and +added/−deleted under `promptpotter/`, `webapp/` and in test code; `test_lines`, `test_facts` before →
after; decided in-run.
Appendices: **CHANGELOG lines** (a user's view: "a candidate now records which optimizer reply it came from: the
generated-candidates view names the candidate each variant became, and every optimizer call names the candidates it
made"; "a crossover the optimizer asked for but could not build now shows as a refused candidate saying why, instead
of vanishing"; "a round's call log keeps every call of a node, so an optimizer calling once per candidate shows each
call"; "a malformed optimizer reply is no longer kept for reuse: asking again asks the model again"; "an L4 run whose
inner optimizer called a node more than once in a round asks its outer model again once, at the usual price, instead
of reusing the stored answer"; "a plugin member's `ask`, `ask_each` and `answer` now return the reply with the call
that made it (`.said` is the text or the parsed reply), and `child` takes `built_from`"; and that runs stored before
do not say which reply their candidates came from); **For the operator** (the key moves; the CAPO `dashboard.json`
sizes; the paid re-ask); **Rows closed** (the four bold titles; the Nits closed; the R10 rows that stand, or "none but
the probe"); **Rows to file** (each cut, with its root; the R29 row above); **Symptoms** (`file:line`, symptom,
suspected root).

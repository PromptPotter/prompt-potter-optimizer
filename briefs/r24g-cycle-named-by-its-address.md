# r24g: one address is the only key: a cycle is named on the wire by its served address, a read by its route filled, and the browser holds both and splits neither

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), clause "one wire model per subject". **The root sentence:** a cycle
has one wire spelling, its served hierarchy address (`domain/cycle_paths.py::Subject.address`); every cycle read and
cycle command takes it; the browser's name for a cycle is that string and its key for a read is the row's route,
filled. No surface splits an address, joins one, or keeps a second key beside it.

**Rows it dissolves** (§ R24): **A dataset-cells read holds its own address** (link 1) · **the `lib/ids.ts` parsers**
(under "A derivation the browser runs…"; links 1 to 4) · **A listed campaign's Delete is typed nullable** (link 5).
**Rows staying, each with its reason:** **The browser says what each read stands on**: proven not closable here
(§ The `subject:` row); chain **r24l**, after r24k; this chain deletes only its address-grammar part (`storeOf`).
**A read row names no log it folds** and **A `Validated` hands its body what it located**: r24k (§ What r24g
leaves). The terminal's and the MCP door's rows: r24i. Every other: its own tag.

**Five links. L moves once (link 2, one step). `SERVED_CONTRACT` moves at links 1, 2, 3, 4, 5.** Model: Opus. Chain id
`r24g`. Push only `wip/r24g`, `arc/r24g`, `out/r24g-report`. No paid call, no xdist, no WSL gate, no new dependency.
**BASE:** `origin/release/next` at your claim, after a fresh fetch (`git checkout -B arc/r24g <BASE>`; continue from
`origin/wip/r24g` if it exists). Every def and count below was read at `798e16de1` (h1, i2, cmp1, p1, cmp0 landed;
E1 and B2 not): the def is the cite, a count a hint. The triple's and the browser's counts print the same at
`origin/wip/b2` `6cd7fb168`, which carries e1's commits. **Recount at your base.**
**ORDER (the lead, fixed):** e1, b2 → **r24g** → r24k → r24i. Never beside an L4-path chain (§ Overlap). Link 1 is a
landable green prefix; link 2 carries the only key; 3 needs both; 4 and 5 are built after 1 if 2 stops.

**FILE SET** (any other file is a cut):
- `promptpotter/domain/`: `cycle_paths.py::Subject.{below, descend, command_fields}` and one def joining the
  terminal's two flags; `command_payloads.py::{CycleAddressed, CyclePayload, DESCEND_TAIL}`; `read_inputs.py`
  (`CycleDashboardInput`, `CycleExportInput`, `HierarchyInput`, `DatasetCellsInput`); `hierarchy.py`
  (`HierarchyCampaign.delete`, `LensFork.press`, the cycle's and the candidate's facts: link 4's `subject` and a part
  census (d) proves missing).
- `promptpotter/application/`: `read_params.py` (`_CycleRead`, `_LeafServed`, the nine cycle routes,
  `HierarchyParams`, `DatasetCellsParams`, `EvidenceParams`, `ForkPreviewParams`, `_addressed`);
  `views/measurement_log.py::{cells_scope, _artifact_scope_store}`; `cycle_addressing.py::{ActiveSessionResponse,
  followed_cycle}`; `cycle_reads.py::{CycleFrame, _batch}`; `commands/dispatcher.py::{addressed, _at_leaf, _filed_on,
  _on_cycle}`; every act reading a cycle payload's two ids (`commands/{cycle_acts, launching}.py`, `bench/{fork,
  resume, line, held_out, export}.py`; census (a) names each); `hierarchy_listing.py`, `hierarchy_subtree.py` (their
  entry builders alone); `host_surface.py`,
  `embedded_run.py` (their cycle spelling alone); `maintenance/steps.py` (one step).
- `promptpotter/presentation/`: `cli/main.py` (`ACTIVE_CAMPAIGN`, `ACTIVE_CYCLE`, `_addressed`),
  `cli/commands/{reads, measure, launch, writes}.py` (the address join alone); `api/deps.py` (one docstring).
  `scripts/build_ts_types.py::_emit_cycle_path_grammar`.
- `webapp/`: `lib/ids.ts` (deleted); `lib/address.ts`, `lib/read-cache.ts::readName`, `lib/api/{reads, commands}.ts`,
  `lib/state/{workspace.tsx, view-state.ts, lineage.tsx, poll.tsx, ingest-flow.tsx}`, `lib/hooks/*`,
  `lib/derivations/{hierarchy, lineage-candidates, time-ray}.ts`, `lib/CLAUDE.md`, and each component the census
  greps name (40 files import `lib/ids`); `components/shell/sidebar/CampaignMenu.tsx`. Generated files by their script.
- Tests and judge files: house rules 4 and 5 alone. Docs: `docs/developer/stable-api.md` §§ 5, 6, 7b,
  `docs/operations/persistence-and-state.md`; `/potter-run`'s skill text (`--inside`) is the lander's.

## House rules
`common.md` and `RUNNER.md` bind you; where this brief differs, this brief wins.
1. **No new test function, no designed red, no lander file.** Proof is the legs, the probes, printed throwaways,
   `gate.py --changed` per link and, at the tip and at base, `gate.py --against <BASE>` and `offline_run.py --digests`.
2. A link is one commit naming `r24g link N`; push `wip/r24g` after every commit that compiles. Generated files and
   `complexity_ledger.py::BASELINE` you regenerate by their scripts. **Where the landed tree contradicts a decision
   below, stop on the green prefix and name the def; never redesign it.**
3. **Never opened:** `application/inner/` (it holds no triple: `git grep -c "descend\|command_fields\|Subject.below"
   <BASE> -- promptpotter/application/inner` prints nothing; if it prints, stop), `application/served_dashboard.py`,
   `infrastructure/store/io.py`, `application/jobs/*`, `routers/{reads, commands}.py`, `lib/api/client.ts` (r24l's).
4. **The judge files call what you rename** (`scripts/offline_run.py`, `scripts/offline_world.py`,
   `tests/journeys/served_leg.py`; at `798e16de1` they hold `campaign_id=` 19 / 2 / 2 and `cycle_id=` 17 / 1 / 2 times,
   `descend` in `served_leg.py` 2). The lead allows this much: you change **the address keys of a constructor of a
   cycle read or cycle command, or of the dict or hop one is built from, and nothing else**, one hunk per call, each
   named in the commit body (file, def, before → after), with one import where the address needs it. A campaign's own
   `campaign_id=` and a `CycleHop`'s stay. Never an assertion, a scenario, a `Leg` row, `scripts/gatehouse/`,
   `scripts/gate.py`. Four kinds of call no `campaign_id=` grep finds are yours too: a payload splatted from
   `offline_run.py::_run_hop(…).model_dump()`; that file's asked dicts (`asked = {…}`, `addressed={…}`, `at = {…}`);
   `offline_world.py::served_reads`' dict; `served_leg.py`'s `model_copy(update={… "campaign_id": …})` on a
   `DatasetCellsParams`. A call that cannot be re-pointed so stops the link.
5. Tests that build a cycle read or command by the triple are re-pointed the same way, a named rewire each: the files
   `git grep -lE "cycle_id=|descend=" <BASE> -- tests/world.py tests/edges` prints (20 at `798e16de1`).

**NOT LANDED:** `git grep -c "descend" origin/release/next -- promptpotter/domain/command_payloads.py` (3) and
`git grep -c "pathOfAddress" origin/release/next -- webapp/lib/ids.ts` (1) each print a count.
**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| h1 landed (the envelope, the refusal's kind) | `git grep -c "class ReadEnvelope" <BASE> -- promptpotter/application/read_params.py`; `git grep -c "FAILURE_KINDS" <BASE> -- promptpotter/domain/refusal.py` | 1; 1 |
| E1 landed (checked at your BASE on `release/next`, after e1 and b2 both land; never at a `wip/` tip, where `origin/wip/b2` prints nothing) | `git grep -c "class PartText" <BASE> -- promptpotter/domain/evaluator.py` | 1 (nothing at `798e16de1`) |
| B2 landed | the lead names its commit; `git merge-base --is-ancestor <B2> <BASE> && echo ok` | ok |
| r24k has not landed (the order; run `\|` as `|` in this table) | `git grep -cE "def folds\b\|class FoldedLogs" <BASE> -- promptpotter` | nothing |
| no L4-path chain is open (§ Overlap) | the dispatcher's check, said in your claim | e2, lv1, l4w, cmp2, C2: none open |
| the triple stands | `git grep -c "descend" <BASE> -- promptpotter/domain/command_payloads.py promptpotter/application/read_params.py promptpotter/domain/read_inputs.py` | 3, 9, 5 |
| its three holders on `Subject` | `git grep -cE "command_fields\|Subject\.below\|CycleAddressed" <BASE> -- promptpotter` | 8 files (`dispatcher.py` 3, `read_params.py` 3, `cli/main.py` 6) |
| the browser names subjects | `git grep -c "subject: " <BASE> -- webapp/lib/api/reads.ts`; `git grep -c "storeOf" <BASE> -- webapp/lib/api/reads.ts` | 26; 3 |
| one committed home holds cycle commands | `"cycle_id"` lines per `tests/edges/step_homes/*/projects/*/.workspace/commands.jsonl` | `437e5045d3700d5a` 14 of 30 lines; the other three logs none |
| the keys, recorded | `landing_key.json`'s `key`; `SERVED_CONTRACT`; the ledger's `p_served`, `p_reads`, `p_command` | as printed (`c057f951200d6232`, `c009b60e7da50df3` at `798e16de1`; E1 and B2 move both) |

**Counts this chain must leave as they are** (r24k's and r24i's guards): in `read_params.py`, `route=` 40,
`Validated(` 6, `framing="hashed"` 2; `RESOURCE_PREFIX` in `host_surface.py` 5; `terminal_only=` in `cli/main.py` 11.

## Symptoms at BASE (read before link 1)
1. `Subject`'s docstring names three encodings of one cycle: the hierarchy address (`parse_address` / `address`), the
   triple `campaign_id` + `cycle_id` + `?descend=` (`below` / `descend` / `command_fields`) and the evidence subject
   (`parse` / `key`). The server serves the first on every entry; nine cycle routes and every `CyclePayload` take the
   second; so the browser cuts the served address apart and joins it back (`ids.ts`, `commands.ts`, `reads.ts`).
2. `read_params.py::_CycleRead` rebuilds a path by `Subject.below`, while the two `/hierarchy/{address:path}` rows take
   `address`: two doors into one subject. `HierarchyParams.descend` is "the chain above `campaign`", the reverse
   sense. `DatasetCellsParams` carries its own optional triple beside `scope`. `CycleAddressed.descend` is
   `exclude=True` because "a recorded tail addresses it twice"; `dispatcher.py::addressed` writes the triple back.
4. The server hands the browser hops to join: `cycle_addressing.py::ActiveSessionResponse.hop` (`workspace.tsx`,
   `useRegistry.ts`, `Stage.tsx`), a launch's filed `hop` (`command_effects.py::LaunchedJob`; `useLaunch.ts`,
   `useIngestFlow.ts`), a tail frame's `cycle_id` (`useCycleEvents.ts` compares a cut-out id). `ids.ts::PathHop` is a
   browser type kept against the server's ("it must survive a server rename").
5. The browser's read key is `kind␟url` (`reads.ts::read`), and `read-cache.ts::readName` cuts the kind back out;
   `keep` keys are spelled from path parts a second time (`dashboard␟<path>`, `cells␟…`, `subtree␟<address>`).
6. `reads.ts::storeOf` spells the feed's `store:` + hops grammar (`cycle_reads.py::_STORE`) from a split path. For a
   root cycle it prints `store:`, the bare prefix every store matches; it narrows only an inner run's dashboard and
   round, which without it are re-asked on any store's move and answered 304 by their stamp.
7. `pinSubject` builds the evidence subject's grammar from a split address, "byte-exact with the served
   `SubjectReading.key`". `CampaignMenu.tsx` guards a null `delete` the listing never serves.

## Decided
1. **Two things are called an address.** A **cycle's** is `Subject.address`, the wire field `address` on every cycle
   row. A **read's** is its row's route, filled, then its query. Python prints the second in r24i, with its parser
   (`read_at`) and the one def of a route's slots: nothing at this chain's tip would read it. Here the browser's
   `readUrl` prints it. One form binds both: each slot percent-encoded whole, the query sorted by name, a list
   repeated in the order given. Python's printing is `ReadParams.read_address` (the lead, 12-23): `address` stays
   the cycle's word, since a row's wire field `address` would shadow a parent's property of that name.
2. **The triple is the address cut at its first `::` and first `~`**: it leaves reads, commands, records and the
   browser. The terminal keeps `--campaign` / `--cycle` as a person's way to type one, joined by one def on `Subject`.
3. **Unify-check (each a fold, none a new concept):**
   - no served `store` field: `storeOf`'s two readers follow `store:` until r24l (Symptom 6; the cost is a 304);
   - no `CycleEntryFacts.campaign`, `.cycle_id` or `owner` where `_HierarchyNode.parent`, the entry's `label` or a walk
     of `parent` to its null already holds the part; census (d) proves each before a field is added;
   - no second campaign type: `delete` is served by both builders, never null (link 5);
   - `ActiveSessionResponse.hop` becomes `address` and a tail frame serves its stream's `address`: served words, filed
     nowhere. A launch's `hop` is filed and stays (§ What r24g leaves);
   - a GET row's `id` is its address and a `keep` the same address less the query it varies by, both from `readUrl`;
     a `POST` row's is its address then its body. `nested-pipelines`, `earlier-steps`, `health` (no one row) keep theirs;
   - **kept, not folded:** the evidence subject stays a key, served (link 4). Asking evidence at the address is
     unproven: `parse_address` reads no mask, and `SubjectReading.address` is the point resolved, not the pin.
4. **The browser validates no address:** the server's read refuses a stale one (`BadRequestError`, `reportAddressGone`).

## The `subject:` row cannot close before r24k (proof, read at `798e16de1`)
- The server learns what a read stands on from the request alone: `routers/reads.py::_endpoint` reads
  `FEED_SUBJECT_HEADER` and answers `feed_versions_said(…, named)`. No row states it: `read_params.py` holds 40
  `route=`, 6 `Validated(`, 2 `framing="hashed"` and nothing named `folds`; 30 once-answering rows declare nothing.
- So a link here would add one "stands on" fact per row: r24k's `folds(caller) -> FoldedLogs` under another name.
  The three subjects (`store:`, `account`, `machine`) are `store_version`, `account_version` and `machine_version`,
  which r24k's link 1 turns into the `FoldedLogs` a row names. Landed here, r24k rewrites it on every row.
- With no mapping at all (answer every version, re-ask every mounted read a frame is ahead of), each of the 30 rows
  with no validator pays a full body per frame until r24k gives it one.
- **Follow-up chain `r24l`: a read's answer says what it folded and a frame names it; the browser names no
  subject.** WAITS-ON r24k (`class FoldedLogs`). Never beside r24i (`read_params.py`) nor h1d (`cycle_reads.py`);
  either order with each. **Its file set:** `cycle_reads.py::{FEED_SUBJECT_HEADER, FeedFrame.subject, feed_versions,
  feed_versions_said, feed_moves_said}`; `read_params.py::{ReadEnvelope, ReadParams.enveloped}`;
  `routers/reads.py::_endpoint`; `routers/commands.py` (the versions read before and after an act); `main.py` (the
  header's import and `allow_headers` line); `build_ts_types.py::_emit_read_routes`; `webapp/lib/api/{client.ts
  (jgetIfNoneMatch's subject, versionsSaid), reads.ts (the 26 subject: lines, four constants, each loader's
  parameter), commands.ts (acked)}`, `lib/read-cache.ts` (`ReadDescriptor.subject`, `followed`, `moved`, `reached`),
  `lib/__tests__/feed-order.test.ts`, `lib/hooks/__tests__/useLaunch.test.ts`, `lib/CLAUDE.md`; `stable-api.md`'s
  feed rows; the generated contract. Its re-test is the ledger row's own.

## Census (no commit; its output opens the report)
(a) Every holder of the triple, placed in a link's Owns or named out; in `webapp`, every importer of `lib/ids`:
`git grep -n "descend\|CycleAddressed\|command_fields\|Subject.below\|payload.cycle_id" -- promptpotter`.
(b) What a recorded command holds of its address and who reads it back: `CommandPayload.act_digest`, the commands
book, `CommandRecord.subject` (`Subject.key`, whose `;in=` names the chain), over every record of the guard's 14.
(c) Every door's spelling of a cycle (the CLI's flags, the host tools, `embedded_run.py`) and each doc naming a route.
(d) Link 3's table: for each part, the served field that holds it today, read at `<BASE>` in `domain/hierarchy.py`.
(e) Whether the API's router and the box's proxy (`deploy-linux/`) pass `%3A%3A` and `~` in a path slot unchanged.

## Link 1: a cycle read takes the address
**Owns.** `_CycleRead`, `_LeafServed` and the nine cycle routes; `HierarchyParams`; `DatasetCellsParams` with the four
input models; `measurement_log.py::{cells_scope, _artifact_scope_store}`; the CLI's and the host's read spelling;
`reads.ts::{cyclePathUrl, cellsRead, exportUrl}`, `useCycleEvents.ts`'s URL; the docs' routes; the read hunks of 4, 5.
**Change.** `_CycleRead` holds `address` (a cycle's; a round or candidate tail is refused as input) and
`path = Subject.parse_address(address).path`. Routes read `/cycles/{address}/dashboard`, `/events:subscribe`,
`/export`, `/file`, `/files`, `/fork-preview`, `/rounds/{round_num}`, `/rounds/{round_num}/audit`. `HierarchyParams`
takes the address it lists under; `DatasetCellsParams`' three ids become one optional `address` (a campaign's or a
cycle's, as `scope` asks; a `scope` its address cannot answer is refused as input). `descend` leaves every read.
**Probes.** `git grep -c "descend" -- promptpotter/application/read_params.py promptpotter/domain/read_inputs.py` →
nothing; `campaign_id` in `read_params.py` falls from 28 to the campaign-addressed rows, each named;
`git grep -c "cyclePathUrl\|encodeDescend" -- webapp/lib/api/reads.ts` → nothing.
**Proof.** Every leg green through the re-pointed constructors; `--against <BASE>` `UNMOVED` bar a read's echoed keys
(`asked`, `addressed`), each first moved entry named.
**Stop-if.** Census (e) finds a hop that rewrites the slot: name it. A read resolves a campaign *prefix* by
`campaign_id`: keep that on the address's campaign part (`resolve_subject`); if it changes what a prefix names, stop.

## Link 2: a cycle command takes the address
**Owns.** `CycleAddressed`, `CyclePayload`, `DESCEND_TAIL`; `Subject.{below, descend, command_fields}` (deleted, or cut
to the terminal's join); the four `dispatcher.py` defs and its inner-press refusal; `LensFork.press` and each
`…Payload(**dict(hop))`; every act of the file set; the step; `commands.ts::cycleAddress`, its 12 callers; 4's, 5's hunks.
**Change.** A cycle command's body is `{address, …}`; `addressed` resolves it and files the resolved address; an act
reads the resolved subject, never two ids. Served actions are unchanged.
**The step** (one, pure, at the tail of `steps.py::STEPS`; its from-key is the tail's to-key at `<BASE>`): each
recorded cycle command's two ids become the address of the cycle they name, read off the record's own `subject`; the
triple, the address, the subject key and the digest's recipe are its own literals. It recomputes `act_digest` (the
lead): where the old payload yields the filed digest, the new payload's replaces it, so a retry of a press made before
the landing is answered (`command_log.py::keyed`); where it does not, the digest is kept and the record named.
**Probes.** `git grep -c "descend" -- promptpotter/domain/command_payloads.py` → nothing. `git grep -c
"command_fields" -- promptpotter` → nothing. `git grep -c "cycleAddress(" -- webapp` → nothing.
**Proof.** Every leg's presses land. `land-data --dry-run` over each committed step home translates every recorded
cycle command, refuses none and prints digests recomputed and kept. A throwaway: for each recomputed record, today's
`act_digest` over the translated payload equals the step's.
**Stop-if.** A record whose `subject` names no chain; a recomputed digest unlike today's; L moving at another link.

## Link 3: the browser holds the address
**Owns.** `lib/ids.ts` (deleted); `lib/address.ts` (its hash chain parser), `lib/state/*`, `lib/hooks/*`,
`lib/derivations/*` and the components census (a) names; `reads.ts::{read, storeOf}` and every `id` / `keep`;
`read-cache.ts::readName`; Decided 3's served words and their builders.
**The parts** (each row proven by census (d) before an edit):

| Part the browser cuts out | Sites (`<name>(` outside `ids.ts`, at `798e16de1`) | Read instead |
|---|---|---|
| a cycle's own id, shown | `pathLeaf(` 7 | the entry's `label` |
| the frame's cycle, checked | `useCycleEvents.ts` | `CycleFrame.address`, stamped where `_batch` builds it |
| the run to follow, joined from a hop | `workspace.tsx`, `useRegistry.ts`, `Stage.tsx` | `ActiveSessionResponse.address` |
| a cycle's campaign address | `campaignAddressOf(` 4 | the entry's `parent` |
| the top-level campaign an address files under | `ownerOfAddress(` 4 | the walk of `parent` to its null |
| the path, joined and cut | `encodeCyclePath(` 35, `pathOfAddress(` 16, `pathRoot(` 10, `decodeCyclePath(` 5, `cycleAddressOf(` 3 | the address held |
| the store's feed subject | `storeOf(` 3 | `STORES` (Decided 3) |

**Change.** `CyclePath` leaves the webapp: what is viewed is the served address and served parts; the hash and view
memory store it as served. A read's `id` is its address (a `POST` row's, then its body); `readName` reads the
descriptor's kind; `readUrl` sorts its query. `validIdComponent` stays only for the browser's own non-cycle hash parts.
**Probes.** `git ls-files webapp/lib/ids.ts` 1 → 0. `git grep -l "CyclePath" -- webapp ':!*.generated.*'` 39 files →
none. `git grep -c "storeOf" -- webapp` → nothing. `git grep -c "subject: " -- webapp/lib/api/reads.ts` 26 → 26 (r24l).
**Stop-if.** A part needs a field on more than two models: stop that part, report it. A hash form that is not the
address is reported, never given a second parser. A walk of `parent` meets an entry not held: then one `owner` field.
**Shots owed:** the sidebar tree (a campaign, a cycle, an inner run), both forests, the masthead, dashboard, files and
round view at depth 1 and inside an inner run, the measurement log per scope, a deep-hash reload, Back and Forward.

## Link 4: a pin's evidence subject is served
**Owns.** `reads.ts::{subjectKey, pinSubject}`, `useLeaderEvidence.ts`, `useConnector.ts`; `hierarchy.py`'s cycle and
candidate facts and their builders; `build_ts_types.py::_emit_cycle_path_grammar`.
**Change.** A cycle and a candidate entry serve `subject` (`Subject.key`, unmasked); a campaign line's pin reads its
`live_cycle`'s. `pinSubject` joins the served key with `;lens=` and `;samples=`, and cuts nothing.
**Probes.** `git grep -c "subjectKey" -- webapp` → nothing. `git grep -c "CYCLE_PATH_UNIT_SEP\|CYCLE_PATH_HOP_SEP" --
webapp ':!*.generated.*'` → nothing (then delete what `_emit_cycle_path_grammar` orphans).
**Stop-if.** The served key and the browser's differ for any pin on a leg (compare over one leg's tree before
deleting): report the pin; the server's is right by definition, but say what moved.
**Shots owed:** Leader with a cycle pin, a candidate pin and a campaign-line pin, with and without a lens.

## Link 5: a listed campaign's Delete is served, never null (last)
**Owns.** `hierarchy.py::HierarchyCampaign.delete`, its two builders (census finds them; the planner did not),
`CampaignMenu.tsx`. **Probes.** `git grep -c "delete: DeleteAct | null" -- webapp/lib/api/types.generated.ts` 1 → nothing.
**Stop-if.** The subtree's builder cannot say the act: name what it lacks; then two types over one base.

## What moves
- **L moves once, at link 2,** with its step. **T, B and `--digests` hold.** **P** moves at links 1, 2, 3, 4, 5, each
  named before → after. **Every leg `UNMOVED`** under `--against <BASE>`; derived files move at links 1, 2 and 3 alone
  (a read's echoed keys; a recorded command's address, which `potter/served-presses` dumps whole; a dumped tail
  frame's `address`), each first moved entry named. A move anywhere else stops the link.
- **No banked L4 seat is voided:** no member, manifest, toolkit or scoring file is opened; print that at your tip.
- **Webapp lines deleted, measured at `798e16de1`: 123 in whole defs** (`ids.ts` 81; `commands.ts::cycleAddress` 14;
  `reads.ts`: `CycleKind` and `cyclePathUrl` 15, `subjectKey` 9, `storeOf` 4), and the `lib/ids` import in 40 files.
  Rewritten, not deleted: the 87 `<name>(` sites of link 3's table, `cycleAddress(`'s 12 callers. No net is claimed.

## What r24g leaves (each a row under § R24, named with its chain; the lander files it)
- **A `Validated` hands its body what it located** (`evidence/read.py::{evidence_version, subject_evidence, _Located,
  _at}`, `EvidenceParams.validated`: a subject is located twice a read). Root R24, chain **r24k**: its `folds` build
  closes over what the validator located. Off the address root, so cut from here (the lead, 12-23).
- **Row to file: a launch's filed `hop` is joined by the browser** (`command_effects.py::LaunchedJob.hop`;
  `useLaunch.ts`, `useIngestFlow.ts`). Serving its address moves L with a step. Root R24, chain **r24l**.
- **Row to file: the evidence subject is a second served spelling of a cycle** (`Subject.key`, `EvidenceParams`,
  `reads.ts::pinSubject`). Asked at the address it needs a mask the address grammar lacks. Root R24, chain **r24l**.

## Overlap: never beside (the file each shares, by its branch's diff or its brief)
- **e1** (`git diff --name-only origin/release/next...origin/wip/e1`, at `934dee419`, against this FILE SET):
  `application/{read_params, cycle_reads, hierarchy_listing}.py`, `bench/{export, fork, held_out, line, resume}.py`,
  `maintenance/steps.py`, `views/measurement_log.py`, `domain/{cycle_paths, hierarchy,
  read_inputs}.py`, `cli/{main.py, commands/measure.py}`, `scripts/offline_run.py`, `tests/journeys/served_leg.py`,
  `tests/edges/{test_fork, test_measurement_archive, test_mint}.py`, both docs, `components/candidates/
  {ApplyScenarioPanel, CandidatesPane, CandidatesToolbar}.tsx`, `files/RoundFileView.tsx`,
  `shell/masthead/RunMasthead.tsx`, `lib/api/reads.ts`, `lib/hooks/useLeaderEvidence.ts`, `lib/state/{view-state.ts,
  workspace.tsx}`. Build over its text; `lib/address.ts` keeps the part it put in the hash.
- **b2** (`origin/wip/b2` `6cd7fb168` carries e1's commits; the same files): its own since their fork are
  `maintenance/steps.py`, `cli/main.py`, `tests/edges/test_measurement_archive.py`; its brief adds
  `commands/launching.py` and `scripts/offline_world.py`.
- **e2, lv1:** `maintenance/steps.py`. **l4w** (from its brief; **recount at dispatch**): `steps.py`,
  `scripts/offline_run.py`, `tests/edges/{factories, test_mint}.py`. **cmp2** (from its brief, which is being
  redesigned; **recount at dispatch**): `application/{read_params, cycle_reads, cycle_addressing, host_surface,
  embedded_run}.py`, `hierarchy_{listing, subtree}.py`, `commands/{dispatcher, launching}.py`, `bench/{fork, line}.py`,
  `views/measurement_log.py`, `domain/{command_payloads, read_inputs}.py`, `cli/{main.py, commands/launch.py}`,
  `lib/api/reads.ts`, `steps.py`, both docs.
- Each ships a step: `steps.py`'s tail is one lane. **C2** (`host_surface.py`): never beside. **h1b** (running)
  shares one file, `cli/commands/reads.py` (its `cmd_deploy_wait`, your `cmd_read`), and no def.

## For the lead
- **Ruled (12-23):** the printing is `read_address`; the query is sorted by name (r24i's Decided 1 says both); the
  two spellings of § What r24g leaves are accepted; the `Validated` row is r24k's.
- **G2 (decided, reversible).** `storeOf`'s readers follow `store:` until r24l. **G3.** r24l's id, sentence and file
  set (above), now with two more rows. **G4.** r24k's file set still reads "as r24g's link 5 left them": its brief
  needs that line and the row's link written in.

## Lander's checks (on the desk; never the runner's)
1. Every "Shots owed", 390×844 first; a deep link pasted from before the landing still opens. The skill's `--inside`.
2. `stable-api.md` calls the cycle routes and the stream URL permanent: this chain moves them, and a recorded
   command's body (the operator's yes to both, given). Name it beside the CHANGELOG line.
3. Link 2's step: `land-data --dry-run` on the desk home before the restart, its kept digests read; the box's command
   book goes only in its confirmed step (decisions § 0011). House rule 4's hunks, read against "address keys only".
   Ledger: strike the three rows in; re-tag the `subject:` row to r24l; file § What r24g leaves' two rows.

## Report (`report.md`, pushed to `out/r24g-report`)
As `common.md` says, and: the census; the step's dry-run counts; link 4's comparison; the keys
per link; the deleted lines re-measured at your tip. Appendices: **Judge hunks**; **Served parts added** (field, owner,
reader); **CHANGELOG lines** (the cycle routes and a cycle command's body take `address`; `?descend=` is gone);
**BASELINE rows moved**; **Symptoms** (owed even if empty).

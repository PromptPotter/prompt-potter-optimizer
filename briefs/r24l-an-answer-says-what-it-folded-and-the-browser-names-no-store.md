# r24l: a read's answer says what it folded and a frame names it; the browser names no store

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), "One wire model per subject". **The root sentence:** what a read
stands on is said once, by its row (`folds`); its answer carries those names at their versions, a feed frame carries the
same name, and the browser compares the two. No request, descriptor or constant of the browser spells a feed subject.

**Rows it dissolves** (§ R24): **The browser says what each read stands on** (links 1, 2) · **A launch's filed `hop` is
joined by the browser** (link 3; closed by a served field on a reading no log files, so with no step).
**Row out, with its reason:** **The evidence subject is a second served spelling of a cycle**: `Subject.key` is also the
filed `CommandRecord.subject`, so closing it moves L with a step, and the address grammar has no mask for `;lens=` and
`;samples=`. It gets its own chain, **r24m** (§ For the lead 3).
**Touched, § R06:** **The account feed never re-asks an exhibit's reads** loses its last half (Symptom 4): report its
re-test. **A follower reads with the host's whole `Stores`** stays: link 1 rebuilds `exhibit_stores` no less often than now.

**Three links. No landing key, no step, no record.** `SERVED_CONTRACT` moves at links 1 and 3. Model: Opus. Chain id
`r24l`. Push only `wip/r24l`, `arc/r24l`, `out/r24l-report`. No paid call, no xdist, no WSL gate, no new dependency.
**BASE:** the sha your stub names, else `origin/release/next` at your claim. Defs and counts below were read at
`4477109ec` (`origin/wip/r24g`, its links 1 to 3); `reads.ts` was recounted at its link 4, `9b45c5beb`. **r24k was not built when this was written: its types are known here
by its brief alone.** The def is the cite, a count a hint. Recount at your base.
**NOT LANDED:** `git grep -c "FEED_SUBJECT_HEADER" origin/release/next -- promptpotter/main.py` prints 2.

**FILE SET** (any other file is a cut, but the generated files the gate writes):
- **Link 1:** `promptpotter/application/hierarchy_listing.py::{FoldedLogs, store_version, account_version}` and one def
  beside them (a store's feed name); `application/jobs/machine_status.py::machine_version`; `application/cycle_reads.py::{
  FEED_SUBJECT_HEADER, _STORE, _EXHIBIT, FeedFrame, _Owned.stores_found, _Owned.counted, feed_versions,
  feed_versions_said, feed_moves_said}`; `application/read_params.py::{ReadEnvelope, ReadParams.enveloped}` and the
  `folds` of any row guard 3 or 4 finds lacking; each other def that constructs a `FoldedLogs` (census a);
  `presentation/api/routers/reads.py::{_framed, _endpoint}`; `tests/edges/test_exhibit.py` (three calls, no assertion).
- **Link 2:** `webapp/lib/api/client.ts::{jget, jpost, jgetIfNoneMatch, Conditional}`; `lib/api/reads.ts` (the `subject:`
  lines, `STORES`, `MACHINE`, `STORES_AND_ACCOUNT`, `ACCOUNT`'s comment, `read`, each loader); `lib/read-cache.ts::{ReadLoad,
  ReadDescriptor.subject, Slot.stood, followed, said, fly, moved, owes, readThrough}`; `lib/CLAUDE.md` § Reads and failure;
  `scripts/build_ts_types.py` (the header constant; `VALIDATED_READS`' arm of `_emit_read_answers`);
  `promptpotter/main.py` (the import and its `allow_headers` entry); `cycle_reads.py::FEED_SUBJECT_HEADER` (deleted).
- **Link 3:** `application/command_reading.py::{LaunchStanding, read_command}`; `webapp/lib/hooks/{useLaunch,
  useIngestFlow}.ts`; `webapp/lib/state/ingest-flow.tsx`.

## House rules
`common.md` binds you, then `wave-6.md`; where this brief differs, it wins.
1. **No new test function, no designed red, no lander file, no step.** Proof is the probes, printed throwaways,
   `gate.py --changed` per link and, at base and tip, `gate.py --against <BASE>` and `offline_run.py --digests`.
2. **No judge file:** `scripts/{offline_run, offline_world, leg_store, gate}.py`, `scripts/gatehouse/*`, `tests/journeys/*`.
   None names the feed or its headers (`git grep -l "FEED_\|feed_versions" <BASE> -- scripts tests/journeys` prints
   `build_ts_types.py` alone).
3. **Never opened:** `infrastructure/store/io.py`, `routers/commands.py` (it calls `feed_versions` whole and reads no
   subject), `application/inner/`, `domain/command_effects.py` (filed: opening it moves L).
4. **`feed-order.test.ts`, `useLaunch.test.ts` and `read-cache.test.ts` pass unedited.** One that does not is a stop: it
   holds that a write is answered where its reads stand.
5. A link is one commit naming `r24l link N`; push `wip/r24l` after each.

**WAITS-ON, each by the def it needs** (run `\|` as `|`; a false one stops the links it names):

| Guard | Links | Check at `<BASE>` | Must print |
|---|---|---|---|
| 1. r24k links 1 to 3: `FoldedLogs`, `folds`, `enveloped` reading it | 1, 2 | `git grep -cE "class FoldedLogs\|def folds" <BASE> -- promptpotter` | `hierarchy_listing.py` 1; `read_params.py` 1 or more |
| 2. r24g link 3: `reads.ts::read` keyed by its address, `storeOf` gone | 2, 3 | `git grep -c "storeOf\|CyclePath" <BASE> -- webapp/lib ':!*.generated.*'` | nothing |
| 3. a `hashed` row also says what it folds | 1 | for each `framing="hashed"` row: is `folds` declared? | yes; else link 1 declares it (Decided 3) |
| 4. every once-answering row is framed by its envelope, the `async def answer` ones too (five at `4477109ec`) | 1 | read `_endpoint`: which rows still answer through `answered` | none; else link 1 frames them |
| 5. the browser's hand-kept names; r24g link 4 (`pinnedRead`, `servedSubject`) beside them | 2 | `git grep -cE "subject: \[?(\.\.\.)?(STORES\|ACCOUNT\|MACHINE)" <BASE> -- webapp/lib/api/reads.ts`; `git grep -c "subjectKey" <BASE> -- webapp` | 27; nothing |
| 6. the prefix ask | 1 | `git grep -c "named" <BASE> -- promptpotter/application/cycle_reads.py` | a count |
| 7. the keys, recorded | all | `landing_key.json`'s `key`; `SERVED_CONTRACT`; `behaviour_keys.json` | as printed |

**No wait:** r24i. It adds `read_address`, `read_at` and rows; it touches neither `ReadEnvelope` nor `enveloped`. Whichever
lands second gives r24i's new rows their name (Decided 1 makes an unnamed one fail). Also none: r24g's link 5.
**One order, not a wait:** h1d's links 3 and 4 rewrite `feed_versions`, `_Owned` and the three version defs. Never open
at once; this chain first (§ For the lead 1).

## Symptoms at BASE
1. What a read stands on is written twice: by its row, for its validator, and by `reads.ts`, 27 times. The two are
   compared by nobody, so a missing or wrong `subject:` is a pane that stands still and says nothing.
2. The request carries the browser's prefixes in `X-Feed-Subject` and the server echoes the versions they match, so the
   answer says what the browser asked about, never what the body read.
3. A prefix over-asks: `store:` matches every inner tree, so one inner run's append re-asks reads of the outer store.
4. A follower on an inner run of the exhibit gets no frame for it: `feed_versions` stamps the exhibit's own store
   (`store:exhibit`) and never walks the inner trees under it.
5. `VALIDATED_READS` tells the browser which answers carry an `ETag`, which the answer itself says by carrying one.
6. `client.ts::jget` has no caller. `jpost` drops the versions its answer says.
7. `useLaunch.ts` finds a started job in `standings`, its `hop` in `launches` by `job_id`, and `ingest-flow.tsx` joins
   that hop into an address.

## Decided
1. **`FoldedLogs` gains one field, `subjects`: the feed names of what it folds.** No default: a `FoldedLogs` built without
   one fails. The three version defs say theirs (`account`, `machine`, a store's); a join of two holds both. The store's
   comes from one def beside `store_version`: `store:` and the hops above it, `store:exhibit` for the store that reaches
   one campaign and sits under none. `feed_versions` keys its map by that field, so each name is spelled once.
   A row that folds one campaign of a store names the store: the feed's grain is a store, and stays so.
2. **The answer's names are the row's, at versions taken before the row folds.** `enveloped` reads `feed_versions` whole,
   then calls `folds`, then keeps the versions of the folded `subjects`: `ReadEnvelope.stood`, sent as
   `X-Feed-Versions` on a 200 and a 304. **Never the other order:** a write between a fold and its version is stamped as
   read, and no frame ever re-asks it. Every once-answering row's answer carries the header, `{}` where it folds
   nothing a frame names.
3. **`hashed` is said beside `folds`, never instead of it.** `coupon` is body-hashed and is moved by every ledger; with
   `hashed` alone its answer could name nothing and the pane would stand still. `hashed` means that something besides
   the named logs moves it too.
4. **`folds` names the logs whose writes move the answer.** A campaign's config is read from a ledger but moved only by a
   filed edit, so it names `account`, as the browser does today. The 27 lines are the starting declaration.
5. **The browser's rule, one def in `read-cache.ts`, read by `moved`, `owes` and a landing flight's `owed`:** an answer
   that stood on nothing known (`stood` null: never answered, or refused before it ever was) is behind every frame; one that
   said its versions is behind a frame it names and is older than; a subject it did not name never moves it. Unknown is
   not none: a missing header is null, never `{}`. So a read that reads once and was refused is asked again at a frame,
   where today it stands refused until the pane is opened again.
6. **A subject that first appears needs no rule:** an inner tree is minted by a write to the store above it, which the
   answer named, and `_Owned.trees` already relies on that. Link 1's proof holds it.
7. **What a pane stands on is the server's; whether it follows is the pane's.** The existing `final` says that and names no
   store. It keeps today's behaviour for: a filed round (as now); evidence with no measured cycle attached (`live`, now
   `final`); and the seven that read once: `cycle-file`, `cycle-files`, `cycle-round-audit`, `answer`, the two storage
   reads, `cycle-fork-preview`. The composed loads (`nested-pipelines`, `earlier-steps`) and `/health` answer `stood: {}`.
   **`pinnedRead` is composed of parts that move:** it stands on each part's subjects, the older version where two parts
   name one, and on nothing known where a part was refused. `readThrough` hands it the part's `stood`; its `final` stays.
   `stepsRead`'s `before === null` condition goes: a page is read through, never mounted.
8. **`feed_versions` loses `named`.** Every caller reads it whole; `feed_versions_said` goes and `feed_moves_said`'s
   spelling is shared. The exhibit is walked as the caller's own stores are, so Symptom 4 closes here. The walk stays in
   the one campaign: `cycle_hops` lists what the store reaches, and `inner_tree` hands `reaches` down. An inner store of
   the exhibit is named under `store:exhibit`, so it can never equal one of the caller's own.
9. **One loader in `client.ts`:** `jgetIfNoneMatch` takes an optional body and `jpost` and `jget` go. An answer's `ETag` is
   kept where it carries one, so `VALIDATED_READS` and its emitter go. `/health` keeps its `validator: null`. If a row
   without a validator can answer an `ETag` (a proxy's), `VALIDATED_READS` stays: say so and go on.
10. **`ACCOUNT` stays, as `useCommand`'s scope for an account-level command** (11 importers). It is no feed name after
   link 2 and its comment says so.
11. **The frame's wire shape does not move:** `subject` and `version`. Its description loses the grammar: an opaque name
   that an answer's versions are keyed by.
12. **`LaunchStanding.address`: the served address of the cycle the job STARTed on, null until it did.** It is built where
   the reading is. An inner run refuses `start-run` and `fork-cycle`, so their hop is a root cycle's; census (d) names each
   launching kind that acts on an inner run, whose address stands under the run the command was filed on.
   `CommandReading` is filed nowhere; the key hashes a command's payload and kept answer (`build_specs.py::command_models`).
   `LaunchedJob.hop` stays filed and stays Python's (`host_surface.py`): moving that one would move L.

## Census (no commit; its output opens the report)
(a) Every def that builds a `FoldedLogs`, and the stores it is built from. (b) **The table below, one line per read row,**
with the row's `folds`, the `subjects` it will name, and each difference with its reason. (c) Every row still answered
outside the envelope. (d) Every reader of `launches`, `standings` and a launch's `hop`; every launching kind that acts on
an inner run.

What the browser names at `4477109ec` (S = every store, A = account, M = machine), and what it does at the tip:

| Reads | Base | Tip |
|---|---|---|
| `active-session` `activity` `origins` `hierarchy` `hierarchy-subtree` `cycle-dashboard` | S, A | follows |
| `command` | S, A, M | follows |
| `quota-status` `coupon` `dataset-cells` | S | follows |
| `cycle-round` | S, `final` once filed | the same |
| `evidence` | S, only with a measured cycle attached | follows, `final` where none is attached |
| `hierarchy-steps` | S, the head page only | follows |
| `me` `bulletins` `user-settings` `api-tokens` `draft` `datasets` `campaign-pipeline` `archive-datasets` `library` `config-map` `draft-start-preview` | A | follows |
| `backend-health` `machine-status` | M | follows |
| `cycle-file` `cycle-files` `cycle-round-audit` `answer` `campaign-storage` `workspace-storage` `cycle-fork-preview` | once | once (`final`) |
| `optimizers` `backends` `dataset-pipeline` | once | follows what its row names; `{}` for an install file |
| a cycle's own entry (`entryRead`) | S, A, `final` | the same |
| `pinned` (composed) | S, `final` where every pin is a cycle | follows its parts; `final` the same |

An outer store's reads name S today and will name the stores their row folded, alone.

## Link 1: an answer says what it folded
**Owns.** Link 1's file set. **Change.** Decided 1 to 4, 8, 11. The server stops reading `X-Feed-Subject`; the constant stays
until link 2, whose client still imports it.
**Probes.** `git grep -cE "feed_versions_said|startswith\(named\)" -- promptpotter` → nothing.
`git grep -c "FEED_SUBJECT_HEADER" -- promptpotter/presentation` 2 → nothing.
**Proof.** Printed throwaways through a `TestClient`, base and tip, over the `potter/resumed` leg's home and one home with an
inner tree:
(i) for each read the browser can name, asked as its descriptor asks: the versions said at base and at tip; every name
missing at the tip is a line of census (b).
(ii) each write of the feed's list (a ledger append, an inner append, a first inner tree, a command, a draft, a definition
edited, a producer killed): the reads a frame would re-ask, base and tip. The tip leaves out none whose body moved.
(iii) a write made between the versions and the fold, and one between the fold and the build: the next frame is ahead of
the answer in both.
(iv) every name an answer says is one the feed frames, the exhibit's inner store too.
(v) one ask's time per row, base and tip, on the largest home a leg leaves: `feed_versions` is now whole on every ask.
**Where guard 4 is false,** `enveloped` becomes the one async def that awaits an `async def answer`: versions, `folds`, body,
in that order for every row, and `answered` keeps only the streams.
**Stop-if.** (ii) leaves out a read whose body moved: name the row and the log. (iv) finds a name never framed, or a
follower is framed any store outside the exhibit's campaign. A row can name its logs only after its build: name it.

## Link 2: the browser compares, and names nothing
**Owns.** Link 2's file set. **Change.** Decided 5, 7, 9, 10. `ReadLoad` loses its third parameter.
**Probes.** Guard 5's first command 27 → nothing. (The ledger row's own re-test, `git grep -c "subject: "`, prints 31 at
`9b45c5beb` and can no longer reach nothing: four of those lines are a pin's evidence subject. Say so in the ledger hunk.)
`git grep -nE "\"store:|\"machine\"|FEED_SUBJECT_HEADER|VALIDATED_READS" -- webapp/lib/api webapp/lib/read-cache.ts
':!*.generated.*'` → nothing. `git grep -cE "X-Feed-Subject|FEED_SUBJECT_HEADER" -- promptpotter scripts webapp` → nothing.
`git grep -cE "function (jget|jpost)\b" -- webapp/lib/api/client.ts` 2 → nothing.
**Proof.** House rule 4's three files green, unedited. A printed throwaway over `read-cache.ts` with the fake stream, one line
each: a frame for a named subject re-asks; one for an unnamed subject does not; a read refused before it ever answered is
re-asked at any frame; a frame that came during a first flight re-asks only if that answer names it and stood behind;
a `final` read is re-asked by none; `reached` resolves once no flight stands behind the ack.
**Stop-if.** A press now waits on a flight that has nothing to do with its write for longer than that flight's own answer.
**Shots owed:** none by design. The lander opens the dashboard, Leader, Account and a check-in on a live run once.

## Link 3: a started launch is answered at its address (last)
**Owns.** Link 3's file set. **Change.** Decided 12. `useLaunch` reads `address` off `standings`; `FollowedLaunch.started`
and `onMint` carry it; `ingest-flow.tsx` joins nothing. `LaunchStanding.started` stays (`cli/commands/launch.py` reads it).
**Probes.** `git grep -c "hopAddress" -- webapp/lib/state/ingest-flow.tsx` 2 → nothing. `git grep -c "launches" --
webapp/lib/hooks/useLaunch.ts` 3 → 2, the ack's own. `landing_key.json`'s `key` equal.
**Proof.** For each leg that launches: the served `address` equals the address the listing serves for that cycle.
**Stop-if.** The landing key moves: drop the link, and its row leaves with r24m. A job STARTs with no cycle and the pane
needs to tell that from waiting: name the kind.

## What moves
- **L, T, B, the estimator and `--digests` hold; no step.** `build_specs.py::landing_key_table` hashes kinds, members,
  command payloads and kept answers, tables, reports and panels: neither a read's envelope nor `CommandReading` is one.
- **P (`SERVED_CONTRACT`)** moves at link 1 (`FeedFrame.subject`'s description alone) and link 3 (one field). Link 2 moves
  generated TypeScript; print the contract. A tab of the old bundle still works: its header is ignored, and it compares by
  prefix against exact names.
- **Every leg `UNMOVED`** under `--against <BASE>`; a dumped command reading gains `address` at link 3, its first moved entry
  named. **No banked L4 seat is voided:** no member, manifest, toolkit or scoring file is opened. Print that.
- **Behaviour:** an inner run's append re-asks only the reads that folded it. A follower's page on the exhibit's inner run
  moves. A refused read that never answered is re-asked at any frame, not only at one the browser had listed.

## For the lead
1. **Do not spend a slot on r24l alone.** Recommended: run it and h1d's links 3 and 4 as one chain on r24k's tip, in this
   order: r24l 1, r24l 2, r24l 3, h1d 3, h1d 4. Both rewrite `FoldedLogs`, the three version defs, `_Owned` and
   `feed_versions`, and could never be open at once. h1d 4 then listens to a feed that has no prefixes. Neither h1d nor r24i
   can absorb r24l by its own brief: both close `webapp/lib`, and r24i touches no def of it. Run apart, h1d 3 and 4 wait
   on `git grep -c "FEED_SUBJECT_HEADER" <BASE> -- promptpotter` printing nothing.
2. **Two lines for r24k while it is open; they shrink link 1.** (a) Its Decided 4 lets a row be `hashed` *instead of* `folds`;
   it must be *beside*. (b) Its link 3 makes five rows with `async def answer` framed, and `enveloped` awaits nothing. If
   both land there, guards 3 and 4 pass and link 1 opens no row.
3. **Row to re-file, chain r24m, WAITS-ON r24g landed:** the evidence subject's second spelling. Files: `domain/cycle_paths.py`
   (`parse`, `key`), `domain/command_events.py`, `commands/dispatcher.py::_filed_on`, `EvidenceParams`,
   `CampaignPipelineParams.at`, `cli/commands/measure.py`, `reads.ts::{servedSubject, pinSubject}`, one step.
4. **Contested:** link 3, which is not about what a read folds: it is here because it is one unfiled field, and r24g left its
   row out believing it moves L. Then, each reversible in one line: the seven `final` reads (following them live is more honest and re-lists a
   directory tree at each frame); versions read whole on every ask (the price of Decided 2's order; throwaway v prints it).

## Lander's checks
Regenerate the generated files on the merged tree. Ledger: strike the two rows in; re-tag the evidence row to r24m. On a
live run: Account's spend moves, a Start's page moves onto its campaign, an inner run's page moves.

## Report
As `common.md` says, and: census (b) whole; each throwaway at base and tip; the keys per link; `--against <BASE>` per leg.
**CHANGELOG:** a page re-asks only what a write moved; a launch's reading names the address of the cycle it started.
**Symptoms** (owed even if empty): `useRemoteModel.ts` joins a held cell's hop into an address (`hopAddress`).

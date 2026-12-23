# h1: a surface reads a value at its address, answered as one envelope

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), "One wire model per subject; a surface words nothing". **The root sentence:** a
read is one `ReadParams` row; its answer is one envelope the row's layer decides (the body or "unchanged" against the validator
the caller holds, and a refusal whose kind is its code's); the row names the logs it folds (`stands_on`), and what follows it
waits on their writes. A door frames; none decides, and none asks on a clock.

**Rows it dissolves,** all new, never filed (texts in § Report): **a read's answer is decided in its HTTP router** (link 1) ·
**a refusal's kind is its HTTP status, spelled in the browser** (link 2) · **a change is found by a stat walk on a clock, never
announced** (link 3). **Rows out, each to a named chain:** § What h1 leaves.

**Three links, no key, no wire move.** Model: Opus. Chain id `h1`. Push only `wip/h1`, `arc/h1`, `out/h1-report`. No paid call,
no xdist, no WSL gate.
**BASE:** `df33c3038`, the head of `origin/land/b1` (where this brief or `common.md` says `origin/release/next`, read
`df33c3038`). Start with `git checkout -B arc/h1 df33c3038`. Every def, line and count below was read there; the planner ran
nothing but `git grep` and `git show`, and trialled no link. **Cite defs, and recount at your base.**

**FILE SET** (any other file is a cut):
- `promptpotter/application/`: `read_params.py` (`Validated`, `ReadParams`, `CommandParams`, `CycleEventsParams`, `FeedParams`;
  a row's `validated` only where link 1 names it); `cycle_reads.py` (`_signed_ticks`, `cycle_event_frames`, `_still_reads`,
  `feed_frames`, `feed_versions`, `_Owned`, `_offered_definitions`, `SERVING_PROCESS`, the two tick constants);
  `host_surface.py::HostSession._task_result` (its wait set alone); `hierarchy_listing.py` (`store_version`, `account_version`);
  `jobs/machine_status.py::machine_version`.
- `promptpotter/domain/refusal.py` (a code's kind); `promptpotter/presentation/api/routers/reads.py`;
  `presentation/mcp/server.py::_rpc_code`; `promptpotter/infrastructure/CLAUDE.md` (line 8's probe).
- `scripts/build_ts_types.py` (`_emit_read_answers`, one new table) and what it writes; `scripts/complexity_ledger.py` (one row,
  its counter, `BASELINE`).
- `webapp/lib/api/client.ts` (`FailureKind`, `failureKind`), `webapp/lib/test-utils/in-workspace.ts` (`anonymous`),
  `webapp/lib/CLAUDE.md` (two sentences).
- `tests/edges/test_bearer_tokens.py` (line 80's monkeypatch, re-pointed; no assertion).

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function.** The proof is the probes, the printed throwaways, `gate.py --changed` per link, and at the tip
   `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` and the doc lines of § Report ride your report.
4. **You open no judge file and no step:** `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`, `application/maintenance/steps.py`. They call your defs, so
   these hold as they are: `ReadParams.answered(caller)` and `embedded_run.py::answer_read` answer **the body**
   (`offline_run.py::served_answer`, `tailed_answer`; `served_leg.py`); `CycleEventsParams.answer` answers an async generator
   of the same frames; a route's 200 body is its model's JSON (`offline_world.py::served_reads` takes `.json()`);
   `ReadParams.route` and `.host` keep their meaning. A link that needs one changed stops, named.
5. **No wire move:** no route, served model, frame, header name or request header moves, and **no row docstring or field
   description is edited** (`SERVED_CONTRACT` hashes the OpenAPI document that carries them); a sentence this chain makes
   stale there goes to Symptoms.
6. **Never opened:** `infrastructure/store/io.py` (the runner, `scoring/turns.py` and the spend book wait on `rung_until`),
   `infrastructure/store/stores.py`, `store/dataset_access.py`, `infrastructure/run_state.py`, `domain/command_kinds.py`,
   `application/evidence/read.py` (B2's and E1's), `docs/developer/stable-api.md` (B2's).
7. **Entry-point parity:** the envelope, the kind and `stands_on` are defs of `domain/` and `application/`; no door gains a rule.
8. `--against <BASE>` builds the base's legs itself; base reads run in `git worktree add <scratch> <BASE>`, removed at the end.
9. The co-author line names the model you run as. A link is one commit naming `h1 link N`; push `wip/h1` after every commit.

**NOT LANDED:** `git grep -c "_FEED_TICK_S" origin/release/next -- promptpotter/application/cycle_reads.py` prints 2, and
`git grep -c "client_has_etag" origin/release/next -- promptpotter` prints `routers/reads.py` 3.

**WAITS-ON B1** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| the evaluator | `git cat-file -e <BASE>:promptpotter/domain/evaluator.py && echo ok` | ok |
| one row per read | `git grep -c "route=" <BASE> -- promptpotter/application/read_params.py` | 40, as `ReadKind` has members |
| the router decides | `git grep -cE "client_has_etag\|def _conditional\|def _hashed\|def _weak" <BASE> -- promptpotter/presentation` | `routers/reads.py` 6 |
| six input stamps | `git grep -c "Validated(" <BASE> -- promptpotter/application/read_params.py` | 6 |
| the status ladder | `git grep -c "e\.status" <BASE> -- webapp/lib/api/client.ts` | 6 |
| two clocks | `git grep -cE "_FEED_TICK_S\|_TAIL_POLL_INTERVAL_S" <BASE> -- 'promptpotter/*.py' tests` | `cycle_reads.py` 4, `test_bearer_tokens.py` 1 |
| this door already waits on writes | `git grep -c "rung_until" <BASE> -- promptpotter/application/host_surface.py` | 2 |
| the judge names none of it | `git grep -cE "X-Feed\|FEED_\|ETag\|_FEED_TICK\|_TAIL_POLL" <BASE> -- scripts/offline_run.py scripts/offline_world.py tests/journeys` | nothing |
| no key names a file of the set | `git grep -cE "read_params\|cycle_reads\|hierarchy_listing\|machine_status\|refusal" <BASE> -- promptpotter/assets/behaviour_keys.json` | nothing |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key` | `901942347350d8e2`; as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms at BASE
1. `routers/reads.py::{_conditional, _hashed, client_has_etag, _weak}` decide "unchanged" for HTTP alone: they hash the stamp,
   compare the tag the caller holds and skip the build. `Validated.version` is reachable through no other door, so a host's call
   pays a full body every time. `_framed` branches on what the row is, three ways.
2. `client.ts::failureKind` reads a refusal's kind off the HTTP status, six literals, though the `code` it already holds says the
   same (`shared/errors.py::FILED_STATUS`). The MCP door's `Refusal` carries no status, so a reader there has no kind, and
   `mcp/server.py::_rpc_code` reads `http_status` for the same fact.
3. `cycle_reads.py`: `feed_frames` re-reads every subject's stats each `_FEED_TICK_S` (2 s) and `cycle_event_frames` its ledger
   each `_TAIL_POLL_INTERVAL_S` (0.5 s), through `_signed_ticks`. `infrastructure/CLAUDE.md` line 8 says "woken by that write,
   never a clock"; its probe's regex matches neither name, so it passes with both standing.
4. `host_surface.py::_task_result` waits on writes already (`rung_until` over the command log, the box log and each launched
   cycle's ledger): the logs the `command` read folds, spelled at one door, beside the row.
5. No row says what it stands on; 26 `subject:` lines in `webapp/lib/api/reads.ts` do, sent up as `X-Feed-Subject`, and
   `routers/reads.py::_endpoint` answers their versions. Recorded; its wire is r24g's.
6. `host_surface.py::{RESOURCE_PREFIX, resource_uri, _read_resource}` hand-wire one row to `promptpotter://hierarchy/{address}`
   beside its tool; the other once-answering reads have no address at that door. Recorded; m1's.

## Decided
1. **The address grammar: one, the row's route, filled.** `<path>[?<query>]`: `ReadParams.route` with each slot filled, then each
   field the route does not fill, a list repeated. REST serves it under `/api/v1`, the browser builds it (`reads.ts::readUrl`),
   and the MCP spelling is `promptpotter://` + the address less its leading `/`, which today's one resource already is. Its one
   parser, `read_at(address)` beside `PARAMS_FOR_READ`, lands with **m1**, after r24g has moved the eight cycle routes: built
   here it would mint a URI template for each of their six once-answering GETs, which r24g then renames. h1 adds no spelling and no parser.
2. **The envelope: `read_params.py::Answered`,** a frozen dataclass: `body` (the row's answer, or `None` for "unchanged") and
   `validator` (the one string a caller holds; `None` where the row declares no stamp). `ReadParams.enveloped(caller, held)`
   decides it: a row with an input stamp answers "unchanged" before its build; a `hashed` row after it. `answered(caller)` stays,
   the unconditional body. **REST** frames `validator` as `ETag`, `held` as `If-None-Match` and "unchanged" as 304, HTTP's own
   words for the three, and every tag stays the string it is today. **The tool, the verb, the embedded door and the resource**
   ask unconditionally and take the body. How a host's page sends `held` is h2's; no field for it lands here.
3. **The feed versions a read stood on stay out of the envelope, in the route,** untouched: the browser names them by prefix
   (`X-Feed-Subject`), a prefix catches a store that appears later, and their successor is the frame naming the read, a wire
   move (r24g). `stands_on` is paths, never those strings.
4. **A refusal's kind is its code's.** `domain/refusal.py` holds the closed set (`transient`, `throttled`, `auth`, `gone`,
   `denied`, `invalid`, `refused`) and the one map from a filed code's status group to it: `failureKind`'s ladder, moved.
   `Refusal` gains no field (it is filed in `CommandAckRecord.refusal`; a field would move the landing key). The generator emits
   the table by code; the browser and the MCP door read it.
5. **`stands_on(self, caller) -> tuple[Path, ...]`: the logs a row folds.** Declared only where something reads it here: the
   two streams (their wait) and `command` (`_task_result`'s wait set, moved onto the row). A row that declares none is counted,
   and the count only falls. A once-answering row's validator as the stamp of its `stands_on` is **r24k**'s.
6. **A stream waits on its writes.** One timer stays: the signed caller's check (`Caller.still_signed`), which ends a stream on
   an expiry no write marks. It reads no version.
7. **The feed keeps its pace as a floor, armed by a write** (the lead may reverse this before dispatch, § For the lead 1): after
   a send it sends again no sooner than base's two seconds, and only if a write rang. An idle account wakes nothing; a busy run
   moves the page no faster than base, so no read is asked more often than today. The tail has no floor: its frames are one
   per record on either side.

## Probes (`df33c3038` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -cE "client_has_etag\|def _conditional\|def _hashed\|def _weak" -- promptpotter/presentation` | `reads.py` 6 | nothing |
| `git grep -c "hashlib" -- promptpotter/presentation/api/routers/reads.py` | 3 | nothing |
| `git grep -c "e\.status" -- webapp/lib/api/client.ts` | 6 | nothing |
| `git grep -c "http_status" -- promptpotter/presentation/mcp/server.py` | 2 | nothing |
| `git grep -cE "_FEED_TICK_S\|_TAIL_POLL_INTERVAL_S" -- 'promptpotter/*.py' tests` | 4, 1 | nothing |
| `git grep -c "rung_until" -- promptpotter/application/cycle_reads.py` | nothing | 1 or more |
| `complexity_ledger.py`'s new row, read rows naming no `stands_on` | 40 | 37 |
| `SERVED_CONTRACT`, `landing_key.json`'s `key`, `assets/behaviour_keys.json`, `--digests` | as at base | **equal** |

## Link 1: the row's layer decides the envelope; a route frames it
**Owns.** `read_params.py::{Validated, ReadParams.validates, .validated, .answered}`; `routers/reads.py::{_weak,
client_has_etag, _model_json, _conditional, _hashed, _framed, _framed_route}`; `cycle_reads.py::SERVING_PROCESS`'s two readers;
`build_ts_types.py::_emit_read_answers` (it reads `framing == "hashed" or validates()`).
**Change.** Decision 2. The stamp's hash (the process name, then `Validated.version`), the body's hash and the weak comparison
move into `enveloped`, computed as today. `_framed` keeps three framings (a stream, a file, an envelope) and no decision. One def
says whether a row has a validator; the generator and the mount read it. `_endpoint`'s feed-versions pair stays (decision 3).
**Proof.** A printed throwaway over the `potter/resumed` leg's home, at base and at the tip, through a `TestClient`: for each
GET row the leg can ask, the status, `ETag` and body bytes of a first ask, then of a second with `If-None-Match`. Line-equal.
**Stop-if.** A tag, a status or a body differs; a row's 304 now runs its build (count builds with a spy, both sides).

## Link 2: a refusal's kind is its code's
**Owns.** `domain/refusal.py`; `build_ts_types.py` (one emitted table, `FAILURE_KINDS`, each served and retired code to its
kind, and the kind's type); `webapp/lib/api/client.ts::{FailureKind, failureKind}`; `mcp/server.py::_rpc_code`;
`webapp/lib/test-utils/in-workspace.ts::anonymous` (it answers a bare 401, which no door of this server does: it answers the
envelope, `code` `sign_in_required`); `webapp/lib/CLAUDE.md`.
**Change.** Decision 4. `failureKind` reads `FAILURE_KINDS[e.code]`; `FailureKind` is the generated type. An answer carrying no
code is no answer of this server (`toApiError` tells them apart by `error_id`): it is `transient`. `_rpc_code` reads the kind
(`throttled`, then `transient`, else the caller's). `ApiError.status` stays, shown, never branched on.
**Proof.** A printed throwaway: every code of `FILED_STATUS` through the old ladder (by its status) and the new table: equal,
none missing. `npm test` and the typecheck green.
**Stop-if.** A code whose kind by table differs from its kind by status. A status answered without an envelope (census: the
box's proxy in `deploy-linux/`, `main.py`'s static mount, every `new Response(` and `status:` fixture under `webapp`) that a
reader must not take as `transient` (a 401, a 404 a pane ends on): stop the link, name the answer and its reader. A second
fixture file to re-point is named in the commit; a third stops the link.

## Link 3: a stream names the logs it folds and waits on their writes (last)
**Census first, printed, no commit.** (a) Every part of `store_version`, `account_version`, `machine_version`,
`_offered_definitions`, `entries_version` and the exhibit's version, each mapped to the path whose write moves it. Read at base,
not run: `Stores.stamps` and `stamp_of` are writers' stamp files; `definition_version` is file stats of a definition a hand may
edit; `machine_version` holds `admission_closed` and `capacity`; `run_state.py::producer_stamps` says "a producer's death
unlinks nothing" and "a pass that dies writes nothing", though a death now files its END on the box log; `entries_version`
holds the reader's kinds, which a grant moves. (b) Line 8's three rules, on each path: its writer opens and closes it per call;
the wait's own read writes nothing in a listened directory (`_batch` runs `served_dashboard`: does a fold checkpoint land
beside the ledger?); one local filesystem. (c) `_still_reads`, which the tail asks each tick: the write that turns it.
**Owns.** `cycle_reads.py::{_signed_ticks, cycle_event_frames, _still_reads, feed_frames, _TAIL_POLL_INTERVAL_S,
_FEED_TICK_S}`; `hierarchy_listing.py::{store_version, account_version}`, `machine_status.py::machine_version`,
`cycle_reads.py::_offered_definitions`, each naming once the paths it stamps (its version reads their stamps from that one
list; a path it reaches only through a file you may not open is named from the object it already holds);
`read_params.py::{ReadParams, CommandParams, CycleEventsParams, FeedParams}`; `host_surface.py::_task_result`;
`infrastructure/CLAUDE.md` line 8; `complexity_ledger.py`; `tests/edges/test_bearer_tokens.py:80`.
**Change.** Decisions 5 to 7. `CycleEventsParams.stands_on` is its cycle's ledger, the landing it reads and what turns
`_still_reads`; `FeedParams`' is every path the census names, **read afresh at each wake** (a store that appears joins it);
`CommandParams`' is what `_task_result` builds today, which then reads the row's. Each stream is `rung_until(<its next batch, or
None>, *stands_on)` raced against the signed check, as `io.py::handed_unless` races a stop. The frames are the ones served
today. The probe on line 8 becomes `_(SETTLE|ACTING|CLAIM|LOCK)_POLL_S|HELD_POLL_S|_FEED_TICK_S|_TAIL_POLL_INTERVAL_S` over
`promptpotter/*.py`, `== 0` (4 at base); the signed check's period and the feed's floor take names it does not match.
`complexity_ledger.py` gains one row, the read rows declaring no `stands_on` (40 at base, 37 after), beside `p_command`.
`host_surface.py::_answers_once` is not touched: a row is a stream by its `frame`, never by declaring `stands_on`.
**Proof.** The resumed-tail leg's `read.json` UNMOVED (the judge takes the tail's frames under a wait bound). A printed
throwaway on a scratch home, base and tip: one append to a cycle's ledger, one command filed, one draft saved, one definition
file edited by hand, one producer killed, one store appearing: for each, the feed's frames (subject, in order) and the seconds
from the write to the frame. Then a busy leg's run beside an open feed: frames per second per subject, both sides.
**Stop-if.** (1) A version part no heard write moves: name the def. Where it turns at a known instant (an expiry, a beat's
edge), that instant is the wait's deadline beside the signed check, never a period; where it has none, stop on the green
prefix (links 1 and 2 land) and report it. (2) A wait wakes itself (census b), or a path needs a file of house rule 6 edited.
(3) Any subject frames more often at the tip than at base. (4) A token revoked, logged out or expired holds its stream longer
than base (`test_bearer_tokens.py`'s "kept its stream past its tick" is the fact). (5) `rung_until` refuses a subject (a
directory not made yet, a mount): name it.

## What moves
- **No trace, request, bill, decision, derived file or served read, on any leg:** every leg `UNMOVED` under `--against <BASE>`.
- **L, T, P, B, `SERVED_CONTRACT`, the estimator and `--digests` hold.** No recorded model, route, served model, frame or
  description moves. HTTP's statuses, headers and bodies are byte-equal (link 1's throwaway).
- **Moves, by command:** `types.generated.ts` gains `FAILURE_KINDS` and loses nothing; a feed frame arrives at its write where
  it waited up to two seconds, and a tail frame where it waited up to half a second; `BASELINE` gains a row.
- **No banked L4 seat is voided.** A seat is voided by a moved decision or request on a straight-draw leg, un-run code in a
  member or toolkit file, a manifest knob, a prompt or call setting, the root cycle id, a part's closure id, or the `WORLD`
  label. The first is held by the legs. For the rest: no file under `application/{optimizers, scoring, runner, bench, inner}/`,
  `assets/optimizers/` or `domain/l4/` is opened, and none of them imports a file of this set
  (`git grep -nE "read_params|host_surface|cycle_reads|hierarchy_listing|machine_status|domain\.refusal" <BASE> --
  promptpotter/application/{optimizers,scoring,runner,bench,inner} promptpotter/domain/l4` prints nothing; print it at your
  tip too). The lander prints each seat's instrument equal.

## Stop-if (every link)
- A leg reads other than `UNMOVED`; `SERVED_CONTRACT`, the landing key, `behaviour_keys.json` or a `--digests` line differs.
- A change needs a file of house rules 4 or 6, or a served model, edited.
- `ReadParams.answered` or `answer_read` would answer anything but the body, or `CycleEventsParams.answer` other than its frames.

**Never a stop:** a `BASELINE` raise with its reason; a generated file; a row that cannot declare `stands_on` (it is counted).

## What h1 leaves, by chain
- **r24g, widened, after h1** (it re-points the three judge files and ships a step, so it runs in the holdout lane, never
  beside the L4 path):
  1. the feed frame names the read's address: `FeedFrame.subject`, `X-Feed-Subject`, `X-Feed-Versions` on a read,
     `feed_versions_said`, `routers/reads.py::_endpoint`'s pair, the 26 `subject:` lines, `ACCOUNT` / `STORES` / `MACHINE`,
     `storeOf`, `jgetIfNoneMatch`'s `subject` and `read-cache.ts`'s prefix match go; what a read stood on joins the envelope;
  2. a command's ack names the logs its handler appended (`routers/commands.py::{_stood, _stamped}`, `feed_moves_said`);
  3. a cycle's four grammars become its address: its own brief (routes to `/cycles/{address}/…`, `?descend=`, the recorded
     commands' step, `lib/ids.ts`, `pinSubject`), all six links, its link 5 and the `Validated` row included;
  4. `active-session` takes and serves an address, so no resolver is added to `cycle_addressing.py`;
  5. `reads.ts::readUrl` and the cache id read the one address.
- **m1** (a resource is a row at its address; WAITS-ON r24g): `read_params.py` (`read_at`, `ReadParams.address`, one def of a
  route's slots, read by `deps.py::read_input` and `build_ts_types.py::_emit_read_queries`), `host_surface.py`'s resource defs,
  `mcp/server.py`'s three resource handlers; `resources/subscribe` over `stands_on` only once the SDK is shown to carry it.
- **r24k** (a once-answering row's validator is the stamp of the logs it folds; WAITS-ON h1's census and r24g): the six
  `validated` defs and the two `hashed` rows in `read_params.py`, `hierarchy_listing.py`'s version defs, `evidence/read.py`.
- **h2** (the page a host draws; WAITS-ON h1, m1 and a real host's run): how a page sends `held` and reads `validator`; the
  feed as one once-answering read for a door with no stream. **w1:** the views enum, served.
- **r24i:** a row each for `trail`, `ab` and the archive inventory (each needs a `ReadKind` member and a renderer, in files
  that are not yours), and the generic read verb.

## Overlap: who shares what
- **r19e** (running): `cycle_reads.py`, its `export_cycle` alone; yours are the stream and feed defs. One file.
- **i2** (running): no file of yours. It regenerates `complexity_ledger.py::BASELINE`; your row's def is one hunk the lander
  merges by hand.
- **B2** (follows): `read_params.py`, its lens refusal in the subtree row and none of your defs. One file.
- **E1** (follows): `hierarchy_listing.py`, its `elects_on` lines; yours are `store_version` and `account_version`. One file.
- **E2, lv1, p1, r16h:** none. **C2** and **r24g** edit `host_surface.py` and `read_params.py`: they dispatch after h1 lands.

## For the lead
Decided here on the root rule: REST keeps HTTP's validators (the judge reads a route's body as its model); the resource door
and the evidence row wait for m1 and r24g. One ruling to confirm, and one fact only the operator can give:
1. **The feed's floor (decision 7).** A wake at every write lets a busy run re-ask each mounted read as fast as it answers,
   against the caller's read bucket; base's tick was also its pace. Recommended, and built unless reversed: the floor, a wait
   a write arms, so only the signed check is a clock. The other way: no floor, and stop-if (3) becomes a measured rate.
2. **A real host's run of the page, before h2 is cut:** whether a page's `resources/read` is forwarded and a result's `_meta`
   reaches it. Nothing here waits on it.

## Report
As `common.md` says, and: link 3's census table; each throwaway's output at base and tip; the keys, `SERVED_CONTRACT` and
`--digests` at both; `--against <BASE>` per leg; the three rows that declare `stands_on` and what stopped any other; § R06's
**The account feed never re-asks an exhibit's reads**, re-tested as it stands. One CHANGELOG line: a page and a tail move when
the run writes, not on a beat. **Doc lines for the lander:** `stable-api.md` § 7b's "within one tick" and
`access-model.md:45`'s, in the signed check's words.
**Ledger hunk for the lander, § R24.** File, and strike those a landed link closed:
- **A read's answer is decided in its HTTP router** (h1): `routers/reads.py` hashes the stamp and answers 304, so no other
  door can answer "unchanged". Root: the row's layer decides one envelope. **Re-test:** `git grep -c "client_has_etag" --
  promptpotter` prints nothing.
- **A refusal's kind is its HTTP status, spelled in the browser** (h1). Root: a surface words nothing. **Re-test:**
  `git grep -c "e\.status" -- webapp/lib/api/client.ts` prints nothing.
- **A change is found by a stat walk on a clock, never announced** (h1): `cycle_reads.py::feed_frames`,
  `cycle_event_frames`. Root: a row names the logs it folds. **Re-test:** `infrastructure/CLAUDE.md`'s clock probe is 0.
- **The browser says what each read stands on** (stays; r24g): `reads.ts`'s `subject:` lines and `X-Feed-Subject`.
  **Re-test:** `git grep -c "subject: " -- webapp/lib/api/reads.ts` (26) prints nothing.
- **Two doors to one read at the MCP door** (stays; m1): `host_surface.py::RESOURCE_PREFIX` beside the subtree's tool.
  **Re-test:** `git grep -c "RESOURCE_PREFIX" -- promptpotter` (5) prints nothing.
- **A read row names no log it folds** (stays; r24k): `complexity_ledger.py`'s new row, at your tip's count.
- **Three terminal reads have no row** (stays; r24i): `trail`, `ab`, the archive inventory. **Re-test:** each is a `ReadKind`.
- **A host's page cannot ask "unchanged"** (stays; h2): the envelope is framed on HTTP alone.
**Symptoms, never fixed here:** a route's slots parsed by one regex in four files (`deps.py`, `build_ts_types.py`,
`reads.ts::readUrl`, `offline_world.py::served_reads`); `HierarchyStepsParams`' docstring names `If-None-Match`, HTTP's word,
in a row every door reads; `ActiveSessionResponse` serves a `hop` where every entry serves an address; `mcp/server.py` carries
two protocol eras (`_modern`, `_asked`, `HttpDoor`'s session table); `HostSession._acting` holds an act in the door's process;
`READ_VERBS` describes nine reads beside their rows' docstrings; `producer_stamps`' docstring, if the census finds a death written.

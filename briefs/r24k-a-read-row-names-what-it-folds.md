# r24k: a read row names what it folds, once; its validator and its wait are read from that

**ROOT: R24** (`docs/specs/code-debt-cleanup.md`), "One wire model per subject; a surface words nothing". **The root
sentence:** a once-answering read row names what it folds (the logs whose writes move its answer, and beside them each
fact no write marks, by name); the row's layer stamps that into its validator, and a wait on the read listens to the
same logs. No row and no door builds a version by hand.

**Rows it dissolves** (§ R24): **A read row names no log it folds** (links 1 to 3) · **A `Validated` hands its body
what it located** (link 2; r24g cut it as off its root and leaves both evidence defs untouched). **Rows staying, each
with its reason:** **A change is found by a stat walk on a clock, never announced**: the same root, still blocked; this chain
turns its two named blockers into a printed list of every unmarked part (§ Report), and the lead names its chain.
**The browser says what each read stands on**: a wire move, r24g's or its follow-up's (§ For the lead 3).

**Four links, no key, no wire move.** Model: Opus. Chain id `r24k`. Push only `wip/r24k`, `arc/r24k`,
`out/r24k-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, after a fresh fetch. Every def and count below was read at `f19fb7f59`,
which holds neither r24g, E1 nor B2: the def is the cite, a count a hint. **Recount at your base.**

**FILE SET** (any other file is a cut):
- `promptpotter/application/read_params.py`: `Validated`, `ReadParams.{validates, validated, enveloped}`, `Framing`,
  the six `validated` defs (`_LeafServed`, `HierarchyParams`, `HierarchyStepsParams`, `HierarchySubtreeParams`,
  `EvidenceParams`, `DatasetCellsParams`), the two `framing="hashed"` rows (`CouponParams`, `CampaignPipelineParams`),
  one declaration on every other once-answering row, the import-time check at the file's end.
- `promptpotter/application/hierarchy_listing.py::{store_version, account_version, entries_version, draft_starts}`;
  `application/jobs/machine_status.py::machine_version`; `application/cycle_reads.py::{feed_versions,
  _Owned.stores_found, _offered_definitions, FamilyRay.validator}` (their callers' lines alone);
  `application/views/measurement_log.py::CellsScope.version`; `application/evidence/read.py::{evidence_version,
  subject_evidence, _Located, _at, _files_read}`, which r24g does not open (link 2); `infrastructure/store/family_ray_queries.py::ray_validator_parts`.
- `promptpotter/application/host_surface.py::HostSession._task_result` (its wait set alone).
- `promptpotter/presentation/api/routers/reads.py::_framed_route`; `scripts/build_ts_types.py::_emit_read_answers` and
  what it writes.
- `tests/edges/test_exhibit.py` (the two lines reading `.validated(...).version`, re-pointed; no assertion).

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function, no designed red.** Proof is the probes, the printed throwaways, `gate.py --changed` per link
   and, at the tip, `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
3. **You open no judge file and no step:** `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`, `application/maintenance/steps.py`. The judge calls
   `ReadParams.answered`, `embedded_run.py::answer_read` and `HostSession` (`TaskResultOf`): each answers what it answers
   today.
4. **No wire move:** no route, served model, frame, header or row docstring is edited.
5. **Never opened:** `infrastructure/store/io.py`, `infrastructure/run_state.py`, `jobs/interlock.py`,
   `jobs/capacity.py`, `infrastructure/llm/send_pacing.py`, `domain/command_kinds.py`, `webapp/lib/**` but generated files.
6. A link is one commit naming `r24k link N`; push `wip/r24k` after every commit. The co-author line names your model.

**NOT LANDED:** `git grep -c "def validated" origin/release/next -- promptpotter/application/read_params.py` prints a
count (7 at `f19fb7f59`: the base def and six rows).

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| r24g landed (it owns `_LeafServed`, `HierarchyParams`, `DatasetCellsParams`, `EvidenceParams`) | `git grep -c "descend" <BASE> -- promptpotter/application/read_params.py` | nothing |
| E1 landed | `git grep -c "class PartText" <BASE> -- promptpotter/domain/evaluator.py` | 1 |
| B2 landed | the lead names its commit; `git merge-base --is-ancestor <B2> <BASE> && echo ok` | ok |
| the lead's yes to K1 and K2 (§ For the lead) | said in your claim | yes |
| one row per read | `git grep -c "route=" <BASE> -- promptpotter/application/read_params.py` | 40, as `ReadKind` has members |
| hand-built stamps | `git grep -c "Validated(" <BASE> -- promptpotter/application/read_params.py` | 6 |
| body-hash rows | `git grep -c 'framing="hashed"' <BASE> -- promptpotter/application/read_params.py` | 2 |
| no declaration yet | `git grep -cE "def folds\b|class FoldedLogs" <BASE> -- promptpotter` | nothing |
| the command wait is spelled at its door | `git grep -c "rung_until" <BASE> -- promptpotter/application/host_surface.py` | 2 |
| no key names a file of the set | `git grep -cE "read_params|cycle_reads|hierarchy_listing|machine_status|host_surface" <BASE> -- promptpotter/assets/behaviour_keys.json` | nothing |
| the keys, recorded | `landing_key.json`'s `key`; `SERVED_CONTRACT` | as printed (`c057f951200d6232`, `901942347350d8e2` at `f19fb7f59`) |

## Symptoms at BASE (read before link 1)
1. h1's third link did not land: `read_params.py` holds no `stands_on`, both tick constants stand in `cycle_reads.py`,
   and `_task_result` builds its own `folded` tuple.
2. Six rows build `Validated.version` by hand from four compositions: `entries_version`, `evidence_version`,
   `CellsScope.version`, `ray_validator_parts`. Thirty once-answering rows declare nothing and answer no validator.
3. Parts of those versions are moved by no write, by their own docstrings: `run_state.py::producer_stamps` (a holder's
   liveness; `_beating`, which compares the ledger's mtime with the clock); `machine_version`'s `admission_closed`
   (a held `flock`) and `capacity` (`send_pacing.py::throttle_stall_seconds`, one process's memory over a window);
   `entries_version`'s `filable(identity)` and user id (the caller's) and `draft_starts` (live jobs).
   **So a validator that is only the stamp of paths answers a false "unchanged".**
4. `definition_version` and `ray_validator_parts` are file stats, not writers' stamps: a hand edit moves them.
5. The feed composes the same three versions under subject strings (`feed_versions`), a second composition.
6. `stands_on` already names a decision's arm (`domain/records/decision.py`, `optimizers/potter/election.py`,
   `bench/resume.py`), and `Folded` a layer fold (`domain/layer_fold.py`).

## Decided
1. **One type says what is folded: `FoldedLogs`** (beside `store_version`): `stamped` (roots its writers stamp, read by
   `io.py::stamp_of`), `files` (files a hand may edit, read by their stats) and `unmarked` (each fact no write marks,
   computed at the ask). Its `version` is computed from the three by one def; its `logs` are `stamped` and `files`.
2. **`store_version`, `account_version` and `machine_version` each return one `FoldedLogs`;** `draft_starts` joins the
   account's, `_offered_definitions` its files. The feed reads their `version`.
3. **A row declares `folds(caller)`:** the `FoldedLogs` it reads and the build closing over what it located.
   `enveloped` stamps them once with the serving process, the caller's id and kinds, and the params.
   `entries_version` and `evidence_version` go.
4. **Every once-answering row declares:** `folds`, or the existing `framing="hashed"` where an input is one no
   `FoldedLogs` can name (the network, a clock window, the environment). When in doubt, `hashed`: it is always sound.
   A row declaring neither fails at import, as a kind answered by no model does.
5. **A wait on a read listens to the row's `logs`.** Here: `_task_result` alone. The two streams keep their clocks.

## Census (no commit; its output opens the report)
(a) Every part of every version def of Symptom 2 and of `store_version`, `account_version`, `machine_version`: placed
in `stamped`, `files` or `unmarked`, with the def that reads it. (b) For each of the thirty undeclared rows: what its
`answer` reads, and so `folds` or `hashed`. (c) Who reads the generated list of validated kinds in `webapp/lib`.

## Link 1: the three subject versions name their logs
**Owns.** Decisions 1 and 2; every caller of the three defs (`cycle_reads.py`, `hierarchy_listing.py`).
**Proof.** A printed throwaway on a scratch home, base and tip: one ledger append, one command filed, one draft saved,
one definition edited by hand, one producer killed. For each, the feed's frames by subject, in order: line-equal.
**Stop-if.** A subject frames at one side and not the other: name the part.

## Link 2: a row names what it folds; the envelope stamps it
**Owns.** Decision 3; `test_exhibit.py`'s two lines. The evidence row's build closes over the `_Located` rows its
`folds` found, the grading subject's too, and `subject_evidence` locates nothing again (a spy on `_at`: calls per
subject 2 → 1).
**Probes.** `git grep -cE "def validated|Validated\(|entries_version|evidence_version" -- promptpotter` → nothing.
**Proof.** Through a `TestClient` over the `potter/resumed` leg's home, base and tip, for each GET row the leg asks:
status and body of a first ask; a second with `If-None-Match` is 304; after each write of link 1's list it is 200
wherever base's is. A spy counts builds: a 304 runs none.
**Stop-if.** The tip answers 304 where base answers 200: a dropped part; name it and stop. A 304 runs a build.

## Link 3: every once-answering row declares
**Owns.** Decision 4; `ReadParams.validates` and its three readers; `_framed_route`; `_emit_read_answers`.
**Probes.** The import check stands; `git grep -c "def validates" -- promptpotter` → nothing.
**Proof.** Census (b), one line per row. Link 2's throwaway over every newly declared row the leg can ask.
**Stop-if.** A row declared `folds` whose answer reads something census (b) did not place: it is `hashed`.

## Link 4: the command's wait reads its row (last)
**Owns.** `CommandParams.folds`; `host_surface.py::_task_result`.
**Change.** The tuple `_task_result` builds (the command log, the box log, each launched cycle's ledger) is the row's
`logs`; the wait reads them, afresh at each wake.
**Proof.** The legs that read a task's result `UNMOVED`.
**Stop-if.** `rung_until` refuses a log (a directory not made yet): name it.

## What moves
- **L, T, B, the estimator and `--digests` hold; no Step.** No recorded model, payload or row shape moves
  (`build_specs.py::landing_key_table` hashes kinds, members, commands and kind tables; none is a read).
- **P (`SERVED_CONTRACT`):** equal at links 1, 2 and 4. At link 3 the generated list of validated kinds grows; if the
  contract moves, name it before → after. Never a stop.
- **Every leg `UNMOVED`** under `--against <BASE>`. A validator's text may differ; when it answers 304 may not.
- **No banked L4 seat is voided:** no file under `application/{optimizers, scoring, runner, bench, inner}/`,
  `assets/optimizers/` or `domain/l4/` is opened. Print at your tip that none imports a file of this set.

## Overlap: never beside
- **E1 and B2:** their branches edit `read_params.py`, `hierarchy_listing.py` and `evidence/read.py`. After both.
- **r24g:** it owns four of the six rows' address and `EvidenceParams`. After it.
- **r24i and m1:** `read_params.py` and `host_surface.py`. They dispatch after you land.
- **cmp1, p1:** no file of this set.

## Lead rulings (2026-12-23)
K1 yes: paths plus named unmarked parts. K2 yes: `folds` / `FoldedLogs`. 3: the `subject:` row goes to r24g's widening.
4: the stat-walk row's chain is `h1b` (every unmarked part gets a write); r24k's census (a) is its input.

## For the lead (answered above)
- **K1.** The row declares paths plus named unmarked parts, not paths alone (Symptom 3). Recommended. The other way
  waits until every part has a write, which no chain owns.
- **K2.** Names: `folds` and `FoldedLogs` (Symptom 6).
- **3.** The r24g brief owns no link for the `subject:` row; once rows declare, a follow-up can delete those lines.
- **4.** The stat-walk row names no chain. Its files: `cycle_reads.py::{feed_frames, cycle_event_frames,
  _signed_ticks}`, and a mark for each part link 1 lists as `unmarked`.

## Report
As `common.md` says, and: census (a) and (b) as tables; each throwaway at base and tip; the keys at both;
`--against <BASE>` per leg. **Ledger hunk:** strike "A read row names no log it folds"; reword the stat-walk row's
blockers to the `unmarked` list. One CHANGELOG line: a read asked again answers "unchanged" at every door's row.
**Symptoms** (owed even if empty).

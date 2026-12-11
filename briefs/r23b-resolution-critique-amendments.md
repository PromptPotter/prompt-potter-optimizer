# r23b-resolution-critique-amendments: a campaign-less log grades each measurement under its own campaign's scorer; link 6 leaves this arc

**OVERRIDES (2026-12-11; these win over every line below):**
1. **You FINISH the parent, you do not only amend it.** The parent `arc/r23-one-resolution` built links 1–4 and half
   of 5. Build what its report names unbuilt (link 5's drift-by-leaf half; the probes it reports "target not met";
   the parity facts through a launch door) as `git show origin/brief/wave-5:briefs/r23-one-resolution.md` states
   them, corrected by this brief. The rule below, "you amend a finished chain, you do not finish one", is VOID.
   No file is "paused": `evidence/head_to_head.py` is free.
2. **Push your result to `arc/r23b-resolution-critique-amendments`** (the only arc your runner may push), never
   `arc/r23-one-resolution-2` or `-3`; if the conditional last link runs, it is one more commit on that same arc.
3. The parent's "Rows to file" (a launch compiles its scorer three times; `open_cell`'s fourth `graded_scorer(`
   site) are R23's own: close them here (one bind per launch) or stop with the reason; nothing is filed as new.
4. The parent asks "may a recorded cycle be re-fenced?": decide it from the tree toward the end state (a recorded
   cycle's fence is a fact of its record; a resume or fork reads it there) and say what you chose in the report.

**BASE:** the tip of `origin/arc/r23-one-resolution`. `git fetch origin`; if that head is absent the parent has not
finished: **stop and report, build nothing** (never start from `wip/r23-one-resolution`). The parent based on
`8b05fe366`; call that `REL`. **Read first:** `git show origin/out/r23-one-resolution-report:report.md`, then
`git log --stat REL..origin/arc/r23-one-resolution`.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** NO wipe; a reshape is ONE step in
`application/maintenance/steps.py::STEPS`, a pure translator from the shapes the key it leaves wrote, carrying only
what a line filed; a file it cannot translate refuses the landing, named. `gate.py --against` takes a revision.
**It differs on `roadmap.md`:** link 1 removes one row there (named below); nothing else in that file.
**What you are:** an independent critique read the parent's brief against the tree after the parent was already
running, and the operator decided the root's eleventh row on 2026-12-11. The lander squashes the parent's arc and
yours into ONE commit, so a link here may undo or redo what a parent link built. Every file:line below was read
at `d1526bc71` (`REL` plus doc commits); the parent has moved lines: recount.
**Every link opens on its probe at the arc tip, with three outcomes:** built as the critique found wrong → redo or
undo; not built → build (or leave unbuilt, link 2 of this brief); already at the target → name it, build nothing.
**ROOT (R23, unchanged):** one `Resolution` reads a run: its scorer's proof, its route roster, its served graph and
its laid leaves are reads of that one object; no caller re-assembles one. **What the 12-11 decision adds:** a read
with NO run has no resolution of its own. It reads each measurement under the resolution of the campaign that
made it.
**ROWS:** `docs/specs/roadmap.md:74` **R23 — a dataset-level measurement log grades under its definition's
unlocked criterion** (closed, link 1) · § 12 **mint pays the decomposition itself, so the host door loads
`bench/llm_call`** (NOT built on this arc: restored if the parent built it, link 2; taken by link 5 only if its
condition holds) · § 07 **A run's routes are assembled twice, and selection caches I/O by hand-kept stamps**
(its proof made real, link 3) · § 08 **A resume's defaults drift warns by part, not leaf** and § 07 **A param
fold's pair is indexed, not named** (link 4).
**WHAT STAYS OPEN OF R23 AFTER YOU:** the decomposition row, ONLY if link 5's condition fails (then it stays a
row of R23, named, for a link after r04 lands); and the "(b) half" of row 7 only if the parent's report left it
standing with its reason. Nothing else. **If the parent's report shows it stopped before its link 5** (a green
prefix), stop and report which links are missing: you amend a finished chain, you do not finish one.
**Keys:** the parent's report names its tip keys. Treatment digests and cycle ids (T) must NOT move against `REL`:
a move is a stop. A landing-key move is ONE step: if the parent shipped one (its link 5) you EXTEND it, never
append a second (no home was written under the parent's tip key). Behaviour keys move only where a named trace
moves.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.
**Model:** Fable.

## Findings this closes (critique `critique-lanes-bc.md` § r23; each re-verified on the tree)
- **B1, holds.** `views/measurement_log.py:340–359`: `LogUnder` is `(rows, scorer, config)`, ONE scorer and ONE
  config; `LogUnder.dataset` builds the scorer by hand with `graded_scorer` off the definition's live
  `load_dataset_campaign_config`; `_leaderboard_page` reads `config.optimization.elimination_n_min` off it (:368).
  The parent's link 1 kept that shape and only moved where the one scorer comes from ("the outside-run
  resolution's `scorer`"). The decision deletes the shape: a dataset scope has no single scorer.
  **The critique's open question, answered on the tree:** an archive row names NO filer (`domain/archive_row.py:
  30–35`: `dataset_hash`, `name`, `created_at`; `infrastructure/store/CLAUDE.md` § The archive is not scoped by
  campaign: "no filer"). The campaign side does name it: a ruler fold carries its campaign and its scorer
  (`ruler_store.py:53–61`, `RulerFold(scope, rows, campaign)`, `RulerScope(scorer=, dataset=)`), and each
  campaign's ledger names the cells it walked. And `ScoringLockedRecord` (`records/run_wiring.py:89–94`) is
  appended only under dials: every other campaign's scorer is its declaration's, which `resolved`
  (`pipeline_resolve.py:543–562`) and `declared_config` (:565–569, the root lock laid on) already read.
- **B2, holds, all four parts.** `initialization/mint.py:546–574`: `mint(…, task_text=…)`,
  `_description_to_decompose(first.session, task_text)` (:557), `_framed` (:565, def :586); r04 owns
  `mint.py:448–574` and deletes `MintAsk.task_text`. `resolve_origin_turn` (`datasets/origin_resolve.py:82`) has
  one caller, `commands/campaign_acts.py:190`, a draft act: a CLI `new --task-text` and an embedded run take no
  check-in turn. The launch path of a description, opened: `stages.py:80, :264`, `commands/launching.py:356`
  (`MintAsk(layers, payload.task_text)`), `presentation/cli/commands/launch.py:273`; the critique's
  `command_payloads.py:727` is at no such path under `application/` (unverified: find the payload's field). `scripts/offline_run.py:615` sets `task_framing: "off"`, so no leg decomposes and the parent's
  `--digests` proof says nothing about its link 6.
- **B3, holds.** `refuses_efforts` has 0 hits in `scripts/`; 3 rows in `assets/model_catalogue.yaml` (:17, :23,
  :28); read at `optimizer_manifest.py:875` (`_effort_floors`) and `preflight.py:227`. No offline leg lays a
  floor, so "treatment digests byte-equal" passes whichever form the parent's link 2 took.
- **B5, holds.** `_folded[` is 4 lines tree-wide: `pipeline_resolve.py:494, :498` and `views/readout.py:327,
  :333`; the parent's probe counted 2. Its link 5 offered "the field carried as filed under a name that says 'by
  part'": a shim.
- **B4, B6: the lander's, not links** ("For the lander", below). One part of B6 is checked in the census: the
  row **A param fold's pair is indexed, not named** has 0 hits in the ledger at `d1526bc71` (re-filed after
  `REL`): close it by its probe and name it in the report so it is not lost.
- **Dropped: none.** Every chain-bound finding reproduced.

## Links (one commit each, in this order)
**Doors:** a read verb reaches `LogUnder` through `read_params.py::DatasetCellsParams` from CLI, REST and the
webapp alike; a launch binds at `wiring.py::bind_resolution`. Each link lands there or below, once.

### 1. A campaign-less log grades each measurement under its own campaign's scorer, and refuses a mixed view
- **Wrong:** B1. Whatever the parent built for the cycleless scope (one scorer on `LogUnder`, from the definition
  or from an outside-run resolution) is the deleted shape.
- **The decision (operator, 2026-12-11):** a dataset scope's `LogUnder` holds no scorer and no config of its own.
  - **Whose scorer:** each measurement is graded under the scorer of the campaign that made it: that campaign's
    `resolved(...)`'s `scorer` (its declaration with its root's `ScoringLockedRecord` laid on, as
    `declared_config` reads it). Not a second reader of the lock.
  - **The join is the campaign's, never the archive's:** which campaign made a measurement is read off the run
    side (its ledger's cells, its ruler folds). No filer field is added to an archive row
    (`store/CLAUDE.md` forbids it). **Read first:** whether a population `_dataset_cells` (:438–468,
    `list_populations` / `load_population`) serves can be joined to the campaigns that walked it from records
    already filed. If it cannot, that is a record-shape move on the RUN side: stop, name the kind, the key move
    and its translator (which files nothing for old lines: an unfiled maker is unknown), then build it.
  - **Mixed:** cells of campaigns whose scorers differ (by scorer id) refuse the view, typed (a served code is a
    type, `shared/errors.py`), on the read's existing channel, naming each scorer and the campaigns under it, so
    a caller narrows with the campaign scope that already exists. No new parameter, no "pick one" default.
  - **Unknown stays unknown:** a measurement whose campaign locked no criterion yet (dials, origin unscored), or
    that no surviving campaign claims (a deleted campaign's cells), reads UNGRADED and is counted in the served
    view; never graded under the definition's live config.
  - **`elimination_n_min` (:368)** no longer comes from the definition's config: say where the hard-sample
    scale's threshold is read (the campaigns' cycle configs), and what the view does when they differ. If that
    needs a decision the operator has not given, serve the dataset view's scale as unjudged and report the
    question; do not invent a rule.
  - `_dataset_view` (:288–300) reads `RulerScope(scorer=scorer.id, dataset=name)`: under the decision its scope's
    scorer is the campaigns' common one, found from the folds, or the refusal.
- **Holders:** `views/measurement_log.py:213–232` (`CellsScope`), `:288–300`, `:340–382`, `:438–468`;
  `read_params.py::DatasetCellsParams`; `pipeline_resolve.py::resolved` (read, one def); the served log's shape
  and its webapp reader if "ungraded" or the refusal is new there; `docs/specs/roadmap.md:74` (the row, removed
  in this commit, named in its body); the parent's brief's "Excluded: the cycleless log's scorer" no longer holds.
- **Probe:** `git grep -c "graded_scorer(" -- promptpotter` → 2 in 1 (its def and `Resolution.scorer`) ·
  `git grep -c "load_dataset_campaign_config" -- promptpotter/application/views/measurement_log.py` → 0 ·
  facts, red at the parent's tip: two campaigns on one dataset locked on different criteria refuse the dataset
  log with both named, from CLI and REST alike; each one's campaign scope still reads; a dials definition whose
  campaign locked criterion X serves its cells graded under X while the definition's live config says Y; a
  population no campaign claims is served ungraded and counted.

### 2. The decomposition stays at the mint on this arc (the parent's link 6 is cut)
- **Wrong:** B2. Built on this arc, link 6 edits r04's lines, leaves `task_text`'s launch path
  (`mint.py:547, :557`, `stages.py:80, :264`, `commands/launching.py:356`, `cli/commands/launch.py:273`) on the
  old mechanism or breaks parity, and has no proof.
- **Holders (of the restore):** `initialization/mint.py` (`_description_to_decompose`, `_framed`, their call
  site), `bench/task_context.py::commit_task_framing`, `datasets/origin_resolve.py`,
  `tests/edges/test_host_surface.py`, `steps.py` / `landing_key.json` / `data_root.py::KINDS` if it moved them,
  the ledger row.
- **The decision:** this arc ships no part of it. Probe: `git diff REL <parent tip> --
  promptpotter/application/initialization/mint.py promptpotter/application/bench/task_context.py
  promptpotter/application/datasets/origin_resolve.py tests/edges/test_host_surface.py`. If the parent built it:
  restore every hunk of its link 6 to `REL`'s bytes (in `mint.py` only the parent's link 5 hunk, `:296–310`,
  may differ from `REL` afterwards: this restore is the one edit you make in r04's file), undo any landing-key
  or step move it caused, any `KINDS` or record field it added, and its ledger hunk (the row stands again, text
  as at `REL`). If the parent did not build it: nothing to do, say so.
- **Probe:** `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` is 1 again ·
  `git diff REL HEAD -- promptpotter/application/initialization/mint.py` shows the `:296–310` hunk alone ·
  `--digests` equal to `REL`'s.

### 3. The effort floor's move is proven on a node that takes a floor
- **Wrong:** B3. The parent's link 2 bar ("treatment digests byte-equal") is met by any form, because no leg's
  optimizer node is floored.
- **The decision:** keep the parent's form if it survives the facts below; otherwise rebuild to the one form the
  fences allow: `select_optimizer`'s signature UNCHANGED (its callers `commands/launching.py:138` and
  `jobs/launcher/admission.py:577` are r04's, `evidence/head_to_head.py:467` is r13's), the menu handed in below
  `_select`, the floor laid where it is laid, `_stamps` naming manifest files only.
- **The facts (a rule fact in a NEW test file; no offline leg: `offline_run.py` is r29's):** build a catalogue
  whose row files `refuses_efforts` for the model an optimizer llm node runs on and that lays no
  `reasoning_effort` (`tests/edges/test_account_spend.py:402` shows such a row written in a fact). Then:
  (i) the selected node's laid `reasoning_effort` IS the floor (so the fact cannot pass on an unfloored node);
  (ii) `ManifestSelection.treatment.digest` of that floored selection equals the value the same construction
  prints at `REL` (run it in the `REL` worktree; "before" is `REL`, not the parent's tip). Paste both numbers in
  the report; commit no pinned literal (it would go red on the next named treatment move);
  (iii) the cache half: in ONE process, a selection, then the catalogue row's refusal changed, then a second
  selection: the second lays the new floor (the three catalogue stamps are gone, so the menu must be in the
  key or outside the cache: this is the fact that says which).
- **Holders:** `optimizer_manifest.py:803–808, :865–883, :886–907` (those defs alone; the file is R10's);
  `pipeline_resolve.py::Resolution` (the roster read the parent added).
- **Probe:** `git diff REL HEAD --stat` touches none of the three caller files above for this link · facts
  (i)–(iii) green, (i) and (iii) shown red on a deliberately unfloored / stale-keyed variant in the report.

### 4. A drift names its laid leaves; nothing is carried "by part"
- **Wrong:** B5. The parent's link 5 was offered a carry of the old whole-pin drift under a name saying "by
  part": two meanings of drift on one record and a field with no reader (`roadmap.md` R24 notes
  `DashboardFacts.defaults_drift` is shown nowhere).
- **The decision:** not offered. If `DefaultsDrift`'s shape moved: where the pin and the laid leaves are both on
  the old ledger, the new drift is their fold and the translator writes it; where the old line does not hold the
  leaves, the old drift is dropped with its count (an old run's by-leaf drift is unknown, said so; never zero,
  never the whole pin under another name). If the shape did not move, no step. Either way no `by_part` field or
  second reader stands.
- **Also (the root probe was miscounted):** `views/readout.py:326–333` reads the same indexed pair; it takes the
  named pair `ParamLayers.fold` returns.
- **Holders:** `pipeline_resolve.py:107–122, :353–357, :466–498`; `views/readout.py:326–333`;
  `records/run_wiring.py:84` (R13's directory: the one field); the parent's step and its facts in
  `tests/edges/test_landing_steps.py`.
- **Probe:** `git grep -c "_folded\[" -- promptpotter` (4 at `REL`) → 0 · `git grep -ci "by.part" --
  promptpotter/domain/records promptpotter/application/maintenance/steps.py` → 0 · the step walked twice equals
  once; `land-data --dry-run` on a copied `REL` leg home whose ledger files a `defaults_drift` names its count.

### 5. LAST, CONDITIONAL: the decomposition is the check-in's (runs only if `origin/release/next` contains r04's landing; otherwise report it open)
- **Before this link:** push `arc/r23-one-resolution-2` with links 1–4 and their proof. That head is the green
  prefix the lander can take whatever happens here.
- **The condition, by content (r04 lands as a squash):** `git fetch origin`, then
  `git grep -cwE "MintAsk|LaunchRequest" origin/release/next -- promptpotter` is 0 (r04 deletes both). If it is
  not 0: build nothing, and report the row **mint pays the decomposition itself …** as R23's one open row, with
  B2's four facts as its brief-to-be.
- **If it holds:** `git merge origin/release/next` into your tip, ONE merge commit, on a new branch pushed as
  `arc/r23-one-resolution-3`. Conflicts are yours to resolve only in files this root owns; a conflict in a file
  of r04, r13, r29 or r30 that you cannot resolve by taking theirs aborts the merge: report open. Then one link
  commit:
  - **The decision:** the decomposition is paid where a description is first accepted, by ONE def that every
    door reaches: the draft's check-in turn (`origin_resolve.py`), and the launch-time description (`new
    --task-text`, REST, the embedded run) through the same def in r04's launch act, as r04 left it (read r04's
    landed code for where a launch's description now rides; the `task_text` argument is gone). The mint reads
    the filed framing and hashes the same bytes; it imports no `bench/task_context`. No door keeps `_framed`.
  - **Holders and the fence:** `mint.py::_framed`, `_description_to_decompose` and their call;
    `bench/task_context.py::commit_task_framing`; `datasets/origin_resolve.py`; `tests/edges/test_host_surface.py`;
    and r04's launch act as landed. Once the condition holds r04 is no longer abreast: its fence lifts for the
    ONE def that carries a launch's description to the paying def, nothing else in its files. If more than that
    def must move there, stop and report the row open with what you found.
  - **State, per door:** WHEN the call is paid; what `task_framing: off`, a resume, a fork and an embedded run
    do; the bucket stays `checkin`; a draft never started has paid it (named).
  - **Proof that exercises it:** a fact with framing ON (a rule or edge fact in a new file on a scripted
    connector; no edit to `offline_run.py`): the request is sent once, at the check-in, the cycle id equals the
    one the same inputs mint at the merge base, and the launch door with a description reaches the same filed
    framing. The host fact's seconds before → after.
  - **Probe:** `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` 1 → 0 ·
    `git grep -c "_framed" -- promptpotter` → 0.
  - A new file kind or record field is a landing-key move with its step: name it before building it.

## Owns / Never touch
**Owns:** the parent's Owns (`git show origin/brief/wave-5:briefs/r23-one-resolution.md` § Owns) less its link 6
holders, plus: `views/measurement_log.py` whole; `views/readout.py:326–333`; the log's served shape and its
typed refusal in `shared/errors.py`; `docs/specs/roadmap.md:74` (that row alone); the new test files of links 1,
3 and 5; in link 5 only, and only after the merge: `bench/task_context.py::commit_task_framing`,
`datasets/origin_resolve.py`, `mint.py::_framed` and its call, `tests/edges/test_host_surface.py`.
**Never touch:** the parent's Never touch and its § What R23 leaves (R21, R10, R22, R19, no rename) stand whole,
the `arc/v2-own-address` list included (`evidence/head_to_head.py`, `hierarchy_*`, webapp `compare/*`,
`states.tsx`, `lib/state/*`: r13b works there). Chains running abreast: r04: `initialization/stages.py`, `open_cycle.py` (beyond the parent's
three deleted lines), `mint.py` (beyond link 2's restore; link 5 after the merge), `jobs/launcher/`,
`runner/entry.py`, `command_*`, `application/commands/`, `jobs/registry.py`. r29: `scripts/offline_world.py`,
`scripts/offline_run.py`, `tests/world.py`, every test helper, fixture and `conftest.py`. r30:
`scripts/gatehouse/` (beyond the parent's one def). R13: `domain/records/` beyond `run_wiring.py:84`,
`domain/cycle_state.py`, `scoring/`, `bench/node_context.py`, `evidence/`. The archive row's shape
(`domain/archive_row.py`, `measurement_archive.py`): no filer. A holder outside Owns is cut, one line; three
cuts stop the chain.

## Proof
- Per link: its probes and facts (each red at the parent's tip or at `REL`, as the link says); `gate.py
  --changed`; `offline_run.py --digests` against `REL`'s.
- At the tip of `-2`, on the COMBINED arc: the full gate green; `gate.py --against 8b05fe366` (the release/next
  base): per optimizer and leg, decisions and requests UNMOVED or named with the link, the parent's or yours;
  treatment digests, cycle ids and the estimator UNMOVED; landing key old → new or unmoved; no surface-ledger
  row raised unsaid.
- Each landing-key step (the parent's link 5 step, if any, as you leave it): walked twice equals once, and
  `land-data --dry-run` on a copied `REL` leg home of the old shape, output pasted. The lander runs it on the
  desk's real home.
- Parity: link 1's refusal and its ungraded cells from CLI, REST and the webapp's read (same code, same words).
- If link 5 ran: the full gate again on `-3`, and `gate.py --against origin/release/next`.
- A fact you add holds on Windows (no symlink, no rename under an open handle, no mtime as version).

## Push / Report
**Push:** `HEAD:refs/heads/wip/r23b-resolution-critique-amendments` after EVERY link (and a `wip:` commit every
~30 minutes mid-link); `HEAD:refs/heads/arc/r23-one-resolution-2` after link 4; `arc/r23-one-resolution-3` only
if link 5 ran; then the report to `out/r23b-resolution-critique-amendments-report` (`report.md`, ≤300 words):
per link, the probe's outcome at the parent's tip (wrong / absent / already right), +added/−deleted, probes
before → after; link 1's join (which records name a measurement's campaign, or the record kind you added), the
count served ungraded on the offline home, and the `elimination_n_min` answer or question; link 2: restored or
never built; link 3's form and facts (i)–(iii); link 4: shape moved or not, the dropped count; link 5: ran or
OPEN, with the grep's number; every key and digest, moved or UNMOVED, by link; gate and `--against`; rows
closed (bold titles) and the one that may stand. **"For the lander" block (not counted):** B4: the parent's
link 3 forces an edit at `tests/edges/conftest.py:187–193` (`free_tier.free_fence(`; r29's file, 6 facts ride
that fixture): say whether the parent made it. B6: `free_tier.py:36` `on_free_tier` reads `grant.json`; say
whether the parent's link 3 holds that read on `Resolution` (r18 moves the grant's fate and must not have to
unpick it). A7: r23's step, r13's and r04's each leave `9ab505120376e654`; re-chained, each is re-walked on a
home of the key it finally leaves; same-file merges by hand: `domain/dashboard_fold.py`,
`records/run_wiring.py:84`.

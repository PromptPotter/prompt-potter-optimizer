# box-lines: a job names its workspace under the home; a notice is a box line only where that deletes state

**BASE:** `32ca67513` (= `origin/release/next`). Every file:line and count was read there; recount at BASE.
`common.md` binds you; where it differs, this brief wins. **It differs on data:** `common.md` says any data may be
wiped. It may NOT (operator, 12-04): a reshape ships ONE step in `application/maintenance/steps.py::STEPS`, a pure
translator from the shapes the key it leaves wrote; a file it cannot translate refuses the landing, named; never a
wipe. `gate.py --against` takes a revision.
**Keys:** landing `302cc7149db54116` MOVES (link 1: `JobAsked` is a `BOX_LINE` arm, `data_root.py:189`, a
`_SURVIVOR` row; `build_specs.py::derived_landing_key` :85 hashes its schema). **Every behaviour key UNMOVED:** potter
`e843554d9d68b483`, capo `b28bfb4ad5688889`, capo-pobb `e1cd3ed1d93ef0a7`, gepa `4dd4920690d2fdbd`, levi
`39d9729c161ad457`, estimator `3f9308d1ccaa0e83`, `WORLD` `5`. A paid re-seat runs at potter's key: **a moved potter
key, request or decision is a bug, never a regeneration.** Why none should move: no file under `optimizers/` is
yours, and the trace (`scripts/offline_run.py::LEDGER` :1709, `HELD_OUT` :1704, `decisions["harness"]` :876) picks no
box line, job or notice.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- `code-debt-cleanup.md:144–148` (**A job names its workspace by an absolute path**): the box log files
  `Job.workspace` as the home's absolute path, so a root that moved (a restored backup, a landing's clone) reads no
  job's reach. `landing.py:750` says it outright: "A job names its workspace on the root, never on the clone, so
  the proof reads no job's reach: none may stand."
- Move 8 (`design-root-moves.md:60–65`) and `logs-on-log` § Next pass 2: `outbound.py::notify_operator` (:59)
  appends `notices.jsonl` with `append_jsonl` (:76), past every `Log`, from 10 call sites in 4 files.

## Where the plan is wrong
- **The step cannot relativise against `tree.home`.** Steps walk the `.landing-proof` clone
  (`landing.py::_proof` :743–748, `Root.at(clone)`), and a restored root's lines name the home it was copied
  from. The translator reads the path's own STRUCTURE: a workspace is `projects/<tenant>` or
  `.inner/<tree>/<tenant>` under a home (`steps.py::_WORKSPACES` :30; `layout.py::inner_trees_dir` :118).
- **A box log holds paths from the OS that wrote it.** The desk's hold `C:\…\projects\<tenant>`, the box's
  `/…/projects/<tenant>`, and one root can be landed on the other OS. Read both separators; file POSIX.
- **Move 8 says "notices and bulletins as box lines". Bulletins are out:** `bulletins.json` is a survivor an
  account's dismissals live in (`data_root.py:166`, decisions § 0011). Not this chain, not a Next pass.
- **Move 8's notices half is a fate flip nobody decided.** `operator notices` is `_RUN` (`data_root.py:171`, "a
  reset takes it"); the box log is `_SURVIVOR`. And its reason ("the post is a worker's reaction, so a refused
  notice can be sent again") is a mechanism that does not exist: re-telling is held by two callers
  (`notices.py::tell_power` :108–113 answers the old level; `tell_visits_digest` :116–119 marks told only on
  `sent`). A notice moved onto the box log without that read is a relocation plus a second fold. Link 2 is a
  verdict before it is a build.
- **`BoxLog.append` folds the whole box under the write** (`holders.py:27–41`, `self.box()`), and `Box`
  (`records/box.py:184`) is what every admission reads. A notice kind must not ride `Box`.

## Links (one commit each)
**Doors:** every job is asked at `admission.py::request_jobs` (:227 hands `stores.campaigns.workspace`) from all
five entry points; no route moves. UNVERIFIED that `Job.workspace` is served nowhere: `docs/specs/openapi.generated.json` holds 9
`workspace` lines, read each; a served one is a named wire move. Regenerate specs and types: the one diff expected is `data-root.generated.json`.

### 0. Census (no commit)
Re-read `_WORKSPACES`' claim: every `WorkspaceDir` a `CampaignStore` hands `request_slot` (`registry.py:149–172`)
is `home/projects/<tenant>` or `home/.inner/<tree>/<tenant>`. An L4 inner seat's job: which is it? A third form
is a third translator arm, named, or the chain stops.

### 1. A job's workspace is filed under its home [landing key, ONE step]
- **Wrong:** `JobAsked.workspace: str` (`records/box.py:26`) and `Job.workspace` (`domain/job.py:128`) hold
  `str(absolute path)`. Five readers compare or resolve that string, each its own way:
  `job.py:167` (`landed_on`, `!= str(workspace)`), `commands/launching.py:261`, `cycle_addressing.py:46, :51`,
  `hierarchy_listing.py:508` (against `stores.base_dir`), `maintenance/reset.py:78` (`Path(...).resolve()`).
- **The decision:** the line files the workspace's POSIX path relative to the home, **and the field's type says
  so**: a pattern (or a type of its own) admitting only the two forms, so an absolute path is refused at the
  write and at the fold. That typed form is what moves the landing key: `str` → `str` with new values moves no
  schema, the key would stand, and the step would never walk. Confirm the derived key moved before the step is
  written; if it did not, the type is not stating the form yet. ONE def answers "does this
  job run in this workspace" (on `Job`, beside `landed_on`), and ONE joins it onto a root's home for
  `reset.py::_reaches`. No reader spells `str(` of a workspace. Then the proof's blanket refusal
  (`landing.py:750–752`, "none may stand") becomes a read of reach, as the row asks: read what that branch
  refuses today before you delete it, and keep its refusal where a job's reach does cover the unit.
- **The step:** `Step("302cc7149db54116", <regenerated>, "box-lines: a job's workspace is under its home", …)`
  over `jobs/box.jsonl`: each `asked` line's `workspace` becomes its tail from its LAST `projects` or `.inner`
  part (`PureWindowsPath` reads both separators). **Refuses, naming the box log and the line number:** a
  workspace with neither part, or a tail that is not one of the two forms. Every other line stands byte-equal;
  a log with no `asked` line is not rewritten. Count: `asked line(s) re-rooted under the home`.
  Facts in `tests/edges/test_landing_steps.py`: a Windows-written and a POSIX-written line carried; one refused,
  named; the walk on a clone whose path differs from the lines' home (the trap above).
- **Holders:** the seven sites above; `registry.py:107–172` (`create`, `request_slot`); `admission.py:227`;
  `steps.py::_jobs_are_box_lines` (:871, an OLD step: it writes the shape ITS key wrote, never edit it);
  `tests/edges/test_reset.py` (2 hits), `test_landing_steps.py` (1), `security_world.py:90`.
- **Probe:** `git grep -cE "job\.workspace|self\.workspace != str" -- 'promptpotter/*.py'` 5 in 5 files → 0
  outside `domain/job.py`; the row's re-test (a queued job in one tenant's workspace lets a step-pending proof
  delete another tenant's torn mint) passes; `land-data --dry-run` on a copied home names its count.

### 2. Verdict first: is a notice a box line? [landing key only under verdict A]
Write the verdict in the report before any edit. **What a reset takes is the operator's decision: if the verdict
is A, do NOT build it; ship B, and put A's design and its fate flip in the report for his word.** Read `notices.py:66–119`, `account.py:302–316, :362, :390` (the
three readers, all the trail) and `health.py:327–336`.
- **A, box lines:** only if the fold deletes caller-held state: an `operator_told` line carries text, ring,
  about and outcome; a fold OF ITS OWN over the box log (`read_model.py::line_view`, never `Box`) answers the
  trail and "what is still unheard", and `tell_power`'s and `tell_visits_digest`'s own re-tell bookkeeping goes.
  Then `NOTICES_FILE`, `FiledNotice`, `filed_notice`, `filed_notices` and the `operator notices` row go; the
  same step appends each `notices.jsonl` line as a box line in file order and removes the file, refusing a
  line that is not the five `FiledNotice` fields, named. The fate flip (a reset no longer takes notices) is a
  named value move in the commit body and the report's first line.
- **B, its own `Log`:** if A deletes no caller state, the root is smaller: `notify_operator` appends through a
  `Log` like every other writer (`logs-on-log`'s pattern; `infrastructure/store/read_model.py::Log` is read,
  never edited). No key, no fate flip, no step. Ship B and say why A was not it.
- **Probe:** A: `git grep -cE "NOTICES_FILE|filed_notice" -- 'promptpotter/*.py'` 11 lines in 3 files
  (`outbound.py` 5, `account.py` 4, `data_root.py` 2) → 0. B: `git grep -c "append_jsonl" --
  promptpotter/infrastructure/outbound.py` 2 → 0.

## Owns
The defs and holders above. **Shared files** (edit only your defs):
- `domain/records/box.py`: yours `JobAsked.workspace` and, under A, one new arm with its `told_line` clause.
  `JobStarted`, `JobEnded`, `moved`, `BoxFold._take` are `start-in-the-run`'s to read: no edit.
- `application/jobs/registry.py`: yours `request_slot`, `create`. `release`, `_end`, `move`, `_moved`:
  `start-in-the-run`'s.
- `application/maintenance/landing.py`: yours `_proof`'s live-job branch (:750–752). `complete_registries`
  (:124–135) is `landing-key-members`'.
- `application/hierarchy_listing.py`: ONE line (:508). The paused `arc/v2-own-address` rewrites this file
  (hunks end at :447): touch nothing else in it.
- `steps.py::STEPS`, `landing_key.json`, `data-root.generated.json`, the generated specs,
  `scripts/complexity_ledger.py`: every chain's; append your own step and regenerate for your own proof; the
  merge chain (`key-window-3`) re-does them once.
**Never touch:** every file under `application/optimizers/**`; `infrastructure/store/io.py`,
`store/read_model.py`, `tests/edges/test_read_model.py` (`checkpoint-frames-bounded`, in flight);
`runner/entry.py`, `jobs/launcher/opening.py`, `initialization/open_cycle.py` (`start-in-the-run`);
`scripts/build_specs.py`, `optimizer_contract.py`, `optimizers/rewrite.py` (`landing-key-members`);
`identity/bulletin_board.py`, `application/bulletins.py`, `domain/bulletin.py`; `evidence/head_to_head.py`,
`hierarchy_subtree.py`, `domain/hierarchy.py`, every `webapp/` file (paused); any `pytestmark` line or
`tests/edges/conftest.py` fixture (`tests-ask-what-they-read`); every earlier step's def.

## Proof
- **Per link:** its probe and `gate.py --changed`; the surface ledger, `ladder_edges` and `piece_edges`, none
  raised without its reason.
- **At the tip:** the full gate, then `gate.py --against 32ca67513`: **every leg's requests and decisions
  UNMOVED; potter, capo, capo-pobb, gepa, levi, the estimator and `WORLD` UNMOVED.** Print the six values.
- **The step:** its facts; `land-data --dry-run` on a COPIED home (copy it to another path first, which is the
  case the step exists for) holding a queued job, an ended job and, under A, a `notices.jsonl`: one step walks
  `302cc7149db54116` → your key, counts named, nothing refused; and on one whose `asked` line names
  `/tmp/elsewhere`: refused, the box log and line named.
- **Docs, same commit:** `code-debt-cleanup.md:144–148` closed; `infrastructure/CLAUDE.md:20` if link 2 moves
  what it says; `data_root.py`'s comment at :170. No paid run.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `hierarchy_listing.py:508` compares against `stores.base_dir`, the other four against
  `stores.campaigns.workspace`: one value under two names, or two values (say which).
- `reset.py::_reaches` (:75–90) rebuilds four directory roots per job per root.
- `notify_operator` both posts and files: a refused post and a failed append are one answer.
- `views/render/maintenance.py:50` prints a step's refusal without its path (row :57): your refusal names a
  line number, so the render must show it. If it does not, fix it there if one edit does, else add to the row.

## Next pass (by def)
1. **The quota's mint read** (`jobs/quota.py::campaigns_today` :139, row § 05): a LAND line saying whether it
   minted. Its translator cannot be pure for a deleted campaign (:151 counts it without reading it): needs a
   decision on what an old line says.
2. **A stamp fault on the END line** (`opening.py:66`, row § 06 "A failed claim stamp is swallowed into a
   note"): a `JobEnded` field; rides the next box-line key move.
3. **Bulletins** only on the operator's word (§ 0011).

**Push:** `arc/box-lines`. **Report** (`out/box-lines-report`, ≤400 words): link 2's verdict and its reason
first; links +added/−deleted; probes before → after; the step, its facts, its dry-run lines and the landing key
old → new; all six behaviour values and `WORLD`, unmoved; gate and `--against`; Rows; Symptoms.

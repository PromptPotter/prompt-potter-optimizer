# r04b-launch-critique-amendments: a launch's refusal, now its job's END line's, is typed and shown at every door

**OVERRIDES (2026-12-11; these win over every line below):**
1. **You FINISH the parent, you do not only amend it.** Where the parent's report shows a link unbuilt or a probe
   not met, build it as `git show origin/brief/wave-5:briefs/r04-launch-is-its-jobs-lines.md` states it, corrected
   by this brief. The rule below, "you amend a finished chain, you do not finish one", is VOID. A row is closed
   here or the chain stops with the reason; nothing is filed as a new row.
2. **Push your result to `arc/r04b-launch-critique-amendments`** (the only arc your runner may push), never
   `arc/r04-launch-is-its-jobs-lines-2`.
3. Two runs built the parent. BASE is the tip of `origin/arc/r04-launch-is-its-jobs-lines` only; ignore any other
   `r04` branch.

**BASE:** the tip of `origin/arc/r04-launch-is-its-jobs-lines`. `git fetch origin`; if that head is absent the
parent has not finished: **stop and report, build nothing** (never start from `wip/r04-launch-is-its-jobs-lines`).
The parent based on `8b05fe366`; call that `REL`. **Read first:** `git show
origin/out/r04-launch-is-its-jobs-lines-report:report.md`, then `git log --stat
REL..origin/arc/r04-launch-is-its-jobs-lines`. **If the report shows the parent stopped before its link 4** (a
green prefix), stop and report which links are missing: you amend a finished chain, you do not finish one.
`common.md` binds you (`git show origin/brief/wave-5:briefs/common.md`); where it differs, this brief wins. **It
differs on data:** NO wipe; a reshape is ONE step in `application/maintenance/steps.py::STEPS`, a pure translator;
a file it cannot translate refuses the landing, named. `gate.py --against` takes a revision, no `/tmp/hb`.
**What you are:** an independent critique (`critique-lane-a.md` § r04) read the parent's brief against the tree
after the parent was already running. The lander squashes the parent's arc and yours into ONE commit, so a link
here may undo or redo what a parent link built. Every file:line below was read at `d1526bc71` (`REL` plus doc
commits), BEFORE the parent's edits: the parent has moved or deleted lines. Find each def by name and recount.
**Every link opens on its probe at the arc tip, with three outcomes:** built as the critique found wrong → redo;
not built → build; already at the target → name it in the report and build nothing.
**ROOT (R04, unchanged):** a launch is its job's lines. **Added by the critique, and binding:** the parent moved
every lone launch's refusals from the response to the job's END line. A refusal a door cannot report, or reports
as words where it was a typed code, is a state the system enters and cannot say: the root is not closed while one
stands. One reader of a launch's ending, one send path for a launch; never a patch per pane.
**ROWS:** none new closes; link 1 re-words one R01 row (below) and link 4 re-points citations.
**WHAT STAYS OPEN OF R04 AFTER YOU:** nothing. A fact you cannot make green stops the chain with its reason.
**Keys:** the parent's report names its tip keys. **ONE step still:** if a link here adds a filed line or field,
it goes into the parent's `Step("9ab505120376e654", <key>, …)` and the key is regenerated (`python
scripts/build_specs.py`, a fixpoint); never a second step (no home was written under the parent's tip key). No
link below is expected to file anything: every addition is a served read. Every behaviour key and `WORLD`
UNMOVED against the parent's tip.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Findings this closes (each re-verified on the tree at `d1526bc71`)
- **1, holds.** `webapp/components/searchpoint/SteerForkPanel.tsx:100–111` and
  `webapp/components/candidates/ApplyScenarioPanel.tsx:33–45` send `fork-cycle` through `useCommand.run`
  (`webapp/lib/hooks/useCommand.ts:62–95`), whose `failure` exists only where the POST throws. After the parent's
  link 3 the unreachable backend, the money refusal and the fork's cut come after a 200. `useQueuedStart.ts`
  has one caller (`useIngestFlow.ts:214`) and reads any hop as `minted` before it reads the status (:17–18); a
  start-run's and a fork's job name a hop at the ask, so an END refusal is masked there. Resume and step
  (`useRunControl.ts:58–70`) have a second reader, the served `admission.refused_with` (:84,
  `domain/hierarchy.py:97`): unproven for a refusal filed after the ack. A refused fork's child is withdrawn, so
  no cycle is left to serve its last claim.
- **2, holds.** `application/command_reading.py::_on_cycle` (:67–90) serves a job's END refusal as
  `f"{job.what}: {refused.message}"` (:84–87); the rejected-command arm (:177–184) says the code.
  `CommandReading` (:91–109) and `LaunchedJob` (`domain/command_effects.py:33–44`) carry no `Refusal`, while
  `JobRegistry.refusal` (`jobs/registry.py:335`) returns one whole. `useCommand.ts:12–14` hands `code` and
  `details` to callers. A typed 4xx (`campaign_ceiling_held`) became a sentence, against `65836bda5`.
- **3, holds.** `commands/launching.py::relaunched` (:222–241): "Arms never queue, so every arm names its cycle",
  a misread otherwise (:238–240). `useIngestFlow.ts:493–496` holds the same assumption;
  `types.generated.ts:2875` serves "all minted and admitted, or none" (`HeadToHeadRequest`'s docstring).
- **5, holds.** Ledger `docs/specs/code-debt-cleanup.md:143–146`, R01's **A queued launch's ending files where an
  unasked one does**: root "a launch's ending is its command's, filed once by kind". The parent makes the box
  END line the home of EVERY launch's ending and adds a field to it.
- **6, holds.** `deploy-linux/install-service.sh:131` and `docs/operations/access-model.md:36` cite
  `jobs/launcher/held.py` (deleted by the parent); `docs/operations/gate-readings.md:191` and
  `application/runner/entry.py:316` cite `stages.py::job_cycle`; `tests/edges/test_campaign_ceiling.py:26, 89`
  imports and patches `stages`; `application/host_surface.py:475` reads `launch.hop` off a launch.
- **4 and 7: the lander's** (§ For the lander). **Data note, holds:** `jobs/registry.py::_claim_head` (:226–229)
  holds the queue across a landing, so the parent's `run_job` acts an ask filed by older code: link 3's last fact.

## Links (one commit each, in this order)
**Doors:** CLI and `/potter-run`, the embedded run, the offline world and an L4 seat run the job here and get the
raise itself (the parent's § Refusals: untouched). REST, the webapp and a host's task read the command
(`read_command`). Links 1–3 are about the second group; link 1's fact still runs one refusal through all five.

### 1. A launch's END refusal is served as the `Refusal` it filed, by one reader [served move; no key]
- **Wrong:** finding 2. The parent's brief let `LaunchedJob` say "what the END line says"; if the parent put a
  refusal on `LaunchedJob`, undo it: `LaunchedJob` is also FILED, in a command's ack (`LaunchedEffect`, the
  command log), where a refusal is always null, and a filed field moves the landing key for a value never filed.
- **The decision:** the SERVED read carries it. `CommandReading` gains its launches' endings beside `holds`: per
  job that ended refused, the job id and its `JobEnded.refusal` whole (code, message, details, next_acts), in
  launch order, empty while none; one model, named for what it holds. `_on_cycle` returns the `Refusal` and words
  `said` from it, code first, as the rejected-command arm does (one wording def for both arms). What the parent's
  link 1 filed for "what its exit could not do" (the failed stamp, the kept stub) rides the same entry, typed.
  Every reader of a launch's ending calls this one def: `views/render/answers.py::command`, a host's task
  (`host_surface.py`), the router. `command_reading.py` joins the parent's Owns.
- **R01's row (finding 5): LEFT OPEN, re-worded, never closed here.** Moving a launch's ending onto its command
  is R01's root ("a command is decided by its handler"; `command_kinds.py`, the handlers: the parent's Never
  touch; the roadmap's R01 line still holds an open decision, "a last claim's refusal"). What link 1 adds is a
  SERVED read keyed by command, which R01 re-sources and need not delete. So: re-title the row at ledger
  `:143` to what stands after r04, **Every launch's ending files on its box END line** (not only a queued one's;
  no unasked launch is left), keep its root and Re-test ("a released launch's ending is read off its command"),
  and name in it the two things R01 moves: `JobEnded.refusal` and the parent's exit field, both read by
  `command_reading.py::_on_cycle` alone. Prove that "alone" (`git grep -n "\.refusal(" -- promptpotter`, each
  reader named): if another reader stands, it calls the one def or is named in the row. Nothing here files an
  ending in a second place.
- **Holders:** `application/command_reading.py:67–109, 165–190`; `domain/command_effects.py::LaunchedJob` (only
  to undo a refusal field); `views/render/answers.py::command`; `host_surface.py` where a task reads a launch's
  end; `presentation/api/routers/commands.py`; `openapi.generated.json`, `types.generated.ts` (regenerated).
- **Probe:** `git grep -c "refused.message" -- promptpotter/application/command_reading.py` 1 → 0 (worded by the
  shared def); a fact per launch kind (start-run, fork-cycle, mint-campaign, start-checkin, one head-to-head
  arm): refused at its money admission after its ack, `read_command` serves `campaign_ceiling_held` (or the
  kind's code) with its details and next acts, equal to the `Refusal` the terminal's raise carries for the same
  launch. Red at the parent's tip or named as already right.

### 2. The webapp sends every launch through one hook, which ends on the job's START or its END [`--web`]
- **Wrong:** finding 1. Five launch verbs, four senders, one follower with one caller, and the follower trusts a
  hop over a status.
- **The decision:** ONE hook is a launch's send (the parent renamed `useQueuedStart`; name it for a launch). It
  wraps `useCommand`'s slot: the POST's throw is a failure as today; past the ack it follows the command's read
  and reads the STATUS first, link 1's refusal second, the hop last. A launch that ends refused sets the SAME
  `failure` (kind, message, `code`, `details`) the pane already renders with `FailureLine`, so no pane grows a
  second error surface; `then` fires on the job's hop after its act (a fork's child, a mint's cycle), never on
  the ack's. **First, prove** which served field says a job is past its START. If none is typed, link 1's
  read-only entry on `CommandReading` serves the job's `stage` typed (never a field on `LaunchedJob`, which is
  filed in the ack); never parse `said`. Senders: `SteerForkPanel.tsx`,
  `ApplyScenarioPanel.tsx`, `useRunControl.ts` (resume and step), `useIngestFlow.ts` (the Start, and :493–496's
  `launches[0]`), and whichever file sends `mint-campaign` and a head-to-head (grep; name them).
- **`refused_with`:** prove what `admission.refused_with` reads for a resume refused after its ack, and for a
  fork refused on its parent. Where it already shows the refusal on the run control, the hook's failure and that
  note must not both print it: say which one a pane shows, and why.
- **Holders:** the hook and `webapp/lib/hooks/__tests__/useQueuedStart.test.ts` (renamed with it);
  `useCommand.ts`; the senders above; `webapp/e2e/cold/launch.spec.ts` and the steer-fork e2e.
- **Probe:** `git grep -lE 'commands\["(start-run|fork-cycle|mint-campaign|start-checkin)"\]' --
  webapp/components webapp/lib` (add a head-to-head's verb if it has its own; list the launch kinds off
  `domain/command_kinds.py` at the tip): every file listed sends through the
  hook, 0 through `cmd.run` bare; a hook test: a reading with a hop AND a failed status reads refused; an e2e per
  pane (steer fork, apply scenario, resume, Start): a launch refused at its money admission shows that refusal,
  with its code's act, on the pane that sent it; `gate.py --web` green.

### 3. A head-to-head's arms mint and end one by one, and every reader says so [no key]
- **Wrong:** finding 3. After the parent's link 3 no arm names a cycle at its ack, so `relaunched` raises a
  misread on every retry under a head-to-head's key; a declared group can hold an arm that never minted, and no
  brief says what reads it.
- **The decision:** `relaunched` counts jobs, never hops: the misread is "the ack names N jobs for M asked"
  alone. The payload's docstring (`HeadToHeadRequest`, its Python source; regenerate the types) says what holds
  now: all admitted or none; each arm mints or refuses alone. A group with a refused arm reads that arm BY KEY
  with its END refusal (link 1's entry, `CampaignLaunch.arm`) at `evidence`, at `price-head-to-head` and in the
  `head-to-head` end text: never a silent N−1. **First, prove** what `evidence/head_to_head.py` and
  `application/compare/*` read today for a declared arm with no cycle (both free files: owned here for that
  read alone); if they already name it, say where.
- **The queue across a landing (Data note):** a fact: a home holding a job ASKED and queued under `REL`'s code,
  landed, is promoted and acted by the tip's `run_job`, or ends refused on its END line with a typed code; never
  a job the new code cannot read.
- **Holders:** `commands/launching.py::relaunched`; `domain/command_payloads.py` (the docstring);
  `webapp/lib/hooks/useIngestFlow.ts:493–496` (through link 2's hook); `evidence/head_to_head.py`,
  `compare/*` and `cli/commands/launch.py`'s arms wait, for the refused arm's line.
- **Probe:** `git grep -ci "arms never queue" -- promptpotter webapp` 2 in 2 → 0; `git grep -c "all minted and
  admitted" -- promptpotter webapp` 2 in 2 → 0; facts: a head-to-head retried under its key before any arm minted
  answers its jobs; a three-arm group with one arm refused at its mint reads two cycles and one refused arm by
  key at each of the three readers.

### 4. Holders the parent's probes do not reach [no key]
- `deploy-linux/install-service.sh:131`, `docs/operations/access-model.md:36` (`held.py`, `spawn_job`);
  `docs/operations/gate-readings.md:191`, `runner/entry.py`'s docstring (`stages.py::job_cycle`); the ledger's
  R29 row **A host's resumed run has no fact for its program** (cites `job_cycle`: re-point);
  `tests/edges/test_campaign_ceiling.py` (`stages`); `host_surface.py:475` and its neighbours reading
  `launch.hop` (after link 1, an ended launch reads through the one def).
- Check that none of link 2's interim scope in `launching.py::_held_fork` stands after the parent's link 3.
- **Probe:** `git grep -cE "launcher/held|held\.py::|spawn_job" -- promptpotter docs deploy-linux` → 0;
  `git grep -cE "stages\.py|initialization\.stages|job_cycle" -- promptpotter tests scripts docs deploy-linux
  .claude` → 0 (`docs/specs/roadmap.md` excepted: never touched, named for the lander).

## Owns / Never touch
**Owns:** the parent's Owns and Shared files (`git show
origin/brief/wave-5:briefs/r04-launch-is-its-jobs-lines.md`), plus: `application/command_reading.py`;
`views/render/answers.py::command`; the webapp's launch senders and hooks named in link 2 and their tests and
e2e; `evidence/head_to_head.py` and `compare/*` for the refused arm's read alone; the doc and script lines of
link 4; the R01 and R29 ledger rows named.
**Never touch:** the parent's Never touch stands. Chains running abreast, and what of theirs you keep off:
r13 `domain/records/**` (but the parent's one `JobEnded` field) and `domain/cycle_state.py`; r23
`pipeline_resolve.py`, `preflight.py`, `open_cycle.py::open_launch` :47–49, `mint.py::_framed` and :296–310;
r29 `scripts/offline_world.py`, `tests/world.py`, every test helper, fixture and `conftest.py` (add facts in new
files or the file named for the path they prove; a helper edit the parent already made is listed for the
lander, not extended); r30 `scripts/gatehouse/`. A holder outside Owns is added and named in the report.

## Proof
- Per link: its probes and facts, red at the parent's tip and green after (or named already right);
  `gate.py --changed`; +added/−deleted per link.
- At the tip, on the COMBINED arc: the full gate green; `gate.py --against 8b05fe366` (the release/next base):
  per optimizer decisions, requests and digests UNMOVED or named with the link, the parent's or yours;
  `behaviour_keys.json` and `landing_key.json` fixpoints; no surface-ledger row raised.
- **The step (the parent's one):** walked twice on a copied `REL` leg home, byte-equal to once; `land-data
  --dry-run` on an old-shape home (a `REL` leg home, and one holding a queued ask, an ended head-to-head and a
  refused fork): paste both outputs. If your links filed nothing, the key is the parent's, unmoved: say so.
- **The refusal cells, re-run:** the parent's table (kind × refusal × door, before and after) with one column
  added: the surface that shows it and whether it carries the code. A cell with no surface is a failed link.

## Push / Report
**Push:** `HEAD:refs/heads/wip/r04b-launch-critique-amendments` after EVERY link (and a `wip:` commit every ~30
minutes mid-link); at the end `HEAD:refs/heads/arc/r04-launch-is-its-jobs-lines-2`, then `report.md` to
`out/r04b-launch-critique-amendments-report` (≤300 words): per link the probe's outcome at the parent's tip
(wrong / absent / already right), +added/−deleted, probe before → after; the refusal cells; the R01 row's new
title; keys (landing: the parent's, moved or not; the rest UNMOVED or named); the twice-walk and both dry runs;
gate and `--against`. **Then a "For the lander" block (not counted): restate § For the lander with what you
found, and list every test helper of r29's and every line of r13's or r23's files the combined arc edits.**

## For the lander (r04 + r04b land as one commit; four chains run abreast of it)
- **Order:** r29 (+r29b) → r13 (+r13b) → r23 (+r23b) → r04 (+r04b) → then r05 is dispatched. Why r04 last: it
  deletes `initialization/stages.py` and rewrites the callers the other three touch by line, so its deletions are
  applied once over settled files; and its step is EMPTY (two null-default fields), so re-chaining it costs
  nothing, while r13's translator stays proven on the key it was built against.
- **The landing key:** r13, r23 (its link 5, if the drift's shape moved) and r04 each ship
  `Step("9ab505120376e654", …)`. The first lander keeps it; each later one re-chains its step onto its
  predecessor's key and regenerates `landing_key.json`, the specs and the types. A re-chained step reads homes
  its predecessor's tip wrote: re-run its twice-walk and its dry run on a leg home at that key.
- **`domain/records/box.py`** (`JobEnded`): r13's file, r04's one field. r13's shape of the file wins; r04's
  field is re-applied on it by hand.
- **`initialization/open_cycle.py`, `mint.py`:** each side wins its own defs. r23: `open_launch` :47–49,
  `_framed` and its call site, `mint.py:296–310`. r04: `enter_cycle`, `_rebased`, `onto_fork`, `mint`,
  `_mint_all`, `_record_held`, `Hosted`. r23 moves a launch's unowned-term and judge refusals to the bind
  (`mint.py:216, 485`, `open_cycle.py:161`): after both land, re-run the refusal cells above for a mint and a
  fork, because r23 changed where those raise and r04 changed which door serves them.
- **`tests/**`:** r29's shape of every helper, fixture and `conftest.py` wins; r04's edit is re-applied INSIDE
  it (the 13 files that import `stages`, `factories.py`, `tests/world.py:411–422`, `identity_world.py`).
  `tests/edges/conftest.py::shared_ceiling` is rewritten by both: r29's door, r04's two acts called in it.
- **`mint.py:326`** (r13b's link 5 shapes `list_campaigns` so this line needs no edit): check it after r04.
- **Ledger:** `docs/specs/roadmap.md:37–38` holds the decided `LaunchRequest` fork: drop it. Ledger `:33–34` says
  R02's rest "rides the first link that opens `inner/`"; r04 opened `inner/spawn.py` and took none: re-word it.
- **Before r05 is dispatched:** put its § The wipe "ASK THE OPERATOR" block to the operator.

# b5-refusal (E1) — design note · wt-crit @ 86d614e8e (clean tree; read only; every count is my own `git grep`/`wc -l` there; `[U]` = not verified)

**Gist.** A refused launch's ending is already filed, by job: `jobs/refused/<job_id>.json`. The cycle read never looks there. The join that finds it already exists (`holders.py::_HoldFold`: the last `Hold` on the cycle's ledger names the job). So: no new record, no job-file field, one served field.

## 1. Where a refusal is filed today (path × home)
Three homes exist for one fact:
- **H-cmd** the command's rejected ack: `domain/command_events.py::CommandAckRecord.refusal` (command log, run data: `data_root.py:590` "no survivor fact"). Read by `command_reading.py::read_command` (:228-235).
- **H-job** `jobs/refused/<job_id>.json`, a `Refusal`, written by `jobs/registry.py::JobRegistry.release` (:296-317) when the raise came before START (or is a `CampaignRefusedError`) and the job is not queued. Fate RUN (`data_root.py:338-345`), unlinked with its ended job 7 days after release (`registry.py:63` `_ENDED_KEPT`, `reap_orphans` :456-459). Readers: 3 (`command_reading.py:200`, `jobs/machine_status.py:313`, `jobs/quota.py:239`); none is the cycle read.
- **H-stop** a `not_admitted` stop + `ErrorRecord` on the cycle's ledger, `jobs/launcher/opening.py::Opening.__exit__` (:86-87) → `run_stop.py::run_end(admitted=False)` (:73). Only where `Opening.owns(hop)` was called: a cycle the launch itself minted (`mint.py::_minted` :647) or a failed `HeldLaunch.detach` (`stages.py:105`). `ErrorRecord` has no code and no acts.

| Refusal path | Raised in (def) | Job exists? | Home |
|---|---|---|---|
| admission: campaign, quota, taken cycle, busy | `admission.py::request_jobs` (:167-185), `refuse_as_busy` (:201) | no (busy: the queued job is ended bare) | H-cmd |
| money: `no_api_key` (`wallet.py::unpaid` :144, from `holds.py::launch_refusal` :725), unpriced, coupon | `holds.py::admit_launch` (:663) via `stages.py::admit_and_hold` (:232) | yes | H-job |
| `backend_unreachable` | `stages.py::admit_and_hold` (:229), or the detached child's open in `runner/entry.py::run_job` (:443) `[U: exact raise site in the child]` | yes | H-job |
| routes: model unpriced, `outside_free_tier_refusal` | `preflight.py::route_refusal` (:357) from `mint.py::refuse_unrunnable` (:161; called :315 in `resolve_cycle_plan`, :1166) | one launch: yes, pre-mint (`FreshMint.open` :956). Head-to-head arms: no, planned before `_admit` (`stages.py::admit_head_to_head`) | H-job (no hop yet) / H-cmd |
| `launch_preflight` (`admission.py:136`) | never raised: a served answer only | — | none needed |

A press refused while its own process still holds the command likely lands in both H-cmd and H-job `[U: `commands/dispatcher.py` unread]`.

**The unreportable state (walk row, debt :410).** A launch on an existing or just-minted cycle refused in its own process: `run_job` asks under no stamp (`entry.py:441` "A refusal is the job's, never the cycle's stop"; `_run_opened` :466 `owns(None)`; `stages.py::hold` docstring "an existing one is never stamped"). H-job is written, `Job.hop` names the cycle, the cycle's ledger holds the job's `Hold` (`request_jobs` :197, `Opening.land` :123). But `infrastructure/run_state.py::derive_run_state` (:165-181) asks `holders.py::holder_of` (:161), which drops a job no longer in flight (:166). Result: `detached`, `stop` null, `admission.refusal` null (that one is the NEXT launch's, `admission.py::admitted` :127).
**Filed nowhere (4 endings worded from absence).** `self.move(…, LaunchMove.END)` is called bare at `registry.py` :197 (a promoted child never adopted), :223 (`cancel_queued`), :466 (queue wait expired), :473 (orphan reaped). `release` also skips a queued job (:312). `command_reading.py::job_status` (:93-98) then invents "withdrawn from the queue", "refused before its admission", "its producer died before its run held the cycle" from the job's fields. The cycle door and `machine-status` say nothing.

## 2. The one served value
- **Shape.** `domain/hierarchy.py::HierarchyState` (:172) is already the row every read door serves: `stop` (how a run ended), `admission.refusal` (what the next act meets), `admission.stop_acts`. Its `RunAdmission` (:97, "the launch half") gains one field, `refused_with: Refusal | None`: what the cycle's last claim was refused with before any run; null once a later job claims the cycle. `domain/phases.py::RunState` (:281) carries it (+1 field).
- **Per reader.** `RunAdmission.of` (:157) already cuts a refusal's acts to the kinds its reader files (`acts_filed`); `refused_with` goes through the same line, so a reader who files nothing (the exhibit) reads the sentence with no acts. `machine_status.py:313` stays scoped to the principal.
- **Not the command (the home debt :391, :410 and recon § 4 name).** A job cannot name its command: `domain/job.py::Job` and `LaunchedAs` carry no `command_id` (grep: only `QueuedLaunch`, `command_events.py:123`, and the command's own `LaunchedEffect` → job ids). A detached launch ends in another process, so filing its ending on the command needs a `command_id` on the job file: a survivor migration. The command door keeps reading the same file by job id (`command_reading.py:200`), so both doors read one home.
- **Not on `stop`.** `RunAdmission.of` (:159-168) reads `run.stop` for `stop_acts` and the relaunch payload (a DIVERGED stop's `mode.on_divergence`), so a refused relaunch must not replace the prior stop.
- **Fold (existing).** `holders.py::claim_on` (:155, "its cycle's claim, live or ended", one caller today) gives the job id off `_HoldFold`. `derive_run_state`, where no producer holds the cycle, reads that job's refused file and sets the field; `read_run_state` (THE ladder) is untouched. The path helper moves beside `holders.py::queued_path` (:39) so `JobRegistry._refused_path` (:499) and the fold share it.
- **Survivor migration: none.** `domain/job.py::Job` is untouched: its docstring (:121-123), `data_root.py:338` ("a survivor's model holds no served words") and `maintenance/migrations/job_endings.py` already moved the ending off the job file. Only run records are read.
- **The 4 unfiled endings become filed.** Each bare END goes through `release(job_id, ended=…)` and `release` files a queued job's too, so H-job holds every ending that is not a run's own stop. Relocation, stated plainly: `job_status`'s three absence sentences move from a reader to the four writer sites as the raised error's words (about +6 lines there); what is deleted is the read-time derivation.
- **A pass's refusal** (`admission.py::_open_pass` claims the cycle too) reads as `refused_with` on that cycle; its sentence names the pass (`Job.what`). Kept: it is the last claim's ending.

## 3. Doors (current spelling by def → after)
| Door | Today | After |
|---|---|---|
| REST | `hierarchy_listing.py` :317, :474 and `served_dashboard.py` :959 build `HierarchyState.of(…, admission=admitted(…))` | same sites, one more field; regenerate OpenAPI + TS types |
| CLI | `views/render/answers.py` :58-62, :130-134: `stop.said`, `admission.refusal.message`, `phase.py::acts_line`; a raised refusal at `cli/commands/launch.py:188`, `cli/main.py:1098` (`Refusal.of`) | `answers.py` words `refused_with` with the same message + `acts_line` pair |
| `/potter-run` | `machine-status` → `machine_status.py` :304-313 `MachineRefusal(reason=message)`, today's launches only; `SKILL.md` has no refusal wording (grep: line 51 only) | same reader, now sees all 4 unfiled endings; the cycle read names the code |
| `embedded_run.py` | :168 dispatches at `Door.HOST`, held inline: the refusal raises to the host as its `PotterError` | unchanged (an inline launch never detaches) |
| MCP / host | `host_surface.py` :273, :499, :555 over `read_command().said / next_acts`; `mcp/server.py` :102, :111 `Refusal.of` | unchanged callers; the hierarchy read tool carries the field |
| webapp | `lib/hooks/useRunControl.ts` :83-84 (`refusalText(admission.refusal)`, `stopNote`), `run-phase.ts::actText` (:34-38) through `ACT_CONTROL`, `useQueuedStart.ts:21` | the dock words `admission.refused_with` through `refusalText`; `actText` spells `act.kind`, so an act reads `start-run`, not "Resume run" |

## 4. Old code by def (spans recounted; 136 with `ACT_CONTROL`)
| Def | Span | Live callers | Fate |
|---|---|---|---|
| `command_reading.py::job_status` :76-99 | 24 | `read_command` :196; `tests/test_security.py` :83, :4552 | **0.** Its 4 absence branches die (§ 2); its 3 live branches merge into `_on_cycle` (:116-126), which already splits released / not. `JobStatus` (:57) and `_OnCycle` (:111) go with it `[U: line estimate −22]` |
| `admission.py::launch_preflight` :136-142 | 7 | `admitted` :131 | **0.** `admitted` asks `campaign_refusal` then `holds.py::launch_money_refusal` itself |
| `run-phase.ts::ACT_CONTROL` :22-30 | 9 | `actText` :37 | **0.** No per-kind title exists server-side (grep `"Resume run"\|"Run limits"\|"Steer-fork"`: only this table, one e2e spec, `useRunControl.ts:81`). `NextAct`'s docstring already says the webapp spells the kind. A new `Row` column would be a relocation; rejected |
| `shared/errors.py::NoApiKeyError` :258-272 | 15 | `wallet.py::unpaid` :146 only (recon named `cells_paid_by`: wrong); `unpaid` is called at `holds.py:725` (preflight) and `wallet.py:292` (send) | **edited, 1 clause:** ", so nothing was sent" goes, so the sentence is true before and after a send. Naming the barred act ("More rounds need…", debt :426) is NOT delivered: `RunAdmission.of` nulls `offers` when it refuses (:165), so the dock has no act to name `[U]` |
| `domain/command_kinds.py::NextAct` :490-515 | 26 | served vocabulary | **untouched** |
| `domain/phases.py::ProducerReading` :223-265 | 43 | `run_state.py` | **untouched.** The debt row's root names it, but the refusal is the claim's, not the producer's; the field lands on `RunState` |
| `free_tier.py::outside_free_tier_refusal` :205-216 | 12 | `preflight.py:370` | **out of chain.** Its wording row (debt :323) is another root |

## 5. Links (one commit each)
1. **The cycle says how its last claim ended.** Files: `infrastructure/holders.py` 169 → ≤ 175, `infrastructure/run_state.py` 194 → ≤ 199, `domain/phases.py` 890 → ≤ 892, `domain/hierarchy.py` 645 → ≤ 649, `jobs/registry.py` 500 → ≤ 504, `command_reading.py` 246 → ≤ 225, `views/render/answers.py`, `tests/test_security.py`. Closes debt :410; re-roots :391 (its re-test says "read off its command", and its fork-stamp half cites `commands/opening.py`, which does not exist at this tip `[U]`).
2. **One preflight for a cycle and a fork.** `admission.py` 400 → ≤ 395; `holds.py::launch_money_refusal` (:801-807) takes `(declared, sends)`; `pipeline_responses.py::fork_preview` (:677) asks it with `ForkLaunch.declares` and `ForkPreviewResponse` serves the refusal `[U: the preview holds (hop, overlay); the fork's start is built by `commands/launching.py::parse_cycle_start` (:128), so the preview calls it or takes the same payload]`. `shared/errors.py` 643 → 643 (the clause). Closes debt :402; half of :426 (the tense, not the act).
3. **The browser.** `webapp/lib/derivations/run-phase.ts` 74 → ≤ 62, `useRunControl.ts` 88 → ≤ 90, the dock. After b5-fixtures. Closes debt :884.
4. **One home, not two** (after b5-round0; waits on § 7). `opening.py::Opening.__exit__` stamps only an admitted run's raise; `run_stop.py::run_end` loses `admitted=` and `_UNHELD` (163 → ≤ 157); `StopReason.NOT_ADMITTED` and its `STOP_REASON_INFO` row go (`phases.py` ≤ 888).
Net across links: about −45 / +30 `[U]`. The worth is the reported state, as the critique said.

**Done when** (each run today; all fail today):
- `git grep -nwE "job_status|launch_preflight|ACT_CONTROL" -- promptpotter webapp/lib webapp/components tests scripts | wc -l` → 0 (today **13**; recon's pathspec gave 10 and missed `tests/test_security.py` ×2 and `scripts/complexity_ledger.py:415`).
- `git grep -cE "self\.move\(.*LaunchMove\.END" -- promptpotter/application/jobs/registry.py` → 1 (today **5**).
- `git grep -nE "refused before its admission|producer died before its run held|withdrawn from the queue\"" -- promptpotter/application/command_reading.py | wc -l` → 0 (today **3**).
- `git grep -l refused_with -- promptpotter/domain/hierarchy.py promptpotter/domain/phases.py promptpotter/infrastructure/run_state.py | wc -l` → 3 (today **0**).
- `git grep -c "so nothing was sent" -- promptpotter/shared/errors.py` → no hit (today **1**).
- `git grep -nE '"(start-run|set-limits|verify-candidate|mint-campaign|fork-cycle|submit-arms|revoke-api-token)":' -- webapp/lib/derivations | wc -l` → 0 (today **7**). This catches a renamed table, which the name grep does not.
- Link 4: `git grep -nE "NOT_ADMITTED|_UNHELD" -- promptpotter | wc -l` → 0 (today **6**).
- Behavioural, `[U]` until walked: after a refused Start the hierarchy read serves `refused_with.code`; the fork preview with no key serves `no_api_key`; the finished walk campaign shows no "nothing was sent".

**Data.** Links 1-3: no survivor touched, no wipe. `jobs/refused/*.json` keeps its shape (`Refusal`) and gains files. One count moves: `quota.py::campaigns_today` (:239) skips a job with a refused file and no campaign, so an admitted launch orphaned before its mint stops counting toward the daily quota (its docstring already says an orphaned launch spent nothing). `RunAdmission` gains a served field. `docs/specs/data-root.generated.json` and the complexity baseline regenerate (the `Job` docstring names `job_status`). Link 4: `not_admitted` leaves `StopReason`, so a ledger carrying it stops loading and its campaign is wiped at landing; run `land-data --dry-run` first. Desk count `[U]` (no campaign dirs found under `.promptpotter/projects/*/campaigns/` from the main checkout); box `[U]`.

## 6. Shared files, by def
- **b5-round0** — `domain/phases.py`: its rows are `CampaignPhase.ORIGIN` (:21, :35) and `StopReason.ORIGIN_GATE` (:67, :678-). Links 1-3 touch only `RunState` (:281): disjoint by def. Link 4 deletes `StopReason.NOT_ADMITTED` (:81) and its row (:785-787): the same two defs as round0's, other rows, so link 4 runs after round0 lands.
- **b5-dataset** — `datasets/draft_build.py::_launch` (:325-342): **untouched** (recon's `[U]` dropped). It needs its wallet for `launch_bound` too, so it keeps calling `holds.py::launch_refusal` directly.
- **b5-scope** — `admission.py::paid_pass` (:301-350) and `_open_pass` (:353-400): untouched. This chain edits `admitted` (:127-133) and deletes `launch_preflight` (:136-142).
- **launch chain** — `mint.py::ForkLaunch.declares` (:1011-1014): untouched; link 2 adds one caller (the fork preview). If that chain folds `declares`, it re-points one call. `holds.py::launch_money_refusal` is this chain's.
- Also: `tests/test_security.py` (b5-fixtures' import lines), generated types, `code-debt-cleanup.md`.

## 7. The one question
A refused launch's ending has two homes: the job-side file (`jobs/refused/`, with code and acts, gone 7 days after release) and, only on a cycle the launch itself minted, a permanent `not_admitted` stop with no code. **Is the job-side file the one home, so link 4 deletes the stamp and a cycle refused more than 7 days ago reads as never run with Start offered?**
Recommendation: **yes.** The file is the only home that covers a launch that never landed on a cycle, it already carries code and acts, and it needs no new record. The two other answers cost more: the command (the debt rows' word) needs a `command_id` on the job file, a survivor migration; the cycle's ledger needs a new record written for existing cycles too, and keeps the file anyway.

## Seen in passing
- `opening.py::Opening._stamp` (:141-150) swallows every exception of the stop it declares: a failed stamp is silent.
- `registry.py::promote` (:193) spawns with `log=None` (already filed, debt :387).
- `useRunControl.ts:81` is a second hand table (action → button label); it stays, as the control's own label.
- Whether a resume re-asks `route_refusal` is unread `[U]`; the cycle's preflight does not ask it today, the draft's does (`draft_build.py:333`).

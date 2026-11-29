# b5-refusal: a cycle says how its last claim was refused, and one preflight serves a cycle and a fork (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/b5-shared.md`.

**BASE.** `origin/base/w-wave4` at `46e9c3f5b`. b5-round0, b5-scope and b5-dataset run beside you. The regions they
own in files you also touch are named under **Shared**.

**Design.** `briefs/refusal-design.md` is this chain's design, read at your BASE. Build its links 1 and 2 as it
states them. Its link 3 (the browser) and link 4 (`not_admitted` goes) are NOT this chain's: they wait for
b5-fixtures and b5-round0.

**Why.** A launch refused in its own process on a cycle that already exists still files its ending:
`JobRegistry.release` writes `jobs/refused/<job_id>.json`, which holds a `Refusal` with its code and acts. The
cycle read never looks there, because `holders.py::holder_of` drops a job no longer in flight. So the walk row
reads `detached`, its `stop` is null, and the refusal is a state the system enters but does not report.

Four more endings are filed nowhere: the bare `self.move(…, LaunchMove.END)` calls at `registry.py` :197,
:223, :466 and :473. `command_reading.py::job_status` words them from absence.

Separately, the fork preview does not ask the money preflight that a cycle's launch asks.

**Links.** Each link is one commit.
1. **The cycle says how its last claim ended.**
   - `RunAdmission` gains `refused_with: Refusal | None`, which `RunState` carries.
   - `derive_run_state` folds it through the existing `holders.py::claim_on` / `_HoldFold`, reading the job's
     refused file. `read_run_state` is untouched.
   - The path helper moves beside `holders.py::queued_path`.
   - Each bare END goes through `release(job_id, ended=…)`, and `release` files a queued job's ending too.
   - `job_status` reaches 0. Its live branches merge into `_on_cycle`, and its three absence sentences move to
     the four writer sites as the raised error's words. State that move as a relocation, with its lines.
   - `views/render/answers.py` words `refused_with` with the same message and `acts_line` pair.
2. **One preflight for a cycle and a fork.**
   - `admission.py::launch_preflight` reaches 0: `admitted` asks `campaign_refusal`, then
     `holds.py::launch_money_refusal`.
   - `launch_money_refusal` takes `(declared, sends)`.
   - `pipeline_responses.py::fork_preview` asks it with `ForkLaunch.declares`, and `ForkPreviewResponse` serves
     the refusal. Before you build, read how `commands/launching.py::parse_cycle_start` builds a fork's start, and
     reuse it; never build a second spelling.
   - `NoApiKeyError` loses ", so nothing was sent", so its sentence is true before and after a send.

**Old code. Each item reaches 0 by def:**
- `command_reading.py::job_status`, `JobStatus` and `_OnCycle`;
- `admission.py::launch_preflight`;
- the four bare `LaunchMove.END` moves.

`NextAct`, `ProducerReading` and `outside_free_tier_refusal` are untouched.

**Data.**
- No survivor is touched and nothing is wiped. `jobs/refused/*.json` keeps its shape and gains files.
- One count moves, and you name it: `quota.py::campaigns_today` skips a job with a refused file and no
  campaign.
- `RunAdmission` gains a served field. Regenerate OpenAPI, the TS types, `docs/specs/data-root.generated.json`
  and the complexity baseline.

**Owns:**
- `infrastructure/{holders,run_state}.py`;
- `domain/phases.py::RunState` only;
- `domain/hierarchy.py::RunAdmission`;
- `application/jobs/registry.py`;
- `application/command_reading.py`;
- `application/views/render/answers.py`;
- `application/jobs/launcher/admission.py::{admitted,launch_preflight}`;
- `application/jobs/holds.py::launch_money_refusal`;
- `application/pipeline_responses.py::fork_preview` and `ForkPreviewResponse`;
- `shared/errors.py::NoApiKeyError`;
- `tests/test_security.py`'s `job_status` tests.

**Shared (regions by def):**
- `domain/phases.py`: b5-round0 may touch the `CampaignPhase` and `StopReason` rows; you touch `RunState`
  alone.
- `admission.py`: `paid_pass` and `_open_pass` are not yours.
- `mint.py::ForkLaunch.declares`: read only, one new caller.

Not yours: `run_stop.py`, `opening.py`, `StopReason.NOT_ADMITTED`, and anything under `webapp/`.

**Done when** (each fails at BASE; today's count is in brackets):
- `git grep -nwE "job_status|launch_preflight" -- promptpotter tests scripts | wc -l` is 0 [11].
- `git grep -cE "self\.move\(.*LaunchMove\.END" -- promptpotter/application/jobs/registry.py` is 1 [5].
- `git grep -nE "refused before its admission|producer died before its run held|withdrawn from the queue\"" -- promptpotter/application/command_reading.py | wc -l`
  is 0 [3].
- `git grep -l refused_with -- promptpotter/domain/hierarchy.py promptpotter/domain/phases.py promptpotter/infrastructure/run_state.py | wc -l`
  is 3 [0].
- `git grep -c "so nothing was sent" -- promptpotter/shared/errors.py` has no hit [1].
- **Sizes** [now]:
  - `command_reading.py` ≤ 225 [246], `admission.py` ≤ 395 [400];
  - `holders.py` ≤ 175 [169], `run_state.py` ≤ 199 [194], `hierarchy.py` ≤ 649 [645], `registry.py` ≤ 504 [500].
  The growth is the field, its fold and the moved sentences. Name each.
- A test shows two things: after a refused Start on an existing cycle, the hierarchy read serves
  `refused_with.code`; and the fork preview with no key serves `no_api_key`.
- Every leg and the six digests are unmoved. The full gate is green.

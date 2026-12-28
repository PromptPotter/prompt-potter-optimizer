# rt-place: whether a launch may begin is asked in one place, and a press leaves nothing half done

Base: `106d1b3547` on `origin/base/roots11`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/specs/backbone-v2.md`, `promptpotter/application/jobs/CLAUDE.md` where it stands.

An independent reader compared the new way a run begins (commit "one handler and one act begin every run") with the way before it, by script. Places and money held in every one of 18 process deaths. These are the faults that stand, and they come from two shapes.

**Root 1: "is there a place" is written twice**, in `jobs/registry.py::starts_now` and in `place_for`, and `Job.queued` says "holds no place yet" where it is read as "stands in line". One function with the asking job as its argument, and a job's three states by their own names: in line, being planned by its process, holding its place.
- Until its process has planned it, every fork on an idle machine is announced "Queued … starts by itself when a slot frees" (`jobs/machine_status.py`). The line shown is the jobs no process has been offered yet.
- At an account's own run limit, its later campaign takes the place its earlier fork is planning for (`starts_now`, `account_full`): the account's own waiting heads are not counted, as the machine's are.
- A fork asked with `--no-wait` ends up in line if its place goes while it plans (`jobs/launcher/admission.py`): that it does not wait is a fact of its asked line, and such a job is refused as `machine_busy`.

**Root 2: the act lets go of what it opened before it has begun it** (`commands/launching.py::begin`, `Asked`).
- The jobs are asked inside `async with start.asked()`, and their processes start only after that block has closed the backend's connection. If the asker goes in between, a job stands with its place and money and nobody starts or ends it. Start or adopt the jobs inside the block; whatever was not started when something raises is withdrawn with the rest.
- A press judges a model against a list fetched days ago and refuses one listed since, and the refused press starts no job that would fetch it (`initialization/wiring.py`). The press refreshes a list that is too old inside its own `PressWait`, and goes on with the old list where the fetch does not answer in time. A backend's version read goes through the same wait.
- A resume whose dataset is gone answers `not_found` about the dataset; its button says `definition_unread` and names the campaign. The press takes the name from `at.campaign.dataset_name`, as `admission.py::admitted` does.
- `Opening.withdrawn` answers why a fork could not be deleted, and its caller drops the answer: the job's last line says it.
- `shared/errors.py` says no retired code is ever deleted, and `launch_contended` was: keep to the sentence or change it.
- `opening.py` says an offshoot's parent keeps running, while the act pauses it and the served text says so. Keep what it DOES; put the sentence right.

**Smaller, or say why not.** Expect fewer functions and about even lines. A sixth special case for one of these is the wrong answer: if a fault does not fall out of the two shapes, leave it and say so.

**Files:** `application/jobs/`, `application/commands/launching.py`, `application/initialization/{wiring,opening}.py`, `domain/{job,run_handles}.py`, `domain/records/box.py`, `shared/errors.py`. **Other chains own** `infrastructure/backend.py`, `application/scoring/`, `domain/{spend,scoring}.py`, `application/inner/spawn.py`, `connectors/{harbor,dbllmbench}.py`, `application/evidence/`, `application/read_params.py`, `application/{pipeline_resolve,free_tier}.py`: there a renamed import and nothing else.

**Proof.** No leg moves a decision, a request or a key of an optimizer. One property over any interleaving of presses, cancels and process deaths: a job that holds a place or money is either being worked on or in line, and no job begins before an earlier one of its own account that could have begun. How long a press takes, base and tip in turn, five times each: an answering, a slow and a silent backend.

**In the report:** every word a user sees that changed, before and after; the states a job can be in and who moves it; what of the list above you left, and why.

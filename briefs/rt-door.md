# rt-door: a job always runs a run that exists

Base: `d6ef1310d3` on `origin/base/roots24`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, and the `CLAUDE.md` of each folder you edit. Then `docs/specs/backbone-v2.md` and `promptpotter/application/jobs/CLAUDE.md`.

A start is planned three times: at the press, in the job, and again after the job made the run and opens it as if resuming. The press files only a line in the queue; the job makes the campaign or the fork. So there is a state "a job without a run", and a family of code exists only to describe it. The operator has agreed to the change and to what a user will notice.

**Wanted.** The press plans, checks, then makes the run and queues it in one step under the gate. The job opens the run and goes. A new start, a fork, a resume and a restart after a crash are then one thing in the job, which is what Law 1 of `backbone-v2.md` claims; it gets one sentence: a job always runs a run that exists.
**A user notices, and only this:**
1. A start waiting in line shows at once as a campaign that has not begun.
2. A start cancelled in line, or whose backend dies while it waits, stays as an empty campaign or fork, to resume or delete. A press refused on the spot still leaves nothing.
3. Starting a dataset that has no framing yet makes the press wait for one model call, paid through the existing `paid_call`. A check-in start does not.
4. A fork waiting in line starts from its parent as it stood at the press.

**What goes** (counted on `ad72984a52`, lines): `commands/launching.py`: `_root_turn` 18, `_adopted_draft` 12, `_unless_ended` 13, 25 of `_cycle_of`'s 33, about 8 of `job_act`. `command_reading.py` and its readers: `unminted_roots` 34, `RefusedRoot` 10, `refused_roots` 2, some 26 in the head-to-head reads and the page. `jobs/launcher/`: `Opening.withdrawn` and its call, `paying_call`. `jobs/registry.py`, `domain/job.py`: `draft_starts`, `refuse_withdrawn`, `mints_campaign`, `cuts_cycle`, `launch_campaign`. The money book's hold on a campaign's name while its arms are being made (`_campaign_held`, `hold_campaign`, `refuse_minting`, its hold kind): a check under the gate replaces it. In all about +70 / −250.
**Three links, each smaller than it began:** forks first (`untaken_parent` already covers taking the parent), then the framing paid at the press, then new campaigns and the arms of a head-to-head in their order.
**Traps.** Do not take the small version (the job going on in the session it just minted, as `inner/spawn.py::_open_seat` does): it adds the branch this deletes. A start from a check-in draft opens its session on the draft, not on the saved dataset: look there first. A side branch leaves the running campaign running since `3dda2e4870`; a rewind pauses it.
**Proof.** The start was proven on 2,400 random orders of presses, cancels and deaths. Write that walk again as a throwaway script with the new rule (after every step: each job in the queue or running names a run on disk; no slot, no money and no half-made run is left by a press that was refused or died), and report its counts; it is not added to the suite. No optimizer's request, decision or key moves; the landing key does. Pictures, desktop and phone: a start waiting in line, one cancelled there, a head-to-head being made.
Two chains work beside you: rt-stamp (`free_tier.py`, `layer_fold.py`) and rt-hold (`session.py`, `Launch`, `run_phase_control.py`). Keep to the lines the start needs there.

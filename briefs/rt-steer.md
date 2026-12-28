# rt-steer: a fork is a draft like any setup (the step that decides whether `fork-cycle` can go)

Base: `3b26bc6a86` on `origin/base/roots45`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/roadmap.md` § The spine, by root ("a setup lives on the server"), `docs/specs/backbone-v2.md`, `docs/developer/offline-run.md`, `application/commands/launching.py` (`fork_lay`, `fork_press`, `fork_preview`, `_Fork`), `application/bench/fork.py`, `domain/command_payloads.py` (`ForkCyclePayload`).

**The root.** A fresh setup is a draft on the server: a file, edited by one act, priced, started. A steered fork is a second kind of setup: its own payload, its own preview, its own panel on the page, its own rules for what may change, its words held only in the browser until the press. The operator has agreed that steering a fork becomes a saved draft like any setup, and that `fork-cycle` goes.

**What held it back.** An earlier chain found that the move ends 50 to 100 lines larger if `fork-cycle` stays beside it, and that it cannot go while `scripts/offline_run.py` and the journeys fork through it. The engine itself forks as well: a rewind (`resume --from`, `--on-divergence fork`), a scenario laid from a round, L4's own.

**Deliver, in this order**
1. **Everything that forks today,** a row each: who presses it, what it may change, what it keeps, what it asks (price, cap, who may), what it writes, which test or leg stands on it.
2. **What a draft must hold to be a fork:** which run and round it grows from, what of the parent is laid beneath and shown, what is locked, what a changed setting means for the rounds kept. Say for each of the fork's own rules whether the draft already has it, it moves, or it falls.
3. **The legs.** Rework `scripts/offline_run.py` on a branch so that its forks go through a draft and its press. The proof is that each fork has the same origin address, the same kept rounds and the same decisions as today. Name what moves and why.
4. **The move itself, as a trial** on `arc/rt-steer`: `fork-cycle`, its payload, preview and the four page files gone, steering on the setup page's own parts. As far as it honestly gets; what is unfinished is named.
5. **The verdict,** by a rule fixed now: go if it ends at least 150 lines smaller in package and page together, no form is added, and every row of 1 has its place. If a rewind or a scenario needs `fork-cycle` as it is, say so and stop at 3.

**Look out for:** a fork pressed by an embedded host in one call; a fork that waits for its parent's run; a parent that is deleted, rewound or goes on while the draft is open; someone who may steer a run but not start one, and the reverse; a fork of a run on settings an earlier release laid; a phone.

**You own `scripts/offline_run.py` for this chain.** Judges (`tests/journeys/`, `served_leg.py::INVARIANTS`, `Leg` rows) you do not write: name the line each needs, as a patch file beside the report. Not yours: what a budget is or who holds it (`domain/money_*`, `spend_book.py`, `launcher/admission.py`): being rebuilt now, touch none of it.

**Rules.** No line in `CHANGELOG.md`. No optimizer's request, decision or key moves. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 80 lines, the verdict first; pictures of the steered fork as a draft, desk and phone.

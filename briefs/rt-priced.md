# rt-priced: a start is priced, refused and run at one budget

Base: `14a3df5206` on `origin/base/roots49`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/developer/offline-run.md`. Work on `arc/rt-priced`.

**The root.** The budget a run will have is worked out once more at each step: when the setup refuses, when the price is shown, when the run is admitted, when it warns. They disagree. After this chain one resolved budget (what was typed, under what the account and the campaign allow) is what the setup shows, prices, refuses on and starts with.

**Symptoms, from a walk through the built page; reproduce each first and again after:**
1. An account with $0.0229 of its allowance left and the default ceiling of $0.0250 is told "Ceiling past the allowance ... Lower the run's ceiling". A typed cap of 0.02 changes the price line to "at most $0.0200", and Start stays shut: the refusal is taken at the declared budget (`draft_build.py::draft_wire`'s `refuse_money`, served as `launch_refusal`, read in `IngestConversation.tsx::ReadyBlock`), not at the start's.
2. The same account's first start with a cap of 0.04: the setup says "at most $0.0400", the run gets $0.0300, the account's ceiling for one run, and says so only after it began (`commands/launching.py`, `assets/free_tier.yaml` `ceiling_usd`). It then stops with "Host allowance used up ... is spent" while Usage & limits shows $0.0269 of $0.0500 (`domain/phases.py`, `host_allowance`): what ended was the run's own ceiling, and the sentence says that.
3. A single start whose cap is under one round's bound is offered without a word, warns two seconds in and ends with 0 of 2 rounds; a comparison is refused at Start for the same thing (`preflight.py::refuse_root_below_round`). One answer for both, before the press; a person may still start it knowing.
4. A comparison of two roots, $3, one round: "Unpriced: a pass past its dollar cap sends a prompt its rounds are yet to write, whose length nothing bounds." Not one figure is said, though its caps are known (`head_to_head_price.py::start_cost`, `costs_text`). It says what it can cost at most, and what is unknown beside it.

5. A start whose cap is under what its check-in already cost is offered, and stops at its first send.
6. "Left blank, the campaign's $0.0250 ceiling binds this launch" stays under the box after a cap was typed.
7. A cap of ten cents is stored in a request as `0.09999999999999999`.

**Where it can start:** `Budget.over`, `CyclePlan.held_out_within`, `money_admit.py::LaunchAsk` (`declared`, `requested`, `sends`), `AccountWallet.capped`, `fork_draft.py::fork_ask`, `admission.py::resume_ask`: six places that lay one budget over another. The one resolved budget is a value a plan carries, made once; a preview, a refusal, an admission and the run read it. The next chain, which leaves a run's final test to the user and sets its money aside, stands on yours: say in the report where it would take hold.

**Honest numbers:** a figure nobody bounds is said to be unknown, never guessed.

**The look stays as it is.** Words may change; list each one, before and after: they land only once the operator has seen them. Pictures before and after of 1, 2 and 4, desk and phone.

**Size:** more goes than comes. No new test unless a loss would be silent and beyond undoing.

**Report** (`out/rt-priced-report`, at most 60 lines): per symptom before and after, what went, lines + and −, what stays open.

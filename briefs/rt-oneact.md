# rt-oneact: one served act, and one part that presses it (the trial alone)

Base: `d2279a1a7b` on `origin/base/roots39`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/specs/webapp-v2.md`, `docs/specs/backbone-v2.md` (the three laws), `domain/phases.py` (`NextAct`, `worded_refusal`), `domain/command_payloads.py`.

**The operator's yes, 28 December:** four roots of the web app, one after the other; the page looks the same; each starts with the trial that can kill it. This is the third, and this chain is only its trial: another chain rebuilds the value editors meanwhile, so touch none of `NodeConfigEditor`, `RunLimitsControl`, `SchemaFields`, `node-config`.

**Today.** 35 places in the page send a command, with 42 failure lines, 14 dialogs and 14 hand-written "…ing" words. The server says "you may do this, it does that, it costs so much, or here is why not" in about 14 forms (`RunAdmission`, `PassAdmission`, `BenchScore`, `VerifyOffer`, `DeleteAct`, `NextAct`, `RaisedCommand`, `StartPreview`, `ForkPreviewResponse`, `LensFork`, the skip and look-ahead refusals, `filable` with `refused_inside`, the draft's two refusals).

**After.** One `Act`: what is sent, its label, what it does, what it costs, what it asks for, whether it wants a second yes, why not. One part draws it as a button or a menu line, with its dialog, wait, stop and failure.

**The trial.** Serve the acts of ONE campaign row and draw its menu and its dialogs from them (`CampaignMenu`, 266 lines, six acts). It dies if the menu does not end below about 80 lines, or if an act needs a special case. Then, without building them, take each of the other forms and say in one line whether `Act` holds it as it stands, and what it lacks: the answer is the count that fit.

**Also ask of it:** which of the 14 forms fall, by name; what the terminal and the chat host print from the same act; what one more act costs to add, before and after; how a change of one word reaches the page.

**If it lives,** the trial is one clean commit, smaller than what stood before, web and package together. If it dies, no commit, only the report.

**Proof.** The same presses on both versions send the same commands: compare the bodies. Pictures before and after of the menu and each dialog, desk and phone. No optimizer's request, decision or key moves.

**Rules.** No line in `CHANGELOG.md`. A size count that rises is stated in the commit's body, as the check prints it. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 70 lines, the decision first.

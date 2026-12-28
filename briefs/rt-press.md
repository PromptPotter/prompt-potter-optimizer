# rt-press: the other presses are served acts too (the first landing decides)

Base: `d02108e222` on `origin/base/roots44`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/specs/webapp-v2.md`, `docs/specs/backbone-v2.md`, `domain/command_payloads.py` (`Act`, `Asked`), `application/hierarchy_listing.py::_campaign_acts`, `webapp/components/act/ActMenu.tsx`.

**What stands.** A listed campaign serves its acts, and one part draws them as a menu: 266 lines of page became 23. One more act costs a line at the server and none in the page. Beside it the page still has its own state, sender, price line and refusal line for every other press.

**After.** Every press that sends one command with at most two questions is an `Act`, drawn by the one part, as a menu line or as a button. The operator's rule: the page looks the same.

**What `Act` lacks, by the first step's count:** `refusal` (why it cannot be pressed now, in a sentence) and `costs` (a price already known), then the button form of the part. Add a field only where two forms need it.

**The presses, in the order that removes most first; you may reorder after counting:**
1. A run's own passes: verify (`VerifyOffer`), the held-out pass (`PassAdmission`, the pass half of `BenchScore`), skip (`skip_refusal`).
2. Deleting a cycle and clearing empty ones in the freed forest; an old run's Delete (`OlderRunRow.tsx`); discarding a draft and deleting a dataset in the pick list; cancelling a waiting run.
3. The proposal in the chat (`RaisedCommand`) and the decision in `LiveSegment`, if the same part draws them without a look of its own.
4. The stops, where an act that is running offers its own cancel (`useStoppable`).

**Not yours:** Start, fork, the run limits and the steps of the setup (their rows stand in your base), the keys page, the timeline (both landed). Sign-in, consent and bulletins only if they fall in for nothing.

**First landing, alone:** `refusal`, `costs` and the button form, with the whole of group 1. It dies if a press needs a test on its name in the part, or if package and page together do not end smaller. Push what you found at once if it dies, and stop.

**What must fall, by name:** `PassAdmission`, `VerifyOffer`, `skip_refusal`, `refused_inside`, `turn_refusal` as fields of their own, and each surface's own sender. Say which stayed, and why.

**Look out for:** an act that is refused must say why where the person looks, not vanish, wherever it says so today; the terminal's and `/potter-run`'s words for the same refusal come from the same place; an act served to a visitor or a read-only role; a press whose price is worked out only when asked (`priced_by`); a poll that lands while a question is open must not empty the box; on a phone a row's hover card opens over the menu it was opened from and takes the taps (`ForestRows.tsx`, `RowHoverCard`): fix it where it is made.

**Numbers.** `scripts/complexity_ledger.py` at your base and your tip. Package and page together end at least 250 lines smaller over the chain, and in forms; every landing is smaller than what stood before it. Count, never estimate.

**Proof.** The same presses on both versions send the same commands: compare the bodies. Pictures before and after of every surface touched, desk and phone, light and dark, compared by pixel where the scene is still. No optimizer's request, decision or key moves.

**Rules.** No line in `CHANGELOG.md`; a sentence in `webapp-v2.md` this replaces is rewritten in the same commit. A size count that rises is stated in the commit's body as the check prints it. You write no judge: name lines that must change as a patch file beside the report. Edit no file with a script to get round a hook that refused you. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 60 lines, the decision first.

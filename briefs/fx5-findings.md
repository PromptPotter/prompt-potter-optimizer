Findings of fresh readers of chain jm1 (how a job ends, how a raised or lowered ceiling is divided, what a start can cost), each tried again by a second agent that set out to refute it.

## 1. [important] Someone who first sets a limit while two cycles already run, then raises it, can see a running cycle's share go down.

Rebuilt on the real doors (job registry, `admit_job`, `change_run_limits`) on the tree and on a copy with the patch undone: a script

Tokens, no token ceiling at the start, two live cycles: set to 1,000,000 gives 479,793 each. A bills 490k, B 100k. A raise to 1,100,000 gives A 724,793 and takes B down to 334,793. Without the change B rises to 569,586. Lowering to 800,000 and back to 1,000,000 ends at 674,793 / 284,793 instead of 479,793 each.

Dollars: $15.44 raised to $19.52 takes B from 7.72 to 5.96; without the change it rises to 11.74.

Random walks over the real functions (walk2.py), ceiling first set while running: 181 of 1,166 dollar raises and 176 of 1,155 token raises lowered a live share, none before the change. 1,575 of 1,635 there-and-backs in dollars ended elsewhere, 56 before.

This breaks the brief's ruled "lowering a ceiling and raising it back ends where it began" and CHANGELOG.md:44. Tokens are unbounded by default, so this is the ordinary way to meet it. No walk passed a ceiling or put a share below its spend, so it does not block a release.

**Root:** `domain/money_admit.py::_divided` (line 506): where no part is bounded, weigh every live cycle alike and run the same floored division of the whole ceiling, instead of laying an even split of what is left on top of each cycle's own spend. Tried on a copy (apply_fixes.py): in the same walks no raise lowered a share and every there-and-back ended where it began.

## 2. [important] A run that has forked itself, as potter's rebase does, still gets next to nothing of a raised ceiling.

Rebuilt on the real doors with the money half of `bench/fork.py::cut_run_fork` (work/refute/test_refute_fork.py). Ceiling $13, A $7 and B $6; A bills $6.90, moves onto its fork, ceiling raised to $23: the fork may spend $0.26 and B's share is $15.84. The same run never forked may spend $5.48 more. The $0.26 is the same without the change.

"Next to nothing" holds for a fork cut near the end of its share. Cut at half its share it gets $7.18 against $8.88. Over 2,000 random cases (walk2.py) a run cut once has a median 70% of its uncut twin's room after a raise, 5% at the least; before the change it always had 100%.

The change also makes a cut alter the division, which it never did: playing 500 histories per axis with and without the cuts (walk3.py), 94 in dollars and 116 in tokens ended with different room for someone, 0 before. After a run's own fork a raise can lower a live share too (10 of 1,084 raises, none before).

The brief lets the part be restated "only by an admission", but `forked` restates it at a cut. Commit 99353728e says a run's own fork carries its part. potter ships with `rebase_capability: true`.

**Root:** The part belongs to the run's whole line, not to one cycle. `domain/money_admit.py::forked` keeps it whole. `reshare` weighs it against what every cycle that job claimed has metered (its claims are in `Money.by_subject`) and takes the earlier cycles' spend off the fork's claim. An admission restates it as the claim's share plus that earlier spend. Tried on a copy: the fork had its uncut twin's room in all 2,000 cases, and a cut changed nobody's room in 1,000 histories.

## 3. [important] Someone who follows a budget stop's own next step beside a running cycle gives the whole raise to that other cycle, and `resume` is still refused.

Rebuilt on the real doors (work/refute/test_refute_words.py). A is stopped at its $7 share, B is live with $6, ceiling $13. The stop prints: `set-limits --max-usd <the cap the stop names, or more>`; `resume`. Followed with $23, B goes from $6.00 to $16.00 and A's `resume` is refused `campaign_ceiling_held`. `set-limits` itself answers "`resume` picks it up". A then got in only by naming $33. Taken at once, `resume --max-usd 23` is admitted and leaves B at $6.

The outcome is the same without the change. The change corrected the refusal and the description of `set-limits`, but not the two budget stops (phases.py:602 and :615) or the follow-up (command_kinds.py:278), though point 4 asked for every door. The stop's own words do not help either: beside a live cycle they say the cap a resume needs is not known (test_refute_alone.py).

It is softened by the refusal that comes next, which names the start that works, but only once the raise has gone to the other cycle.

**Root:** `domain/phases.py::STOP_REASON_INFO`, the one source of the terminal's line and the page's served `stop_acts`: SPEND_BUDGET and TOKEN_BUDGET name one act, START_RUN on `budget.usd` or `budget.tokens`. I saw that start (in dollars) admitted beside a live cycle and alone. `SET_LIMITS.follow_up` stops promising that `resume` picks the raise up.

This does not reach the page by itself. `NextAct.payload` sends nothing without a value, and `useRunControl.ts:59` posts only that payload. There the step must say to pause the other run, or the page's Run must take the typed ceiling.

## 4. [important] Someone refused because the dollars ran out is sometimes told to raise the token limit, on a campaign that has none.

After the subtraction `left.usd` keeps 1e-16 to 7e-15. `run_out` reads that as zero through `usd_room`; line 490 tests `left.usd <= 0` and falls through to tokens.

On dollar-only campaigns, 220 of 1,500 refusals named `budget.tokens`, and all 220 were refused again when followed, as `campaign_ceiling_unshared` (work/refute/axis_two.py). In a second count (axis_mine.py) it was 445 of 3,000 with no move and 143 of 3,000 after a raise; without the change 0 of 3,000 each, because the act was a bare `set-limits`.

I followed the advice to its end on the real door (test_refute_follow.py). `resume --max-tokens` is refused and names `set-limits --max-tokens`. That puts a token ceiling on a campaign that had none, all of it held by the running cycle. Every later refusal names `--max-tokens` again, never the dollars. Only naming both limits got in.

No money is lost, and the sentence beside the act does show the dollars used up. But the act is wrong in about one refusal in seven, and following it leaves an unwanted cap.

**Root:** `domain/spend.py::Amount` says which axes ran out, beside `run_out` and through `usd_room`. `run_out` and `money_admit.py::_share` read that; `SpendBook.exhausted` spells the same test a third time and should read it too. Tried on a copy for `run_out` and `_share` (apply_axis.py): the right axis in 1,500 of 1,500.

## 5. [minor] Beside a live cycle that has used up its share, a refused start is still told to raise the ceiling, and that raise goes to the other cycle.

Seen on the real door (work/refute/test_refute_words.py). A is stopped, B is live with all of its $6.00 billed, ceiling $13. The refusal says "Raise the campaign's ceiling." with `set-limits`. Raised to $23, B takes $16.00 and A's `resume` is refused. The same happens without the change.

The cause is that `_held` floors a live cycle with nothing left to `(0.0, 0)`, which equals NOTHING, so line 485 reads it as no other live cycle.

Minor because the window is short, from reading the code: B's next send is refused, its run declares its stop, and `campaign_share` then leaves it out, after which the plain raise works. I did not time that window.

**Root:** `domain/money_admit.py::_share` picks its remedy by whether another cycle of the campaign is live, noted in its own loop where `_live` is read, not by `beside != NOTHING`, a sum that is zero for a live cycle with nothing left. Tried on a copy: the refusal then names the start with a higher ceiling.

## 6. [minor] A self-optimization seat whose calls went out and were never answered can be filed as having cost a measured $0.

Ran an offline self-optimization outer on both copies (work/refute/l4seat.py). Each seat's one backend send left and timed out through the real path, and the inner cell's own row says `unread_sends=1`. I injected an OSError at the inner run's close, which no catch holds. With the change the seat's row says `unread_sends=0` and prices at $0 and 0 tokens; without it, `None` and unknown.

The book holds that call's hold and its release under the seat's campaign, but `MoneyFold._close` files nothing for a release, so `filed_nothing` answers True. Commit 5c3539c56 says such a seat "keeps the unknown it has".

Minor because every call of the seat must go unanswered and its end must also be untyped. The typed ending of the same outage already files 0 on both copies. By grep, `recorded_amount` feeds only the bench's set-aside (`bench/line.py::_to_send_again`), which then comes out short.

**Root:** `domain/money_fold.py::MoneyFold._hold` marks a call's hold on its ledger's `Filed`, so a campaign that ever held a call is not `NOTHING_FILED`, however the call closed; `filed_nothing` stays as written. Tried on a copy (apply_six.py): the seat that sent reads unknown again, the one that never sent still reads 0. The typed ending is the wider and older false zero: `infrastructure/backend.py:388` takes `unread.count`, which never counts a seat's inner sends.

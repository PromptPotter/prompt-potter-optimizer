# rt-cpu: where a run's processor time goes, and the largest root of it (R37, R30)

Base: `a963be2725` on `origin/base/roots6` (`promptpotter/assets/behaviour_keys.json` is not yet rebuilt there: leave that file). Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-io-report.md`, `briefs/rt-start-report.md`, `briefs/rt-arm`'s outcome in commit `b90161ba11`, and `promptpotter/infrastructure/CLAUDE.md`.

**The operator:** "performance! we need that really better, it's our worst bottleneck: many branches work at the same time and the problem is the code." The chains before you cut file openings, the dashboard's answer and the checks. Nobody has yet measured a whole run by who burns the processor.

**First measure, no commit.** On your one machine, base only, each three times, `cProfile` or `py-spy`-like sampling by the standard library alone (no install):
1. one potter run offline, 5 rounds of 5 candidates on 20 questions: processor seconds per scored answer, split by who called (folding the log, writing it, the money book, the race's fits, building prompts, serving nobody, waking up);
2. an L4 outer round offline with 14 inner runs at once: the same split, and how it grows with the number of inner runs (1, 4, 14). Growth above linear is the first suspect;
3. the API server with one page open on a live offline run, then with none: processor seconds a minute, and what wakes it;
4. the same run's memory at its end, and what holds it.

A table with those splits is the first part of your report, whatever else you do.

**Then the largest root.** Take the one cause that costs most and can be ended by making something no longer happen (a recomputation of what already stood, a wake-up nobody needs, a second reader of the same fact), never by a cache beside it. One link, one commit; a second only if it is as clear. It ends smaller in hand-written lines, or it stays a proposal in the report with its numbers.

**Another arc unifies the sums of money** (`llm/spend_book.py`, `store/account_spend.py`, `domain/money_*`): measure them, do not change them.

**Proof of a gain:** base and tip in turn on your one machine, five times each, medians and spread. No factor is claimed from CI. No decision, request or served value of any leg moves.

**Report also:** the next three causes with their share, so that the next chain can start there.

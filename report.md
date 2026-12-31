# nx-price

Base `fd3a80d6` (`base/roots85`); origin/main dated 2026-12-28. One link, one commit on `arc/nx-price`.

**The rule, as a person reads it:** twice the price must buy more than 3 more right in 100, four times 6, and a prompt at half the price wins with up to 3 fewer.

**Build.** The charge is `RunGoal.charge(Taken)`; L4 calls it with `Taken(arm=ratio, in_hand=1)`. The 3 stands in `defaults.yaml` alone; the page reads it from there. `null` turns it off (probed through the fold). No price reported: nothing charged.
**Gone:** `origin.py::_refuse_unweighed` (under a default it would refuse every backend without prices), the choice rule `stands`, the page's own copy of the goal. **New:** `Election.traded`, the words for an arm that wins with fewer right.
**target_hit** reads the new winner on its own later rows, so a cheaper crown starts that count again. **l1_patience** still counts a crown won on price as a round without a gain: three in a row call L2. **refused** still means no fewer right, but too dear.

**Sentences, old → new**
- Goal line, page and terminal: "twice the price only for N more right in 100" → "twice the price for N more right in 100, half for N fewer".
- Page: "Of two prompts as right, take the cheaper/faster" → "Beside right answers, count the price/time".
- Page, help on the number: "Blank, … always wins … With a number, …" → "A prompt that takes twice as much wins only with more than this many more right in 100, and one that takes half may get up to this many fewer. Blank, more right always wins, whatever it takes."
- Why it won, new: "…, fewer right, but worth it: 0.5 times the price".
- `not separated`: "it has not separated from the adopted" → "its lift over the adopted on its round's draw does not clear zero".
- `--set` help; manual 03, the-loop, architecture, candidate-elimination, verdict-resolution, the onboarding skill.

**Size** (+/-): promptpotter 67/71, tests 10/12, webapp 14/15; scripts +2. `package_lines` 104034 → 104030, `tests_lines` 9771 → 9769, test functions unchanged.
**Gate:** 28 checks green. The repo holds no `equals-main` command; I compared the offline legs' traces with the base's.
**At `null`:** no decision moved; the four peers' and the estimator's keys are the base's. potter's key moved (code its run does not reach). Moved: the L4 legs' `l1_generate` text, which quotes the reworded `next_parent`; and `potter/capped`, which also differs between two runs of the base.
**At 3:** only the filed `more_right` and potter's L2 / L4's L1 request text moved; no outcome did. All six keys and the landing key moved, so run data is reset.

**Cases.** At 3 and half the price, a probe crowned 2 behind and not 5 behind; 2 ahead at twice the price was refused. The filed rows (`test_race_replays.py`, no new function; loss: a resume deciding otherwise) hold the same three outcomes at 20 in 100, 5 behind or ahead. **Leg I would add:** `potter/traded`, a cheaper arm two behind, crowned, then resumed. No leg today has arms at different prices that change a winner.

**Decided in-run:** a price of exactly 0 has no ratio, so it wins from as right on and pays for no wrong answer; otherwise a free prompt with nothing right would win.
**Owed, not touched:** the race stops an arm on right answers alone, so a much cheaper arm far behind can be cut before the price is read; L2's re-election (`escalation.py::stand_decline`) reads right answers alone, so it may move the line, never the pick, back to a dearer arm.

# nx-price: price always counts, more the dearer it gets

Base: `origin/base/roots85`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/concepts/the-loop.md`. Work on `arc/nx-price`. You own `promptpotter/domain/round_ending.py` and what reads a goal's price; not `family.yaml`, not `connectors/` of L4, not `docs/concepts/l4.md` (another chain holds them).

**The operator's word (2026-12-31).** "It's not just that of two equal prompts the cheaper is better. This should always count, always a trade-off. Otherwise we land in a local minimum where it performs very well and we cannot improve any more. … Three times as expensive is much more critical than 1.5 times."

**Today.** `RunGoal.more_right` says how many more right in 100 twice the price must buy; unset by default, so price speaks between equals alone. And `chosen` crowns only an arm with `lead >= 0`: a prompt one point less right at a third of the price can never win, set or not.

**Build, on that one switch, no second one.**
1. The barrier goes: an arm's worth is its lead less the charge, both ways. Half the price is worth as much as twice the price costs. The charge stays per doubling, since then many small steps cost what one large step costs, and nothing creeps.
2. Set by default for every campaign (`defaults.yaml`): **3**. So 1.5 times the price needs 1.8 more right in 100, twice 3, three times 4.8, four times 6; a prompt at half the price may be up to 3 less right. `null` turns it off. The number is the operator's to change: one place.
3. A run that sits at full marks goes on as today; a cheaper prompt inside the trade now takes the crown there. Say what `target_hit`, `l1_patience` and the word `refused` ("more right, but too dear") now do, and mend each sentence that becomes untrue.
4. One function gives the charge of a price ratio, callable by a seat's score in L4 (the chain that holds L4 calls it later).
5. Where a backend reports no price nothing is charged, as today.

**Must hold.** With `null`, every decision is today's, byte for byte (show it on the offline run). A new offline case: a cheaper arm two points behind wins, one five points behind loses, a dearer one two points ahead loses. The person who writes that case into the shared legs is not the one who wrote the rule: put yours in your own test file and name the leg you would add.
**Report** (at most 30 lines): the rule in one sentence as a person reads it; each sentence changed on page and terminal, old and new; size; what moved.

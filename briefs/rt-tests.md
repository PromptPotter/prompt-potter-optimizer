# rt-tests: a check stays only where a loss is silent and cannot be undone (R30)

Base: `d2137b2f11` on `origin/base/roots3`. The chains rt-legs and rt-suite are in it: they made legs cheaper and folded some; many names below have moved. Their reports are `briefs/rt-legs-report.md` and `briefs/rt-suite-report.md`: what each still guards and what they gave up. Read `briefs/common.md`, `briefs/roots_common.md` (its last rule is this chain's charter), `tests/CLAUDE.md`, then `briefs/READING-checks.md`: an independent reading of the whole system of checks at an older commit. **It names what stays. Re-derive the rest at your base.**

**The operator's word:** "drop tests that we do not strictly require, they should not slow us down, we don't need to be over careful; tests must make it robust and not test edge cases, and instead be generic and built in. More performance improvement, more consolidation."

**You change checks and nothing else.** No line of `promptpotter/` or `webapp/` moves. That is why you may cut the judges.

**The end state** is the reading's "in ten lines": 24 legs or fewer, 17 rules or fewer that each read every leg, about 47 edge facts, the rules tier, the built package started once; Windows runs its suite and the few legs that end a process, no more.

**Links, one commit each, each ending smaller**
1. **Windows and L4:** what is left of the reading's rows 1 and 2.
2. **One pair per optimizer.** An unbroken run, and the same run billed, pressed, skipped, paused inside a walk and resumed: same decisions. Show it for potter first. If one of the acts moves where another lands, leave that act to one optimizer's pair and say so. Then rows 3 and 9.
3. **The single cases:** rows 4 to 7 and 12, with their rules, flags, `Knobs` fields, fakes and docs. **Before you delete, one trial in a scratch copy:** put back five silent faults that dropped rules were written for (at least two about money; the reading's section 6 says how to choose) and see whether the legs that stay turn red. For a money fault that stays green keep the one leg that shows it. Report the five.
4. **The edge facts:** row 8. Read each body before it goes; the reading judged by name. A fact that alone holds one of the 20 losses stays, whatever its list says.
5. **The machinery nobody needs any more:** rows 10 and 13: the leg store's keys and reach, the memory book and its caps, the walls, the comparison of every leg with a base. What stays of the gate runs its checks in order with a fixed narrow pool. The committed behaviour keys and the code that makes them stay.
6. **The charter:** `tests/CLAUDE.md`, `offline-run.md`, `gate-readings.md` say the new shape in a third of today's words.

Not yours: `scripts/complexity_ledger.py` (the operator decides), `journeys/test_landing.py` and the leg `upgraded` (they go after the next release), `smoke_wheel.py`.

**Proof.** A cold full gate at base and at tip on one box, three times each: processor seconds and wall per check. Lines and facts before and after. The five faults. Every loss of the reading's table 1 with the check that stops it now.

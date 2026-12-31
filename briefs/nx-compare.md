# nx-compare: one reading answers "may these be compared, and what is the difference"

Base: `origin/base/roots84` (its whole history is the operator's collecting branch; not `release/next`, not `main`). Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/architecture.md` § 0.5, `docs/methods/verdict-resolution.md`, `docs/decisions.md` § 0009. Work on `arc/nx-compare`. Lands after the release and before the first paid L4 run. You own `promptpotter/application/evidence/`, its served reads and its page parts (`webapp/components/searchpoint/`, the comparison views). Beside you: `nx-faces` owns `application/optimizer_contract.py`, `bench/node_context.py`, `domain/pipeline_schema.py`; `nx-outer` owns `domain/l4/`, `application/inner/`; `nx-words` renames words on the page and lands last.

**Why.** One question is answered twice. For candidates and campaigns: `evidence/comparison.py` and `evidence/read.py` (331 and 880 lines). For the roots of one campaign: `evidence/head_to_head.py` (868).
- Comparable or not: `head_to_head.py:79-349` (17 reasons with their words, `PairGuard`) beside `comparison.py:87-93, 181-285` (4 reasons with their words, `Comparability`).
- The pair: `ArmContrast`, `_measured`, `_contrasts` (371-398, 603-651, 782-830) beside `PairwiseComparison`, `_pairwise`, `ArmReplicate`, `replicates` (57-74, 120-128, 154-180, 228-250).
About 586 lines stand in the two copies. The operator: a comparison is one campaign of several starts, no thing of its own; "we want one capable well integrated system, unified".

1. **Census first** (`census.md` on `out/nx-compare-report`, pushed before the first edit): each reason, each figure, which door shows it (terminal, page, MCP, export, the skills), and where the two copies answer the SAME pair differently today. Such a difference is a finding: say which answer is right and why.
2. **One shape:** two sides, the questions both answered, a list of reasons why not, one estimate with its error, one set of words. A side is a candidate, a campaign's end, or a root; what differs is who picks the sides, never how they are read. The old one goes in the commit that brings the new one.
3. Every feature stays: comparing optimizers, the factor grid, the final check's verdict, replicates, the round's table, and what a person sees at each door. A sentence that must change is listed in the report, old and new.

**Must hold.** Same verdicts and figures on every leg of the offline run and on a comparison of three roots, base against tip, except the differences named in 1. No decision of a run moves. The package ends at least 250 hand-written lines smaller, or stop after the census and say what stands against it.
**Report** (at most 45 lines): the census's differences, lines by file, sentences that changed, what is left twice and why.

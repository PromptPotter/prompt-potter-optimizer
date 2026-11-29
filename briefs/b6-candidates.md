# b6-candidates: the served fields that let the Candidates card stop deriving (cloud · Opus · design only, no code commit)

**Binding.** You are bound by `briefs/common.md` and `briefs/b6-shared.md`. This chain commits no code. Your one
output is `out/b6-candidates-report`, whose `report.md` is a design note of at most 100 lines.

**BASE.** `origin/release/next` at `935d07f6f`.

**Why.** `webapp/lib/derivations` is 1,743 lines in 23 files, and no chain has deleted any of it. The end state's
root E2 is that the browser renders served values and derives none. Its first piece is the Candidates card,
`webapp/components/candidates/**`, in four map rows:
- **106:** the card derives what its reads should serve: fork round, replay count, standing (16 hits).
- **107:** the Candidates charts re-decide what their reads serve.
- **109:** Candidates keeps words and fallbacks (34 hits) that should be `Worded` rows.
- **102:** served fields the browser never reads.

**Do.** For every derivation under `webapp/components/candidates/**` and the `lib/derivations` files it imports:
1. Name it by def, with its span, and say what engine fact it computes.
2. Name the served model and field that should carry that fact. Use the existing reads, the dispatch hub and
   `Worded`/`Said` rows; reuse before adding. Name the Python def that already knows the fact.
3. Data line: say whether serving it changes a persisted record (a round file, an index, a survivor) or only the
   wire. A survivor reshape is a stop. A round-file reshape belongs to the one wipe (W), so mark it **W**.
4. Give the links, in order, each one commit with its old code at 0. Give the done-when greps with today's count,
   the target sizes, and Owns by def.
5. Name the served fields no browser code reads (row 102) under candidates' reads, each with its reader or its
   deletion.

**Not yours, and not to be designed:**
- b5-node is running on `node-config.ts`, `search-point.ts` and `NodeConfigEditor.tsx`.
- `candidate-search-point.ts::{nodeConfigs,authoredOutputSchema,authoredAnswerFields}` guard
  `ServedArm.resolved_params`, and splitting that reshapes round files, so it is W's. Name it only as W.

**Forks.** List any fork only the operator can decide, each with your recommendation, and decide the rest.

**Never:** edit anything or make a paid call. Measure with `git grep` and `wc` only.

**Done when:** `report.md` maps every derivation to its served field, its data line and its link.

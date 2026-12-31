# nx-docs: a reader understands the new round, from the README down

Base: `origin/base/roots84` (its whole history is the operator's collecting branch; not `release/next`, not `main`). Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md` and the `CLAUDE.md` of each layer you touch. Work on `arc/nx-docs`. This one lands BEFORE the release; words only.

**Why.** The engine changed: a round is one request. A writer reads up to 200 training questions with their right answers, thinks once, and writes the prompt's instruction whole; the new text then races the standing one on 40 questions no writer has read. It is the release's headline, and the operator says its documentation "is probably not yet done, which needs to be very clear".

1. **Read cold, as a stranger:** README, `docs/manual/01` to `05`, `docs/concepts/the-loop.md`, `scoring-and-memory.md`, `dispatch-hub.md`, `docs/methods/*`, `docs/operations/*`, the skills under `.claude/skills/potter-*`, `webapp`'s help texts. For each sentence about how a round works, what is read, what is raced, when a run ends, what it costs by default: true against the code at the base, or wrong. Numbers come from the shipped files (`assets/optimizers/potter/pipeline.yaml`, `assets/datasets/defaults.yaml`, `assets/free_tier.yaml`), never from memory.
2. **Mend them where they stand.** One owner a fact: `the-loop.md` explains the round; others say one line and link. The manual's first campaign walks through a round as it is now: what the person sees, what "no unread question is left" means, why a table of 100 rows ends after two rounds, what the goal step's three fields do (right answers, time, price), what the limit is and that a run stops before it.
3. **README:** its own commit, so it can be left out. Keep its shape, pictures, first line and tone; add the new round in the place a reader looks for "how", in at most five lines, plain words, no superlative, no figure we have not published. Alt texts that describe an older round say so ("an earlier version's round").
4. **Say plainly what is not shown:** a pipeline of several prompts writes one of them a round; the writer reads right answers, so those questions never grade anything.

**Must hold.** `gate.py --changed` green (instruction files have size limits; a skill or `CLAUDE.md` does not grow). No code edit; a string in code that is wrong goes into the report. Docs end no longer than they began, README aside.
**Report** (at most 35 lines): each wrong sentence found, old and new, by file; code strings that are wrong; what a reader still cannot find.

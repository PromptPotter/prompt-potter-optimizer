# rt-lay: a round of prompts laid out of a set of blocks, by the seed, without a model

Base: `d61fa2db72` on `origin/base/roots64`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/architecture.md` §0, `docs/specs/roadmap.md` (the line on a set of blocks), `docs/operations/datasets.md`, `promptpotter/application/optimizers/variation/`, `promptpotter/application/intelligence/earned_blocks.py`, `promptpotter/domain/pool.py`. Work on `arc/rt-lay`. Beside you: `rt-draft` (owns `cycle_acts.py`, `command_payloads.py`, `domain/change.py`, `domain/opt_search_point.py`, `domain/records/rounds.py`, the round gate): edit none of its files; where the root sits in one, say in the report what it needs there.

**Why.** A campaign can name a set of blocks (short pieces of prompt text, each for one field) and a child can take a block or two as its donor. That is right for improving a prompt. It is wrong for finding out which of several hundred blocks help at all: there every prompt should hold many blocks, every block should be asked equally often, and no result may steer what is drawn next.

**Build**, as a setting of what draws a donor out of a set today, not a second mechanism beside it:
1. A candidate is the start's prompt with drawn blocks laid into its open fields: for each field up to a number the setting names, never the same block twice, each place free to stay empty with a stated weight.
2. **What is drawn: the block with the fewest answers so far**, among those of the field whose names this dataset can fill (`Bank.names_on`), ties and order by the run's seed. The count may look only at how many answers a block has had, never at how they came out, and it goes over every dataset the campaign asks.
3. No model writes: a round can be made of such candidates alone. No candidate is stopped early, none is adopted, none is made from another. Look first which settings already say each of these, and use them; say in the report which one was missing.
4. Every candidate's record names its blocks in order, so the effect of each block can be read off the filed answers. No new file.

**Must hold.** With the setting off: what every step is sent and what the loop decides, equal byte for byte; `behaviour_keys.json` unmoved. A resume draws what the run would have drawn.
**Prove it offline** with a made-up set of 60 blocks in five fields, some of them fillable on half of the datasets only: answers per block, smallest and largest, over 40 rounds; the same after a cut and a resume. Show the settings of such a campaign as one file, and what a run of it prints.
**Size.** `promptpotter/` at most +70 lines net. If it does not fit, stop and say where it goes over.
**Rules.** One commit. No line in `CHANGELOG.md`. No new test unless a loss is silent and cannot be undone; the author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). The repository is public and ships no set of blocks.
**Report** (at most 50 lines).

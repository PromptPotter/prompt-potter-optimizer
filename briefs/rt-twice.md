# rt-twice: what is still written down twice, and one word for one thing

Base: `origin/base/roots75`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/architecture.md` §0, `docs/specs/backbone-v2.md` (its three laws), `docs/decisions.md` § 0005. Work on `arc/rt-twice`. Beside you `rt-said` works in `application/datasets/`, `application/commands/launching.py`, `application/bench/node_context.py`, `application/variation/`, `infrastructure/` and the CLI's `ab` and `edit-rows`: leave those files alone, and leave `assets/optimizers/` and `application/optimizers/potter/` alone, a paid test reads them.

**Root 1: a fact has one home.** Known doubles, each to be read first and closed at its root, or shown in the report to be no double:
- `domain/command_kinds.py`: `CommandKind` spells again what its `Row` columns say.
- `domain/pipeline_schema.py`: `ParamFacts` and `NodeConfigParam` carry the same facts of a setting.
- Then look yourself, `domain/`, `presentation/` and `webapp/lib/` first, for two tables, two unions or two functions that must be edited together whenever one changes: the largest first, at most five more, none that needs a new layer to join them. A served type the page also declares by hand counts.

**Root 2: "hands-on" is the word.** The operator chose it for what the code and docs call babysat, babysit, a babysit act or edit: a person's own hand in a run that would otherwise go by itself; the opposite is "hands-off". Change every sentence, docstring, comment, name of a value (`SteerOutside`'s `"babysat"`) and word on the page and in the terminal. NOT the right `campaign.babysit` itself, its constant or anything an account's file holds: accounts survive every upgrade and hold it. Where a sentence names the right, it stays spelled as filed. Say in the report the one line that would rename the right too, and what it breaks.

**Must hold.** `offline_run.py` on base and tip identical, digests and requests; the served contract moves only where root 2 renames a value, and the page moves with it. Every door still says the same thing.
**Size.** `package_lines` ends at least 60 below the base, or say in the report which double you expected and did not find.
**Rules.** At most two commits, one a root. No line in `CHANGELOG.md`. `tests/journeys/` and `scripts/offline_run.py` hold your judge: do not touch them. No new test. The repository is public: a weakness somebody could use against others that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 40 lines): each double, its one home now, lines saved; the words a person now reads, before and after; what you looked at and left, and why.

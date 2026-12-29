# rt-ended: L4 scores what a run ended on

Base: `e190e1e674` on `origin/base/roots59`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/concepts/l4.md`, `promptpotter/domain/l4/proxies.py`, `promptpotter/application/inner/tasks.py`. Work on `arc/rt-ended`.

**Root.** An outer seat is scored on `held_out_lift`, the mean over the round budget of the standing prompt's lift on the held-out rows (`BenchCurve.area`). So each inner run pays a held-out pass for every prompt it adopted, a third of an L4 bill. On 80 recorded runs of one crossed test, the lift of the LAST prompt alone told the versions apart better (sum of squared t less its chance 31 against 22) at 80 % of the price: 1.8 times as much per cent spent. The operator's decision, 2026-12-29: L4 scores a run by the lift it ended on.

1. **One term.** `held_out_lift` becomes the lift of the prompt the inner run ended on over its origin, on the held-out rows, paired by row and with the band a paired read has (`BenchCurve` or the bench's own reading holds the rows: use what is there). `held_out_final_lift` is then the same number: it goes, with its fact, its binding and every reader. A run that adopted nothing ended on its origin: a lift of 0 that was measured, never a missing one, and no second pass is bought for it.
2. **One pass.** `family.yaml` lays `bench_trigger: at_end` for the seats; `_unreadable_geometry` refuses `manual` alone (nothing is read then), and no longer asks for two rounds or more if nothing needs them. Say what the outer campaign's own `bench_trigger` needs and leave it if the adoption curve of the OUTER run is read somewhere.
3. **The area stays where a comparison draws it** (`evidence/`, the dashboard's curve of a user's run): check each reader of `BenchCurve.area`; if L4 was its only one, it goes whole, with its docs.
4. **Words.** `l4.md`, `verdict-resolution.md`, `family.yaml`'s comments, `spawn.py`'s and `sample.py`'s lines, the skill `/potter-self`, the roadmap: each says "the lift it ended on". The comment on the score's window and on the width of the area follows.

**Must come out smaller:** no new module, type or term. Net lines of `promptpotter/` below the base, with the count.
**Keys.** Every banked outer seat is measured again; say which digests move. No inner decision moves: show the decision traces of the straight offline runs equal to the base.
**Show** with the offline L4 leg: a seat that adopted twice, one that adopted nothing, one floored: the passes each bought before and after, and the outer score of each; the same seat's `bench_rows` as banked.
**Tests.** No new one unless a loss is silent and cannot be undone. `tests/journeys/`, `served_leg.py::INVARIANTS` and the `Leg` rows are not yours to change: if one says the area, name it in the report with the line you would write.
**Rules.** One commit. No line in `CHANGELOG.md`. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 40 lines): what went, the passes before and after, the digests, lines + and −.

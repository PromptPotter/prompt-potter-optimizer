# b10-book: a door reads the money once (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `9609a2577`.

**Why.** This is the §05 row "A round recounts the spend book per send" (read it). In `tests/test_archive.py::line`'s
build there are 1,855 `money_on` calls over 110 sends.

**Decided.** No read is shared across doors: one read across doors would be a second fold beside `LedgerIndex`, and it
would miss another process restating the reserve. Inside one door call no read can legitimately differ, since every
door is a plain `def` with no await. A single read is the consistent snapshot. Read at BASE, in
`infrastructure/llm/spend_book.py`; re-check each line:
- `_spent`, `_out`, `_count`, `_left`, `_past_cells` and `_filed` already take `money`. What stands:
  - `_spent` (`:293`) calls `cycle_money` itself.
  - `_room` (`:409–411`) fetches `_money()` and then reads the share's and the host's `_left`, so it reads up to two
    `cycle_money`s. The two can disagree on the same moment.
  - `_refusal` (`:550`) re-reads `_money()`, `_count`, `reserve_is_own` (`:546`) and `self.reserve` (`:549`).
  - `refuse_unless_room` (`:508`) reads `self.reserve` in `refuse_unpriced` (`:526`), then `_room`, then `_refusal`.
  - `hold` (`:436`) reads `draws_on` (`:624`) and `_money()` at `:447`, which feeds only `_past_cells`. Then each
    level's `refuse_unless_room` reads again.
- **The shape.** Each public door reads `money = self._money()` and `on = cycle_money(self.metered_on)` once at its
  entry, and passes both down through `_left`, `_count` and `_spent`:
  - `_room` reads once for both of its `_left`s.
  - `refuse_unless_room` reads once and hands the pair to `_room`, `_refusal` and `refuse_unpriced`.
  - `reserve` and `reserve_is_own` read `money.holds[...]` off the fold they are handed.
  - `hold` reads once and reuses the pair for `draws_on`; `draws_on` takes the fold.
  - For `hold`'s other levels (`_levels`): a level on the same charge book reuses the fold, and a level on another
    book reads its own once. Say which applies, naming `charges.path`.
- The public doors keep their signatures. Only the private helpers gain a `money`/`on` argument.

**Links.** One commit.

**Done when:**
- In a cProfile of `line`'s build, `money_on` calls per send are at most 6. Name the before and after totals.
- `git grep -n "cycle_money(" -- promptpotter/infrastructure/llm/spend_book.py` names the door entries only, never
  `_spent`.
- The §05 row closes.
- `promptpotter/` nets zero or negative, the full gate is green, every leg reads UNMOVED, and the digests are equal at
  base and tip.

**Owns:** `infrastructure/llm/spend_book.py` alone, and the facts that read its private helpers.

**Data.** None.

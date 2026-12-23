# r16m: a seat is bounded by its asker's book alone

**ROOT: R16** (`docs/specs/code-debt-cleanup.md`) · *One book; a hold is what the node's declared caps can spend; a door
reads money once.* This chain's part: **a spawned run holds the limits its own config declares, and nothing copied off
its spawner.** Every send of a nested run is already admitted against every book enclosing it
(`spend_book.py::SpendBook._levels`). Its admission also copies what the spawner has left at that instant into a ceiling
of the run's own (`money_admit.py::admit`, `Spawned.room`): a second bound on the same money, frozen at one moment, and
the only door through which the asker's cap and its siblings' open holds reach the seat's prompts.

**Why it lands before the kept seats are bought:** it moves the requests a seat sends under a capped outer, and with
them `behaviour_keys.json`'s `estimator`, which keys every outer L4 row (`inner/spawn.py::_identity_config`).

**One link [B; no L, no step].** Model: Opus. Chain id `r16m`. Push only `wip/r16m`, `arc/r16m`, `out/r16m-report`. No
paid call, no xdist, no WSL gate. **BASE:** `origin/land/b2` at your claim, after a fresh fetch (`origin/release/next`
once it contains it). `land/b2` is ahead of `release/next`: `common.md`'s ancestor check is waived for it, so check
instead that `2a7ecf5d0` is an ancestor of `<BASE>`. Start with `git checkout -B arc/r16m <BASE>`; if `origin/wip/r16m` exists, continue from it. Every
def and count was read at `2a7ecf5d0`: the def is the cite, a line a hint. Recount.

**FILE SET** (any other file is a cut):
- `promptpotter/domain/money_admit.py`: `Spawned.room`, `admit`'s spawned branch and docstring, `LaunchAsk.spawner`'s
  comment.
- `promptpotter/application/jobs/launcher/admission.py`: `spawned_of`.
- `promptpotter/infrastructure/llm/spend_book.py`: `SpendBook.prices_sends` alone.
- `tests/rules/test_money_admit.py`: the one `Spawned(...)` construction, and its `Amount` import if nothing else reads
  it. A rewire, named in the body.
- `docs/concepts/l4.md`: the `budget.tokens` bullet, one clause.
- Generated, by their scripts: `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `scripts/complexity_ledger.py::BASELINE`. You commit your own; the lander regenerates each over the merge.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test, no judge hunk.** The proof is the probes (throwaways, printed, never committed), `gate.py --changed`,
   and at the tip `python scripts/gate.py --against <BASE>` and `python scripts/offline_run.py --digests`.
2. **No designed red** at BASE. A red there stops you, named. BASE's full gate was still running when this was written:
   confirm it ended green.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md` and `code-debt-cleanup.md` ride your report.
4. **Never opened:** `optimizers/`, `bench/node_context.py`, `optimizer_contract.py`, `scoring/turns.py`,
   `inner/spawn.py`, `maintenance/steps.py`. A fix in `budget_state` or `spend_cap_usd` is the patch: the ceiling they
   read must not exist.
5. One commit naming `r16m link 1`. Save a `wip:` commit to `wip/r16m` as soon as the edit compiles. The co-author line
   names your model.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| not landed | `git grep -c "drawn.room" <BASE> -- promptpotter` | `domain/money_admit.py` 1 |
| one maker of a `Spawned` | `git grep -n " Spawned(\|return Spawned(" <BASE> -- promptpotter tests` | the class itself; `admission.py::spawned_of`; `tests/rules/test_money_admit.py` |
| the send is bounded without it | `git grep -c "in self._levels(" <BASE> -- promptpotter/infrastructure/llm/spend_book.py` | 3 (`fits`, `_reading`, `refuse_unbounded_replay`) |
| the prompt's one read | `git grep -c "spend_cap_usd()" <BASE> -- promptpotter/application/optimizers` | `panels.py` 1 |
| the seat's budget as declared | `git show <BASE>:research/datasets/promptpotter-self/family.yaml`, `panel.inner_campaign` | `budget: {rounds: 4}`, no money axis |
| the nested world is capped | `git grep -c '"usd": 1000.0}, determinism' <BASE> -- scripts/offline_run.py` | 1 (`l4_world`) |

## Symptoms at BASE
1. **A seat's prompt states its asker's money.** `admit` lays the spawner's room over the seat's declared budget
   (`within`, `:611-615`); that is the seat's share (`:617`), its claim, its book's `allotment`,
   `BenchBounds.spend_cap_usd`, and then the `budget_state` panel (`panels.py:888-894`) of `l1_generate`, `l1_critique`,
   `l2_context` and `l3_plan`. The committed home `tests/edges/step_homes/88d7a519e9b05eae/.inner/` holds two inner
   campaigns of one outer: one prompt reads `spend $0.00 of $1000.00`, the other `spend $0.00 of $999.99`.
2. **So a hold's size and timing move what a seat sends.** The room is `book.left(money)`: the ceiling less what is
   counted and less every hold open at that instant. The arms a seat proposes answer a prompt carrying it. The seat's
   key (`domain/l4/cells.py::cell_key`) reads neither the cap nor the room, so two different instruments share one key.
3. **A seat keeps for life the room its siblings left it for a moment.** The share is a claim nothing re-reads when a
   sibling's hold closes. Four seats run abreast (`max_cells_in_flight=4`): one admitted while the others hold most of
   the room stops on that figure with the outer's money unspent, and its refusal stops the outer
   (`inner/spawn.py::inner_end`).
4. **The code says otherwise.** `inner/spawn.py:97`: "An inner cycle's budget is ROUNDS, never a spend or token cap".
   `offline_run.py::BehaviourTrace.inner_half`: "never the outer that asked".

## Decided (build it, never reopen it)
1. **A spawned run is admitted at its declared budget.** In `admit`'s spawned branch, `admitted = ceiling = declared`.
   `spent`, `room` and `within` go. The `spawner_ended` refusal and `reserve, spawned = Budget(), drawn` stay. A money
   axis a seat's own config declares still binds it: that one is the seat's value.
2. **`Spawned` loses `room`,** and `spawned_of` its `book.left(money)`. The field is deleted, never carried unread.
   `_lowest` stays (`clamped` and the tier read it).
3. **`SpendBook.prices_sends` asks the books enclosing it too.** Its one reader, `llm/base.py::hold_ceiling`, raises an
   unreachable price list as an outage where a USD limit binds. At BASE a nested book answers off the copied share;
   without it the list would read as "no rate bounds this call" and the root would refuse the send `NO_RATE`. True where
   this book bounds USD or `self.enclosing` does, by one recursion. No second def.
4. **Nothing else changes.** `fits`, `reading`, `hold`, `refuse_unpriced` and `refuse_unbounded_replay` walk the levels.
   `exhausted` stays the book's own: a nested run whose root is spent ends on its next send's refusal, in the same stop
   reason, and its scoring phase launches nothing (`affordable` reads every level).
5. **`l4.md`:** the outer's `budget.usd` bounds each seat's every send through the outer's book; a seat states no money.
6. **Test ruling: none.** With the field gone nothing carries the room, so no value is left to pin.
   `tests/edges/test_account_spend.py::test_an_outer_whose_inner_sends_pass_its_ceiling_halts_at_it` already holds the
   bound this relies on, and stays green unedited.

## Probes (BASE → after)
1. `git grep -c "drawn.room\|room: Amount" -- promptpotter/domain/money_admit.py`: 2 → nothing.
2. The nested L4 leg's home, inner runs apart from the outer: lines matching `· spend ` in its cycle ledgers. Inner: a
   count → 0. Outer: unchanged and above 0.
3. **The asker no longer reaches the seat.** The nested leg twice, its outer's `budget.usd` changed between them (both
   far above its bill): the two `inner_half()`s. BASE: differ. After: equal.
4. **A seat outlives a sibling's hold.** Through `admit_job`: an outer book at $1.00 with a sibling hold of $0.95 open; a
   seat admitted; the sibling released; the seat sends $0.10. BASE: refused at its own share. After: admitted. A send
   past the outer's room is refused on both.
5. **The kept seats' own shape, end to end** (offline, throwaway): an outer capped low enough to run out inside a seat
   that declares no money. BASE and after: the seat ends `SPEND_BUDGET`, no outer row is filed for it, the outer stops
   `SPEND_BUDGET`, and a raised cap resumes it. After: the seat's stop is worded by the root's refusal
   (`run_stop.py::budget_cut`), never "the cycle's unbounded share".
6. A nested book under a USD-capped root, its price list unreachable: `hold_ceiling` raises on both. Under an uncapped
   root it answers `None` on both.

## What moves
- **B: the `estimator` and its corpus**, by the inner requests alone. It keys the outer's identity, so every banked
  outer L4 row, a pilot's included, is asked again: say so in the report. The optimizers' `fingerprints` hold (no
  straight draw is nested); one that moves stops you.
- **L, T, P / SC hold; no step is owed.** A claim or a stop filed with the old share still reads (inferred: no shape
  changes).
- **Readers of a seat's share,** now unbounded where its config names no money: `served_dashboard.py::_allotment` (the
  inner cycle's caps), `session.py::run_stop_record` (`StopSpend.share`), `opening.py`'s `share=held.share`, and a
  resumed seat's claim. Open each; none needs an edit (inferred).
- **Legs under `--against <BASE>`:** requests move on nested L4 legs' inner runs alone, by the deleted ` · spend … of …`
  and nothing else in the text; print one diff. Their decisions are expected unmoved, since the offline world's replies
  do not read the money (inferred, not run): name any that move. Raw and derived files move there by the claim's bound
  and the inner dashboard's share. Every other leg reads `UNMOVED`.

## Stop-if
- An inner request moves by anything but that text; a leg with no nested run moves; L, `SERVED_CONTRACT` or a
  fingerprint moves.
- A nested run sends past its root's ceiling where BASE refused it (probe 4's second half).
- The change needs a file of house rule 4, or `prices_sends` has a second reader.
- A reader of an inner run's share exists that the census misses: `git grep -n "allotment\|\.share\b" -- promptpotter`,
  each placed in the report.

## Overlap, by def
- **r16h** (running): shares no def. In `spend_book.py` it owns `Booked` and `Admission`; you own `prices_sends`.
- **r16f** (running): its brief lists `admit` as read, never edited, and also gives link 4 every `NOTHING_METERED` read of
  `money_admit.py`, one of which is `spent = …` in `admit`'s spawned branch. You delete that line: the second to land
  keeps the deletion. In `spend_book.py` its defs are `_spent`, `count`,
  `file_replay` and `_refusal`, never `prices_sends`.
- Both briefs say "never beside r16m". That was the wait chain (a send's hold named by its wait), which this chain does
  not build: **you wait on no chain.**
- **E2, lv1, i2, r19d** regenerate `behaviour_keys.json` too: the last to land regenerates, nobody merges it.

## Report
As `common.md` says, and: the census; each probe at both; one inner request diff; `--digests`, the estimator and L at
both; `--against <BASE>` per leg.
**CHANGELOG** `### Fixed`: "In a self-optimization run, an inner campaign no longer sees or inherits what was left of the
outer run's budget when it started. The outer cap still bounds every call."
**Ledger, for the lander.** The fault had no row. If one is filed before you land, under § R16, strike it whole:
- **A seat's ceiling is what its asker had left when it started** (chain r16m): `money_admit.py::admit` lays
  `Spawned.room` over a spawned run's declared budget, beside the enclosing books that bound its every send; `budget_state`
  prints it, so a sibling's open hold moves a seat's requests and no key says so. Root: a spawned run holds its own
  declared limits. **Re-test:** two outers differing only in `budget.usd` give their seats equal requests.
**Symptoms, never fixed here:** the row "A run passes its ceiling with no overshoot served" names a wrong root. The share
admits one send of any bound while any room is left (`spend_book.py::_admits`, by design), so no call passed its hold;
what is wrong is `docs/operations/persistence-and-state.md:103`, "no ceiling is ever passed".

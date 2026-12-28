# When an answer is graded, by which formula, and where the grade stands

Read at `5bebd662bb` (`the tree read`). No tree was edited. The change exists as a sketch laid over the tree **in memory** by a script (`paper.py`):
each old text must stand exactly once, so the line counts below are counted. `ruff check` and `ruff format` pass on it (import order aside,
which they cannot judge on a scratch copy). An offline campaign and a fork ran on it. **Not done:** type check, tests, gate, offline legs.
Scripts and three patches are in (local scratch) (scratch, may be cleared).

**Verdict: build it, as one landing. Engine code +90 / −131 = 41 lines fewer**, 3 functions and 13 parameters fewer. All three faults go, and
a fourth one found on the way. Part A is −28, part C −13. Part B (the fork) is ±0, so it does not stand by its own size and goes only with A.

## 1. The root in one sentence

A filed row says which answer was graded, but not which grader's replies its grade had to do without, and a comparison asks the campaign's
first run for the formula instead of the run that holds its line; so each read makes the grade again from whatever stands today.

A grade is made of three things: the answer, the formula, the grader's replies. The first two have an address. The third moves: a failed ask
keeps nothing, and the same request asked later (another prompt, a resume, another campaign) files a reply under the same key.

## 2. Census

**Makes a grade** (all through `Evaluator.grade`, `domain/evaluator.py`)

| Where | When | What it reads a lost ask as | Files |
|---|---|---|---|
| `walk.py::Walk.take` | the row's turn, all its asks back | lost, in the provider's words | the row's ledger line |
| `closed_rounds.py::walked_rows` | every later read, 7 callers | **whatever stands today**, unless its caller says otherwise | nothing |
| `node_context.py::_bind_origin` | round 0's end, for a formula that averages over the origin | today | the bound value |
| `compiler.py::_row_binder` | the same moment | today | the bound value |
| `search_point_scorer.py::reread_cells` | a budget ends a round | today; nothing was asked | nothing |
| `measurement_log.py`, twice | the page of one answer, the page of a whole dataset | today | nothing |

- **Who reads through `walked_rows`:** 22 call sites (7 direct, 2 `walks_sheet`, 4 `LineCells`, 6 `closed_rounds`, 3 `closed_round`): round page,
  round file, curve, held-out score, re-check, noise floor, overlap, comparison, resume, export, terminal.
- **Only 2 of the 7 direct callers always say what was lost** (`_with_rows`, `_cycle_cells`), off a field a round's close alone has
  (`RoundClosedRecord.unanswered`). A third (`_walked_arms`) says it on one of its calls. So one closed round can read two ways: its own page
  and the curve are steady; the comparison, the re-check and the dashboard's rates on picked samples (`LineCells`) are not.

**Picks the formula**
- By the cycle itself: `resolved(stores, at)`. Every page of a run, its resume, its held-out score.
- By the campaign's **first** cycle: `head_to_head.py::comparison_grader`, `head_to_head.py::_read`, `read.py::_Located.graded`, and the check
  a new root passes before it joins a comparison, `mint.py::_refuse_unalike`. The held-out rows these compare are read off the **live** line.
- By a lens: `mask/load.py`, on purpose, and told as such.

**What could be shown**

| Fault | Shown how | Result |
|---|---|---|
| 6, a final score still moves | script, 4 made-up rows, one ask lost | 1.0 over 3 rows; after the late reply **0.75 over 4**, same pass, same address |
| 3, a comparison after a fork | offline campaign through the real entry, then a rewind at half the fitness | own page 0.1, **comparison 0.2**, under the old formula's name |
| a reply inside a round | script for the read; the whole race by reading only | the race had no score for prompt A; the read that feeds the election gives it 1.0, after B asked the same request |
| **new:** a rewind that keeps rounds under a changed grading model | offline campaign, then the fork | allowed today; kept round 0 has **0 of 4 rows scored**, since nobody asked the new grader |

The race itself is sound: a row is taken in turn order once its asks are back (`Walk.head`, by reading). Only the read after it is wrong.

## 3. The one shape

**What a grade lacked is a fact of its row, as "replayed" already is.** `MeasuredCell.cached` is stamped by the walk before the grade and stands
in the row's address. The lost asks go the same way:

    class MeasuredCell:                              # what a formula reads
        cached: bool
        lost: Mapping[str, str] = {}                 # each grader request that got no reply, in its provider's words

    class WalkedCell(NamedTuple):                    # the row's address; was a bare triple
        key: str; answer: str; replayed: bool
        lost: tuple[tuple[str, str], ...] = ()

- **Where a grade is made:** at the row's turn. A later read stamps `cached` and `lost` off the address and gets the same grade.
  `Evaluator.grade(facts)`, `asks(facts)` and `sheet(facts)` lose their second argument.
- **Its address:** the one every close and every pass already files (`cells: list[WalkedCell]`). Nothing new to file, so held-out score,
  re-check, noise floor, overlap, race and election are all final at once. The provider's words come with it.
- **A late reply:** changes nothing filed. A held-out pass that reads (its gaps within the tolerance) stands as it is, for good. One with too many
  gaps to read is sent again as today (`line.py::_answered`): answers and the late reply replay free, and a **new** pass is filed.
- **The archive** never holds `lost`: the answer is filed before the walk stamps it. "Rows are facts, never grades" stands.
- **A campaign has one formula, its live line's.** All of its runs and prompts are read under it in a comparison; one method says it
  (`campaign_store.line_cycle`). A campaign with another formula beside it is refused by the rule that stands (`graded_apart`).
- **A fork under another formula:** kept rounds are read again under it, free. If it asks a grading model something the kept rounds never
  asked, it may not keep them: `Resolution.asks_as` already refuses that for the reply form, now for graders too. The page that previews a
  formula shows it without a change, since it reads the same answer.

**Set against**

| Other shape | Why not |
|---|---|
| Read the grade off the row's ledger line, never make it again | A formula that averages over the origin is graded again when round 0 ends, and a lens or comparison needs another formula: two ways to a grade instead of one. A line also drops part of the answer |
| File the failed ask as the reply | The shortest. But one provider outage would leave those rows without a score for good, for the whole account |
| A field `unanswered` on every pass (the ledger row's own proposal) | The same fact in four places, and each reader must still pass it on: today's fault, repeated |
| A store of grades by (answer, formula) | A new store against the rule that rows are facts, and it must know when a reply lands |
| Grade each run by its own formula in a comparison | +41 / −25, and two runs of one campaign could then not be compared. One formula for the campaign is ±0 |

## 4. What goes, what comes

| Part | Engine | Functions | Types | Fields | Parameters | Files |
|---|---|---|---|---|---|---|
| A. What a grade lacked is in the row's address | +65 −93 = **−28** | −3 | +1 | +4 | −13 | 14, and 1 test helper (+1 −1) |
| B. One formula a campaign; a fork keeps what it can read | +19 −19 = **±0** | +1 | 0 | 0 | +2 | 9 |
| C. A read that waits for a reply is not kept in memory | +6 −19 = **−13** | −1 | 0 | −1 | −2 | 5 |
| **Whole** | +90 −131 = **−41** | **−3** | **+1** | **+3** | **−13** | 22, and the helper |

**A, whole:** `CellSheet.said_by` with its inner function (13 lines), `CellSheet.unanswered` (3), `RoundClosedRecord.unanswered` and its builder (3).
**A, inside others:** the `failed` argument of `Evaluator.grade`, `asks`, `reads_cell`, `asks_cell`; `unanswered` of `sheet` and `walked_rows`;
`elected` of `_walked_arms`; twelve places that unpack the triple read it by name. **A comes:** the type above, the field `lost`.
`_bind_origin` needs no edit and `_row_binder` only drops its empty argument: both pass the row's facts on, which now carry it.

**B:** four pickers ask `line_cycle` instead of `root_cycle` (+2 lines); `Evaluator.sending` holds each grading part's id instead of its name, so
`asks_as` compares it on the line it has; the refusal's sentence covers both cases (−2).

**C:** a kept read that waits for a reply is signed today by listing the whole reply store. After A and B only a read under a
grader its run never asked can still wait: the dataset page, a lens, a left-behind run beside its fork. It is made again instead.
`LLMReuseCache.signature` (6 lines), `_Answer.awaited`, `derived(replies=)` and its three callers go. C is right only after A.

Beside the code: 12 lines of the ledger go, one line of `evidence/CLAUDE.md` and one description (`read_inputs.py::graded_by`) are reworded.

## 5. What moves

- **Landing key:** once. Measured on the sketch: the three ledgers, the archive's cells, one command, one table. It goes with this wave's reset.
- **Treatment, formula ids:** the formula ids are the same before and after (measured on two). The treatment's inputs are not touched (by reading).
- **Behaviour keys:** expected none. The fence is the gate; I did not run it. A leg with a grader that fails once could move.
- **Decisions:** only where a grader's ask was lost and its twin answered in the same round. Then the election now reads what the race read.
- **Requests, cost:** none more, none fewer. No read sends. A pass graded again pays no grader for a reply that is held.
- **Ledger size:** three characters a row (`,[]`) in each close and pass; the words only on a lost ask.
- **Speed (measured, 3,199 replies held):** listing the store takes 21 ms for **each** kept read that waits. Grading takes 0.7 ms a row, so a round's
  20 rows cost 14 ms again. C is quicker for small sheets and full stores, slower for one large sheet (200 rows: 137 against 21 ms).
- **Served contract:** one description. No field, no value.

## 6. What a user notices

1. **A held-out score stays as it was made, also when a lost grade arrives later. Yes?** Recommended: yes. Today the number changes silently.
   The price: a score that reads with one row missing keeps that gap; only one with too many gaps to read is filled later, free.
2. **After a rewind under another formula, the comparison shows the campaign under the new formula, and names it apart from campaigns still on
   the old one, with no verdict. Yes?** Recommended: yes. Its budget, stopping rule and models in that table are then the live run's too.
   A new root may join only if it is graded as the live run is.
3. **A rewind that keeps rounds is refused when its formula asks a grading model something new. Yes?** Recommended: yes. Today it is
   allowed and the kept rounds lose their scores. The way that works stays: fork from the start, answers replay free, only grader calls cost.

## 7. The rows

**Closed (12 lines of the ledger):** a pass outside a round graded on today's replies · a grader's reply inside a round · a comparison reads a fork
through its root's evaluator.

**Not closed, and why**
- *A grader's second ask near a cap depends on timing* (R16): it is about the order in which asks take money, not about the grade. It stays there.
- *A connector's terms have no `on_error`* (R32): what an errored answer is worth is the connector's to say. Stays.
- *A part grading one field files the whole reply's span* and *a gold one field is matched against* (R28): both are about which text a matcher was
  handed. One shape would serve both, but it adds code. No shipped formula hands a matcher one field (the one that reads fields uses `same`,
  which files no span). **I would strike both** until a dataset needs it.
- *A lone model's one answer is graded as a ranking* (R28): real, since the shipped defaults carry `node_recall`. It is one condition in
  `fitness_fold.py::cell_record`, the rule `matchers.py::backend_rank` already has. Fix it with the next change in that file, not here.

**I would strike as not worth code:** *a formula's proof is skipped in two cases* (R32). With no bank there is no start. The other case is a part that
waits for the origin's average; it can fail only after round 0, and those answers replay free once the formula is corrected (by reading).

**Left as it is, on purpose:** the page of a whole dataset grades its pool on today's replies. It belongs to no run and files nothing.

## 8. What would make me stop the build

- The whole is not below zero after the type check and the tests, or A alone is not.
- A leg without a lost ask changes a decision or a behaviour key: then the address is not the only thing that moved.
- A formula gives another number for a row whose asks all came back.
- Some reader needs to know that a reply landed **after** a pass. Then the late reply is a fact of its own, and this shape is too small.
- The answer to question 2 is no: then the comparison half of B (+2 lines) is dropped, not repaired, and fault 3 stays open. The refusal half (−2),
  A and C stand without it. A and C alone are −41 as well (counted).

**Order:** A, C, B in one landing with this wave's reset, before any run the operator wants to keep. **First check to write, if any:** none. The one silent loss
here, a filed score that moves, is what the shape makes impossible.

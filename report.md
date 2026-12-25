# sc8: commits 9 to 14 of the second laying

Checked `origin/regroup/2026-12-25-check2` (`040ed82a7`), commits 9 to 14 (`747e9a605` .. `dfe9a5960`). Nothing was changed by hand.
**Every commit stands on its own: no code fault, no red test.** What is left is text: five texts to move or trim, three messages
and one list line that say something untrue. `arc/sc8` (`cc30ec289`) holds the checker's relaid commits.

## Faults

The checker found none (`faults.json` is `{}`): ruff, import, mypy, page types, hook and subject pass on all six. The rows below are from reading.

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 9 | `code-debt-cleanup.md` § R32 (and its table row) tells of later work: e2b's crown, race stops and elections as texts (11, 16), lb1's closed label set (26). Its counts are the end's: P-kinds "3" is 50 here and 3 only from 12; P-readers "0" is 18 at 9 to 14 | the section was laid whole at its end state | lay R32's status and counts with the last commit that makes them true, or split them over 11, 12, 16 and 26 |
| 9 | CHANGELOG, Events: "a stream resumes on `since` alone" | the `landing` cursor left the code in 2 | move that half-line to 2; `evaluator_bound` stays |
| 12 | CHANGELOG: "Formulas read more" lists `field`, `keys`, `same`, `average` and generators (they came in 4), `median`, `keep` (9); "takes more names" lists `lift` (11), `median` (9), `average`, `field` (4) | one list line for four commits | give each name to its commit; 12 keeps "a model call is a function too" and `model` |
| 12 | CHANGELOG: matcher plugins move to `promptpotter.functions` | the entry-point group is renamed in 4 (`matchers.py::ENTRY_POINT_GROUP`); 12 adds the refusal that names the new group | move the line's statement of the new group to 4; judge plugins stay in 12 |
| 14 | `decisions.md` cites a measurement "on an unlanded build" | tells of a state outside the history | drop the clause, keep the numbers |

Counts are occurrences of each probe's pattern in `promptpotter/**/*.py`, not `git grep -c` lines.

## Messages to mend

- **9**, body: "Formula, matcher, judge and settings share one identity" is not true of the judge until 12 (`judges:` is still a separate block, keyed by `JUDGE_INSTRUMENT_KEY`). Say: "Formula, matcher and settings share one identity, and changing a part re-reads only what it decides."
- **13**, body: "renaming an outer row no longer buys its cells again" is no change. `Seat.pin()` already left `id` out in v0.9.2, and two seats differing only in `id` pin alike at 12 and at 13. Say: "Declaring a lever buys no cell again."
- **14**, body: "A cell's cost, tokens and time come from one read of its lines": I found no such change in the diff (searched whole, read in most parts, not all). Say: "A step's cost and tokens are unknown where its reply gave none, and what a cap has left is unknown where its count is."
- Optional: **11** could add "CAPO's cut, GEPA's gate and LEVI's descriptors are formulas too"; **12**'s "The separate judge registry is gone" tells of the state before; **10**'s "a paused round" is vague.
- The subjects of all six are true.

## List lines to mend

- **10, not true.** The envelope is internal (`read_params.py::ReadEnvelope`): JSON answers got no new outer shape, and v0.9.2's refusals already carried a code. Say: "over MCP a host lists tools only, no resources; an export names the optimizer that ran; a run that adopted nothing counts as its origin".
- **9, true, but leaves out what is noticed first** (`MISS_COST_SHARE = 0.2` goes). Say: "grading is one `evaluator:` map the page's sliders can write; a dataset saying `scoring:` is edited once; wrong answers no longer earn part credit".
- **11, 12, true.** Worth adding: to 11, that `length_penalty`, `bar`/`thresholds` and `descriptors` must be rewritten; to 12, that `judges:` blocks and judge plugins must be. **13, 14** true.

## Passing states

Added lines over 25 characters that stand nowhere in commit 47: 9 has 684, 10 31, 11 139, 12 93, 13 129, 14 144.

**Grew later, no change of the plan:** 9 `formula/compiler.py`, `domain/evaluator.py`, `fitness_fold.py` (11, 12, 16, 26); 10 `read_params.py::enveloped` (19); 11 `node_context.py::BenchParts` (18, 28); 12 `scoring/replies.py` (37, 43). 14 has no hunk of ten lines or more; its smaller lines grew too: `unread_replays_usd` (gone in 37), `_unknown` (18), the cap sentence in `persistence-and-state.md` (37).

**Laid only to be replaced:**
- **9, replaced in 40**: 9 reworks `pooled_band`, `level_band`, `level_of` and their neighbours, and 40, whose subject is the terminal, replaces them with `_part_level` / `role_level`. Cure: lay the `role_level` form in 9, with `test_fitness_fold.py` and `test_paired_reading.py`. This is the one worth doing.
- **9, replaced in 12 and 11**: the judge's plumbing (`filed_evaluator`, `evaluator_of`, the `_grading` cache) goes in 12; `cell_channels_of(fitness=)` and the edits to `descriptors.py` go in 11. Avoidable only by merging the commits; I would leave them.
- **13, deleted in 39**: the panels `multistep-wide`, `trec` and `multistep-gen` only lose `kind: seat` here. Avoidable only if 39 came first; harmless.
- **CHANGELOG**: the upgrade steps are renumbered in 11, 12 and 20, so long lines are laid again for a number. Unnumbered steps would avoid it.

**Another commit's subject:** the CHANGELOG rows above. In 11, the ledger row "A connector's terms have no `on_error`" is only loosely its subject; minor.

## Tests

At commit 14: `gate.py --only pytest` and `--only vitest` both exit 0. No red test.
All 139 `path::symbol` citations in added lines (CHANGELOG and generated files left out) resolve, apart from two that name runtime files (`campaign.json`, `dashboard.json`).

## Not checked

- That 11 is the commit whose upgrade refuses an own optimizer manifest: read from its CHANGELOG step, not from the landing code.
- Weaknesses of a running v0.9.2: I came across none in these diffs, and did not search for them as such.

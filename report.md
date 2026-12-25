# sc9: commits 15 to 20 of the series, each as it will stand

Series `040ed82a7` over `60157bdea`. The laid range, with its freshly written files, is `arc/sc9` (`dd87d3f73`). **One fault, in a generated file at commit 20.** 15 to 19 pass every check. No real fault of the end state was found.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 20 `88acc9b0f` | page types: `webapp/lib/served-values.generated.ts` does not fit the types of its own commit | The file at 20 is commit 47's, byte for byte (`d69edb5c1`). It lacks `RunStanding.lift` (goes at 40) and holds `fix_axis` (comes at 29), `regraded` and `host` (come at 41) | No text moves. Write the file at 20 with `gate.py --only served-values` |
| 20 | commit hook: `tsc` | Follows from the first: the checker's last try at another version stayed on disk | None of its own |

**Proof:** written anew at commit 20 by that gate check (51 s), the page types and vitest are both green.
**Take every generated file from `arc/sc9` except this one at commit 20**: there it is the ill-fitting version. 21 to 25 carry the same blob as 47, so expect the same fault there; I did not run them.

## Tests, at commit 20

- pytest: green.
- vitest: 1 red of 14, `components/candidates/__tests__/series.test.ts` "draws an unfiled cost unknown and a measured zero its own bar". It follows from the fault above and is green with the file written anew. No test too early, no code too late.

## Passing states

By script, added lines that stand nowhere in 47's tree: one hunk of ten or more (16, `scoring/formula/functions.py`, 11 lines), the first row below. The smaller ones I found while reading.

| Laid | Undone | What | How the plan avoids it |
|---|---|---|---|
| 16 | 28 | the `counted` argument ("the family counted") with `_shared_flips`, in `functions.py`, `race.py`, `compiler.py`, `node_context.py`, `optimizer_contract.py` | lay `read_field` in 16 without `counted`; or accept it, since 28 changes what the race hands over |
| 15 | 20 | the check `_names_a_cycle` on `CycleAddress`, replaced by `_address(...)`, which states its pattern | lay 20's form in 15 |
| 15 | 41 | `measurement_log.py::cells_scope` with its description, and the form of `workspace.tsx::followPointer` | lay 41's form in 15 where its names already exist |
| 17 | 18 | `arm.built_from or ()` in `l1.py`; 18 makes the field never null | move 18's `built_from` change before 17 |

All other later changes are growth, among them the start dialog and its words (20, then 38 to 44).

## Text that belongs to another commit

- **18 holds a feature it does not name:** a campaign files the bench defaults whole (`bench_defaults_pin` becomes `bench_defaults`), so an edited `defaults.yaml` no longer changes a campaign already started. The changelog says so only at 35. Give it its own commit, or name it in 18's body and move the changelog's "the defaults" there.
- 18 to 14: the null readings for old files go (`arm_unknown`, `RoundRemainder`, null `built_from` and `unpriced_parts`).
- 18 to 16: `target_prompt_chars` in `LEDGER_PIPELINE_KEYS`, which the race's text reads.
- 18, unsaid: L4's `inner_step_tokens` now counts replayed cost too.
- 19 to 8: `JobRegistry(capacity=…)` from a function to a number, in `registry.py` and its tests; 8 took out the throttle that needed the function.
- 15 to 14: the deleted ledger row "A cell's replay bound is read beside its row def".
- 15 to 9: the wording `;lens=score:` to `;lens=evaluator:` in `read_inputs.py`.
- Changelog lines laid in 20: `reset` (now `land-data --reset`) to 2; `compact-archive inventory` (now `archive-inventory`) to 19; the half of step 6 on a `refund` without `unpriced_parts` to 18.
- Changelog "or for a quote it cannot find", laid at 29, to 17.
- Ledger R28 "PARTLY · 3 rows", written in 20: two rows stand until 46, the third comes at 47. Write 2 at 20 and 3 at 47.
- 20 to 40 or 41: `criterion_reads` as one text, the dashboard's stamp, the config diff on every pair.

## Messages to mend

16, 17, 19 and 20 are true at their commit. Two are not enough:

- **15**, body. Untrue at the terminal, where the other verbs keep `--campaign` and `--cycle`, also at 47. Better: "Every route, page and command body about a cycle takes `<campaign>::<cycle>`, and so do `evidence` and `verify`; the terminal's other verbs keep `--campaign` and `--cycle`."
- **18**, body, add: "A campaign files the defaults it started with, so an edited `defaults.yaml` changes no run already declared. The cost is the one potter's optimizer reads." The changed figure stands only in that optimizer's text; no page or terminal figure changes.

## `series-list.md`, last column

| Commit | Verdict | Wording |
|---|---|---|
| 15 | untrue at the terminal | for API users: every run's route is `/cycles/<campaign>::<cycle>/…` and the old routes are gone; `evidence` and `verify` take that address |
| 16 | true | keep |
| 17 | true, not noticed first | potter no longer throws out a candidate for a wrong quotation, and you set how many rounds of transcripts it reads |
| 18 | untrue for a user | a campaign keeps the defaults it started with, and potter's optimizer reads the spend its limit really stops on |
| 19 | v0.9.2 pages already updated, on a two-second tick | `promptpotter read` answers whatever a page can, and a page shows a change at once, not up to two seconds later |
| 20 | true, but hides what is gone | a comparison is one start with several roots, which you can join, move, rename or remove later; `head-to-head` is now `new --root` |

Nothing in the range is a weakness of v0.9.2 to tell apart.

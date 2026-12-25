# sl2: the sliders say what a run is graded by; an upload keeps a fifth of its rows

Base `e6aa9a9d`, tip `arc/sl2`. Pictures: `pictures.html` beside this file. `wip/sl2` holds the same trees under commit messages that lacked the blank line after the subject; land `arc/sl2`.

**For you to decide.** In the usual upload the check-in model reads the first 10 rows to find the columns, so before any row can be held back. Once it has named them, about 2 of those 10 can fall among the kept rows. The same holds when a person changes the columns after a turn. Every later turn and the preview read the search side alone. The brief's rule does not close this; showing the first turn no answers, or keeping the rows it read in the search, would. I built neither.

## Commit 1, each red at base and green at tip
| What | Base | Tip |
|---|---|---|
| Dataset weighted by tokens 30%, slider to 50, then 0 | text `fitness * keep(tokens, 0.3, …)`, slider 30 | `fitness`, slider 0 |
| Mask of a pinned run scored with tokens 30% | tokens 0 | tokens 30 |
| Formula typed, slider moved before the answer | the formula is overwritten | the formula stays |
| Dataset whose text no slider writes | no control | Dials: one press writes `fitness`, the sliders stand |

The sentence "the part elections read" is corrected in all five files. `justlogic/d234` cannot fetch its rows offline, so I used own datasets: tokens 30% for the first row, and for the last `clamp(keep(tokens, 0.08, 692) * (0.2 + 0.8 * fitness))`, d234's text in one part instead of two.

## Commit 2, bench number by case (base says 0 wherever nobody set one)
600 rows: 100 · other column with 120 different values: 24 · a person's 7 stays when the columns change · 0 is taken · cleared: 100 again · 60 rows: 0 · 200 rows whose headers name their columns: 40. A started upload has `bench: 40` and `bench_trigger: manual` in its `dataset.yaml`, and no held-out pass ran.
- **A comparison of several roots from such a dataset** was refused for holding no row out. It should now start and grade the kept rows at its end, as comparisons do; I read that in the code and did not run it. The field's "a press of its own" is true of the single start the form makes.
- A number too large for the rows is refused, as before.
- The closed "Run bounds" line now names the number too, 0 included.

## Proof
- Full gate `--py --web --against e6aa9a9d`: 32 checks green, 6 unchanged since green; every offline leg UNMOVED. `offline_run.py --digests`: identical at both ends, no digest moved.
- New fact in `tests/edges/test_draft_campaign.py`: no kept-back row reaches the check-in's model on an upload (red at base).
- `same.mjs`: `ask`, `ask-price` and `ask-draft` differ by the Run bounds line. `live` differs run by run. `compare` differed by scroll position; retaken, its page is equal and only the sidebar's run list differs. The rest that differ do so by 5 to 165 pixels at 1440, or in the dark phone header of `self`; base against base differs in the same places.

## Size
`promptpotter/` +85/-32. Ledger: `package_lines` 113164 → 113220 (base stood at 113167), `test_lines` 16915 → 16938 (base 16922), `test_facts` 232 → 233.
Shared defs touched: `setup_schema`, `draft_wire`, `patched_draft`, `resolve_origin_turn`, `ingest_draft`, `draft_from_dataset`, `cycle_entry`, `CycleEntryFacts` (+`composite_formula`). New: `upload_bench`, `drafted_split`, `_operator_laid`. A dataset's preview now leaves out rows with no answer.

## For the two pages you are editing
- `02-install.md`, `03-first-campaign.md`: "A file of 100 or more different rows keeps a fifth of them, at most 100, for the final check. The search never reads them. Change the number under Run bounds, or set 0. Grade the winner on them with **Grade held-out** on the run's page or `python -m promptpotter held-out`."

## Rows to file
None.

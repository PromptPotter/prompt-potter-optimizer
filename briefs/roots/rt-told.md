# rt-told: the last places that tell a score without its part (R24)

Base: `4f4716856c` on `origin/base/roots17`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, R24 in `docs/specs/code-debt-cleanup.md`. Your rows: "Some scores are still told without their part" and "Two word tables have one shape". The tree's row waits for the operator and stays.

`level_said` (`domain/paired_reading.py`) says a level: its part's name, the value in the part's unit, its own count; `level_text` says the bare value. The last commit but few made every sentence of the page, the terminal and potter's and levi's prompts use them. What is left tells the same number another way beside them.

**1. One level, one reading.**
- A unit is a fact of the part that graded, never a word a caller types. `git grep -nE "unit=\"score\"|or \"score\"" -- promptpotter` shows who types it: the constant's floor (`application/scoring/paired.py`, `domain/results_health.py`), the origins' list, the hierarchy, the terminal's `ansi.py`. The reading they are made from carries the part or its unit; where it is a bare float today, the float becomes the reading that already exists (`Estimate`, `GradedParts`), never a new pair beside it. The inner reading of a nested run (`application/inner/{transcript,spawn}.py`, `:.3f` by hand) is one of them.
- gepa's feedback (`application/scoring/row_diagnostics.py::cell_feedback`) says `Score: 0.857` and `Correctness: 0.000`: through `level_said`, by the part each role names.
- The evidence table prints `0.74 [0.54, 0.93]` and `+0.550 score`, the chart's caption "fitness 0.85", beside a document that says 74%. A channel carries its part's unit and the page prints what is served. **The drawing stays as it is**: axes, marks, colours, order and spacing; only the numbers' form changes.

**2. Two tables of a label and a sentence are one shape:** `domain/round_ending.py::RoundAdvanceInfo` and `application/evidence/head_to_head.py::GuardStateInfo`, beside `shared/worded.py::Worded`. Look for a third before you write the one.

**Smaller:** fewer functions, types and lines than the base. If a place can only be told right by growing, leave it, and say what it would take.

**Not yours:** `application/{commands,datasets,initialization}/`, `domain/{campaign_config,cycle_config,layer_fold}.py`, `presentation/cli/commands/` (another chain is there).

**Proof.** On a hit-rate dataset one arm reads one level in the evidence table, the chart's caption, its document and the terminal; on a dataset scored in its own unit too. gepa's requests move by the changed words alone (show one, before and after, word for word: the operator reads each); every other optimizer's request is byte-equal; no decision moves on any leg. Pictures, light and phone, before and after: the evidence table, the chart with a candidate picked, the constant's floor line.

At most two links. The report names each number that reads differently now, and where.

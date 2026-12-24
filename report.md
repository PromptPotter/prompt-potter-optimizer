# ev4: the evaluator's language and the columns it names

Base `17b139f02`, tip `8e6cc09` on `arc/ev4` (four commits).

1. **Spread and area: closed, (b)** (43ba072, docs only). A curve is a fact of a finished run: `bench/line.py::read_curve` pairs rows across bench passes, holds the last level to the round budget and carries its own unread states and error. A function row would delete none of that, and nothing reads a spread over lifts.
2. **Display columns: closed for the webapp** (dad68db). Each label prints the served `graded_parts` name. Potter's prompt half stays as a row, waiting for a tested prompt. The Samples table still heads its column "fitness": its cells may be several campaigns', each graded by its own part.
3. **Fitness by hand: closed for the terminal, open for prompts** (c3eaa97). `shared/composite.py` is NOT changed, against the ruling: its only caller is potter's `panels.py`, so its `:.4f` is text a model is sent. No def moved below `domain/`, since the terminal already reaches `level_text`.
4. **Connector `on_error`: read only.** The field exists on `CellBinding`, but `fitness_fold.py::cell_record` filters an errored cell by the module-level `_ON_ERROR`, built from the core `CELL_BINDINGS` alone, so a connector's term is dropped whatever its row says. `sample_measurement.py::_error_result` also files no `cell_report`. Shape: the connector's row states `on_error`; `cell_record` is handed the evaluator's one table (`compiler.py` already builds it) and filters by it; the errored row files what the connector measured. Deletes `_ON_ERROR`. Callers: `compiler.py` twice, `fitness_fold.py` once. Not built or tested.
5. **Closed-set reading: stands by design**, row deleted (8e6cc09). I found no rule that costs no right answer; no archive was here to test one on.

**Outside my named files:** `webapp/components/measurements/columns.tsx` (comments), `views/render/sample.py::fmt_query_result` (the `fit` column, same bytes), one CHANGELOG clause.
**Same shape, also closed:** `LeaderRoster` headed its column "fitness" under whichever metric was picked; it now prints that metric's label.

**Lines:** `promptpotter/` +11/-16, `webapp/` +69/-33, docs and changelog +15/-15. `test_lines` 16841 and `test_facts` 230, both unmoved; no fact added. The webapp grows because the names are passed down as props.

**Proof**
- Webapp labels, scratch vitest expecting `f1`, `objective`: base got `fitness`, `composite` (2 failed); tip 2 passed.
- Terminal, scratch: base `raw: 0.6123, 0.5000`, `fitness 0.612`; tip `raw: 0.61, 0.50`, `fitness 0.61`.
- Seen in a browser on an offline potter campaign: round file, candidates and leader say `objective`. Verify panel not opened there.
- Full gate `--py --web --against 17b139f02`: 32 checks, **1 red, `equals-main`, by the intended move**. 112 legs read UNMOVED in decisions and requests, the other 7 compare derived files alone; in all, only `readout.log` differs, in the bench line (`0.200` is now `20%`) and the noise-floor line.
- `offline_run.py --digests`: identical at base and tip.

**Rows closed:** "The language cannot state L4 item 5 whole", "The closed-set reading takes 6 of 8,051 hits wrongly". **Cut to the open half:** "A display column is a fixed name", now "Potter's prompt names a role, not its part"; "Fitness is still formatted by hand in places", now "A prompt still formats fitness by hand".

**Symptoms**
- `views/render/ansi.py`: the noise-floor, bench and init lines still print the role's word; a pass record carries no part name.
- `webapp/components/dashboard/samples/TrajectorySeriesView.tsx`: says "fitness".
- `views/render/sample.py`, `views/render/phase.py`: θ Δ, held-out lift and phase figures are still formatted by hand.
- A campaign whose one part plays both roles shows two equal labels.
- Files, `round_0004.json` of that offline campaign: the measured-cells table read "0 samples" under a filled scoreboard. Not checked at the base.

**Rows to file** (root R32)
- **The terminal's pass lines name a role, not its part**: `ansi.py` prints "composite" and the reading's headline. Root: the pass record carries the part it was graded by. **Re-test:** a pass graded by a part named `f1` prints `f1`.

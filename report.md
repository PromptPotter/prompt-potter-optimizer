# sw1: the pass over the origin's rows is off unless turned on

Base `77e996455`, tip `arc/sw1` = `49a248b4`, three commits, each green under `gate.py --changed` (the changelog line of the third was reworded after it; the full gate read it). Full gate `--py --web --against` the base: 31 of 32 green; `equals-main` is red because the traces move, as expected (below).

## What a person now reads
- **Pass off** (shipped), figures row and stage: "Lift vs origin: not measured", and under it: "The winner was not asked the origin's rows again. `origin_panel_cells` turns that on, for up to a tenth more cost a run. Where the campaign keeps rows back, Grade held-out compares both on rows the search never read."
- **Terminal and `readout.log`**: "overlap (origin panel: not measured)", then the same sentence under the round's summary; `cycles` prints both.
- **Candidates pane**: no overlap series and no trigger marks (`newest_origin_panel` holds no reading); the hover says "On the origin panel: not measured." and the sentence.
- **Export**: chat and report drop the "overlap" lines; the dataset card says the reading exists only above 0. **`evidence`, `export.json`**: speak of the held-out bench only, unchanged.
- **Pass on** (14 cells): "Lift vs origin on the origin panel: +50.0 pts [+20.0, +80.0] · 95% band · 43% → 93%"; "overlap (origin panel of 14, +14 measured: C0 43% (n=14) → C1.1 93% (n=14))".
- Read as served and printed text; no browser was opened, and the MCP answers were read through the terminal verbs that share their renderers.

## Please look at
1. **"Up to a tenth more" is low for a short run.** In the offline legs the pass adds 15 to 18% to the search bill where one round follows the origin, and 2 to 8% where four do, since a pick is asked once. The wording is the brief's; say if it should change.
2. **A 20-row race looks at 6, 12 and 18 at the shipped `elimination_n_min` of 6**, and at 4, 8, 12 and 16 only where a dataset lays 4. The brief said 4, 8, 12, 16 always. The doc states both; the offline log shows "block 1/4 · 6 cells".
3. The setting goes under `campaign:` in `dataset.yaml`; `--set config.origin_panel_cells` is refused on a dataset name, and a root cannot lay it. The changelog names the first.
4. Inner runs drawn as bars in an outer's view stay blank with the pass off, as they already did for the members that laid 0.

## Price
`_Passes` with the setting at 14 adds 14 cells a round: 3 rounds of 100 go from 320 to 362 cells. Computed by the pricing functions; the full preview needs a backend.

## Digests
- Estimator unchanged (`2309a121`). All five treatments move: capo `f41c2f27`, capo-pobb `28ef0cb5`, gepa `a465cde2`, levi `ec75a1e1`, potter `cf8e9fd3`. Behaviour keys move for all five: `measure_overlap` changed, and a plain run no longer enters its body.
- The landing key moves: the setting takes no null, and a reading state is new.
- 99 legs compared: the only decisions that differ are the filed panel, the cell count and grader calls. No election, crown, stop or pick differs. Requests move in 11 potter legs: a lower spend line, fewer rows counted as never answered, fewer grader calls.

## Lines
Hand-written `promptpotter/`: +64/-70. `package_lines` 113328 → 113321. No test touched (`test_lines` 16938, `test_facts` 233, both unchanged). Webapp by hand +2/-2; the rest is generated.

## Where each hunk belongs
- `2182f88e`: `measure.py`, `origin_panel.py`, `paired_reading.py`, `campaign_config.py` (`origin_panel_cells`), `defaults.yaml`, `primitives.py`, `export.py`, both webapp texts, `verdict-resolution.md`, `candidate-elimination.md:36`, the `pin` and `smoke` fixtures. Many of these lines are older than the range; this is its commit on the panel.
- `0796466b`: `head_to_head_price.py`. `7ea0365d`: `candidate-elimination.md:30`. `d1c1f52b`: the `halt_at_fitness` text. `679e6ef2`: `CHANGELOG.md`.
- `4d798c9e` confirm, `7f1ab071` screen, `1464ef4f` debug and `family.yaml`. Generated files go with the hunk that moves them.

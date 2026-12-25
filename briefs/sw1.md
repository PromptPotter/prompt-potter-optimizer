# sw1: the pass that asks every winner the start's rows again is off unless somebody turns it on, and the page says what turning it on costs

You are chain **sw1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over both.

- **Model: Opus. BASE: `77e99645546f` in full (`origin/arc/ck19c`):** `git fetch origin arc/ck19c && git checkout -B arc/sw1 FETCH_HEAD`, and check that `git rev-parse HEAD` starts with `77e996455`. It is the base and the `--against` everywhere. **You land BEFORE the release.**
- **Decided by the operator:** after each election the `overlap` pass (`promptpotter/application/runner/measure.py::measure_overlap`, sized by `CampaignConfig.origin_panel_cells`) buys C0 and every pick the start's rows. No election, crown, cut or stop reads it. Over 33 recorded runs on ordinary datasets it was 9 to 10% of the bill, about 4% on small ones with long rounds. It goes OFF by default for everybody. **The setting and everything it shows stay: nothing is removed.** Where its number stood a sentence says that it was not measured, what turning it on costs, and which check answers the question without it.

## Commit 1 · off by default
1. `origin_panel_cells: int`, default `0`: `0` buys and reads nothing, a number turns the reading on. **`None` goes, and with it both `if size is None` branches** (`runner/measure.py::line_origin_panel`, `application/head_to_head_price.py::_Passes.of`) and every reader's case for it. Its description says in plain words what it is for, that nothing the run decides reads it, and what it costs. The bound against `sp_budget_origin` stays.
2. What repeats the old default goes: `research/datasets/promptpotter-self/{family.yaml's comment, screen, confirm, debug}` lay `origin_panel_cells: 0` for nothing now.
3. With `0` a round files the unread state alone: no positions, no member read, no arm "triggered", nothing repeated from an earlier close. Look whether `panel_triggers` and the readings still run there; if so the one guard belongs at the pass, not at its readers.

## Commit 2 · the sentence where the number stood
1. A state of its own in `domain/paired_reading.py::ReadingState` for a reading nobody turned on (today `NOT_HELD`, "The cell set this reading is taken on holds no cell.", which stays for its other use in `scoring/paired.py`). `READING_STATE_INFO`: label "not measured"; the sentence, plain and short, holds three facts: the winner was not asked the start's rows again; `origin_panel_cells` turns that on for up to a tenth more cost a run; where the campaign keeps rows back, **Grade held-out** compares both on rows the search never read (a file under 100 different rows keeps none, so the sentence may not promise that check to everybody). Shape it so it reads well as the detail of the **Lift** figure (`application/hierarchy_listing.py::_lift_row`), as the line under a round's summary in the terminal (`RunStanding.score_line`) and in the export.
2. Walk each surface once with the pass off and once on, on the offline world, and look at what a person reads: the figures row and the stage page (`webapp/components/stage/Stage.tsx`), the candidates pane (its "overlap" series and `OverlapTriggers` show nothing when nothing was read), `readout.log`, `evidence`, the export, the MCP answers (`views/render/answers.py`). No empty label, no "null", no sentence that promises the reading. No layout, colour or component changes.
3. The start's price estimate follows by itself (`_Passes.panel`); check that turning it on raises the quoted price.

## Commit 3 · texts that were not true
- `docs/methods/verdict-resolution.md` (about lines 150 to 160) and `candidate-elimination.md:36`: the reading exists only where it is turned on. The unbiased answer to "is it better than the start?" is the held-out grade.
- `docs/methods/candidate-elimination.md`: a 20-row race looks at 4, 8, 12 and 16 rows (257 of 257 recorded races), not first at 6. Check it against today's `potter` manifest and say what the code does.
- `OptimizationConfig.halt_at_fitness`'s description says it reads the pick's level over the origin on the origin's panel; `application/run_stop.py` reads the adopted prompt's re-reads (`ceiling_floor`). Say what the code reads. The start form shows this text: regenerate what is generated from it.
- `domain/origin_panel.py::origin_panel`: "the panel costs no top-up there" does not hold for an optimizer that draws unread rows first.
- `CHANGELOG.md`, the release's own section: one line in a user's words.

## How
- **Three commits, each one subject, each green on its own**; they are folded into the commits of the release that own them. Shortest root fix, no new concept, no second switch. The package comes out smaller or even. Tests: those that need the reading turn it on in their own config; none is added unless the charter (`tests/CLAUDE.md`) admits it.
- **Beside you: `fx12`** holds `application/evidence/*`, `application/command_reading.py`, `infrastructure/store/campaign_store.py`, `application/commands/launching.py`, `application/mask/tree_lens.py`, `application/initialization/mint.py`, `application/maintenance/landing.py`, `application/runner/entry.py`, `application/views/measurement_log.py`, `MeasurementsPane.tsx`. Touch none of them.
- **Digests will move** (the default run buys fewer cells): name each leg and why; behaviour keys only where a decision path's code really changed. The landing key may not need to move; say if it does.
- Public repository: messages and report say what a change does for a person; nothing about any running installation.
- **Proof:** `python scripts/gate.py --changed` a commit; at the tip once the full gate `--py --web --against <base sha>`. Mypy also as linux.
- **Push** `wip/sw1` after every commit, then `arc/sw1` and `out/sw1-report` (under 40 lines: what a person now reads on each surface, word for word; net lines by kind; which commit of `git log 906c28cbb..77e996455` each hunk belongs to). No pull request, no paid call. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

# ui6: the prompt is the page

**The idea.** A run is a text that gets better, so a run's page is that text: two numbers (your prompt, this one), one sentence on luck, then the prompt with every sentence the search added underlined. Press a sentence and its version opens beside it: what it changed, on what evidence, which examples it fixed or broke. Everything else is a sheet opened by pressing the thing it is about. No side bar, tiles, docks or chat thread.

**What is where** (`webapp/components`)
- `Runs`: the list and the first page. `Setup`: a draft, its questions, price and Start. `Run`: the page. `Versions`, `Version`: the race, every version, one of them.
- `Rows`: examples, the map, one answer. `Steps`: pipeline and optimizer as two paths, one step. `Nodes`: the one editor (prompt, settings, the answer's shape). `Write`: a change by hand.
- `Money`, `Compare`, `Acts` (behind `…`), `Files` (log, files, take away), `Account`, `SignIn`. `/boxes/` and `/stage/` draw the same run page.
- The shared parts, `components/ui`: one frame (`Sheet`), one row (`Line`), one fold, one state and failure (`Said`), one text with marks, one track, one strip of squares.
- The address holds the run and every open sheet, so a link shows exactly that and Back closes the last one.

**Lines** (`briefs/stage/count.sh`)

| | before | after |
|---|---|---|
| lib | 8,059 | 3,306 |
| components/ui | 4,857 | 675 |
| other components | 18,993 | 5,060 |
| app | 2,529 | 533 |
| **all** | **34,438** in 334 files | **9,574** in 74 files |

**Coverage**: 126 of 133 entries built, all 45 core ones; 2 half there (105, 126); 5 dropped (37, 97, 111, 115, 127), each with its reason in `coverage.md`. I marked it myself. Parts of built entries that went are named in their rows: a colour for each held run, ready-made window sets, jumping to the newest run by itself.

**What the server does differently** (142 more lines of Python)
- Tables of a reader's words beside the engine's own: how a version ended, which way a difference points, how a round went on, why a run stopped, what a phase is doing, what money bought. Kept apart, because the optimizer's prompts read the engine's; no behaviour key moved.
- `OptimizerSetup.does` (what each step does in a round) and `SpendByRound.billed_usd`, `billed_text`. Two next-step sentences and one node description reworded.
- **The landing key moves**, with the reply of `resolve-origin`. No filed shape changed; the stage's data loaded on the new code.

**Checks.** Build, typecheck, lint pass. Web tests: 5 pass, among them that two presses send one Start. `gate.py --py`: 20 of 25 pass, the engine run and the journeys among them. After it only one CSS rule changed. The five that fail:
- `ruff-check`, `ruff-format`: only `briefs/stage/stage.py`, which is not in the branch.
- `doc-claims`, `instruction-files`: rules and docs naming files I deleted, left as the brief says. One line, `measurements/` in `store/CLAUDE.md`, is about nothing I touched.
- `surface-ledger`: `package_lines` 112,773 to 112,915; `p_served` 3 to 95; `p_unread_fields` 1 to 73. **95 served facts have no reader outside the module that declares them.** I raised no ceiling: each needs a place, or the server stops serving it. Among them: a version's `divergence` and `partial_panel`, a round's `panel_precision`, who draws from which pool.

Text contrast, 44 px targets and named controls were measured on 12 pages at 390 wide in both themes: no miss left. No screen reader, no Safari, no real phone.

**Rules it ends**: in `webapp/CLAUDE.md` I3 (`useFiles`), I12 (glance, `Pane`), `Criterion`, `useWithdrawn`, `useRegistry`, the chat thread, `view-state`; in `webapp/app/CLAUDE.md` `foundation/base.css`, `responsive.css`, `domains/`; in `webapp/lib/CLAUDE.md` `derivations/`, `workspace`, `address.ts`, `lineage`, `useCells`, `useConnector`, pins. Claims in `webapp-v2.md`, `roadmap.md` and `gate-readings.md` too. `complexity_ledger.py` still excuses `PipelineViewEdge.from_` by the deleted `PipelineFlow.tsx`; nothing draws edges now.

**The passes.** 1: every job on a phone. 2: the log folded per version, answers as a readable tree instead of JSON, the result before the race. 3: wrong squares in ink, not red; plain words for endings. 4: changed fields first; stops in plain words. 5: a halted run no longer says "0 versions tried" beside five; a time that stood still no longer says "so far"; a step opens on its settings, its prompt one press away; a run waiting for its owner now asks, which until then no page did.

**Not finished**
- "It waits for you" was only tried with a made-up hold (`waits-for-you-390.png`): the stage has no such run. It keeps every draft or none, and a version of your own cannot be handed in.
- A pipeline that branches is drawn as an ordered path, not as a graph.
- `self` is the test world's small nested run, not a stage scene; its examples show raw inner ids.

**My hardest criticism**
- Behind the first page it is lists of lines: bold on `answer` and `live`, plain on `money`, `account` and `nodes`.
- The idea is weakest where a run changed settings and no words: the page is then a quiet text.
- Two pools read alike ("Fills a pool once"), and engine words still come through: "arms" in the wait, "Backend left a cell unanswered" under a halt, `Llm only`, "N variants".
- The owner loses windows they arranged themselves; three columns that follow the press are not the same thing.

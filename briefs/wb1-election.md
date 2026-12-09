# wb1-election: the crown reads the line against its adopted prompt, on rows the line never read

**BASE:** `90b96d35e` (release/next, s1-store-walk landed). `common.md` binds you; where it differs, this brief wins.
**SPEC:** this brief. Run data is wiped, not migrated (operator, 2026-12-09): a moved filed shape moves the landing
key and ships no step; name the wipe in the commit body. The box's users, keys and grants are never touched.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why (`promptpotter-self.multistep-wide__85f8c6`'s 13 inner lines, 2026-12-09; not in the repo)

- C0 delivered on 4 of 13 seats. On the other nine the line moved 1–3 times on steps no Holm-adjusted sign test
  cleared: the crown pairs a leader with the line's parent (`RoundWinner.parent`), never the adopted prompt.
- Every step was chosen on one row set: the pin's draw is the same 40 search rows each round, and so is the
  `overlap` vote's panel; 110 of 150 search rows went unread. Over C0 there the lines read up to +14/−3, already
  filed as `OverlapReading.triggered`: in-sample.
- After a crown the draw drops the crowning cells and the vote keeps them: `980ca1` round 2 served `vs_reference`
  +12/−3 on the draw; the crown read +7/−9 on the panel and held.

## The root (decided)

The crown pairs each arm with the **adopted** prompt (the declared pick, C0 before any) on the round's draw, and the
draw is the line's **unseen** rows: search rows no line member holds a cell on, never-read first. A child carries
every moved step, so evidence accumulates; no vote reads a row the line was selected on. Not the root: the adopted
as bar on today's panel (in-sample); an e-process across rounds there (no round is fresh; `e_process` clears none of
the four banked crowns, e = 1.5–4.4 against 6.7); a confirmation pass beside the race (bought per candidate).
**Power:** one 30-row draw crowns at least a net +20 points (Holm m=3; at least +13 at m=1). The four banked crowns
read +1, +4, +7 and +11 points on 100 held-out rows, so this chain alone likely adopts on fewer seats than 4 of 13.
Pooled over all 120 unseen rows, a sign test reaches about +10 at the median, the uniform e-process +15 to +20: no
election at a 150-row seat certifies +1 to +7. This chain makes the crown true; seat size is the operator's lever.

## Links (one commit each)

1. **The unseen draw.** `members.py::AdaptiveQueue.draw` orders search rows by the line's last read (never read
   first; bank order under `per_round_resubset: false`, seeded under `true`); `election.py::crowning_cells` goes.
   A round's seen-row count is a derived reading every door serves; no new record.
2. **The bar is the adopted.** The round re-reads the declared pick (`run_standing.py::declared_selection`), not the
   line's parent; the proposer still mutates the parent, and L1 reads its own cells (`Parent`). The reference read
   is renamed for what it holds (`MeasuredRound.parent`, `Election.parent`, `RoundWinner.parent`,
   `measure_as_parent`, `PARENT_READ`, `MeasurementRole.PARENT`, `Selector.parent_cells`/`parent_read`, which capo
   and gepa override), `line_reference` for the line's parent. Peers end crowned or held only
   (`RankingSelector.select`), so their reference is unchanged. `not_lost` reads "the adopted did not beat it"
   (decided: the line's parent is unread on the draw, so the line may step onto a child its parent beats). The
   vote is the draw: `ElectionKnobs.vote`, `Vote`, `seated`,
   `RoundWinner.cells`, the pre-election `read_origin_panel` and `informative_rows_without_overlap` go;
   `vs_reference` and `RoundWinner.pairings` become one pairing. `round_advance` reads the crown's pairing, a
   decision move (L1 patience and the ladder read it); `measure_overlap` buys nothing.
   Probe: `git grep -cE "crowning_cells|def seated|\bVote\b|\.vote\b|informative_rows_without_overlap" -- 'promptpotter/*.py'` 16 → 0.
3. **The inner pin.** `family.yaml` `inner_campaign`: `sp_budget_origin: 30`, `adaptive_queue.sp_budget_round: 30`:
   origin and four rounds (the area's width) fill a 150-row search split, no row read twice. Resolve refuses a seat
   whose draws overrun its split (`inner/tasks.py`, beside `_unreadable_geometry`). The block lays over every
   member: check each (`run/`, `dev/`, `wide/`, `dyck/`, `sort*/`, `multistep*/`, and `e2e/` and `pin/`, which set
   their own sizes) and resize it or name it refused; `e2e/` carries the paid browser walk.

## Symptoms (fix at the root or file a row)

- "On one fixed panel paired lifts add" in `CrowningBar.lost`, the knob docs and `race.py::PoBBKnobs.epsilon`.
- `OverlapReading` reads picks over C0 on selected rows; if a reader remains once it buys nothing, file its move.
- `hierarchy_listing.py` labels `vs_reference` "parent".

## Keys and spend

Potter's fingerprint moves; the `inner_campaign` edit alone voids every seat cell, so a fresh seat C0 (paid, cents)
precedes any authored round. The landing key moves (`vote`, the `round_winner` decision, `Election`, the role): no
step. `WORLD` moves only if the offline world must answer a row it never served; verify it.
Per outer cell (`b79aa7`: $0.000036 a search row, $0.016 and 4 min a run): no cell per candidate (an arm reads ≤30
rows, not 40). **Increases:** the adopted re-read on each fresh draw, ≤30 rows and calls a round (≤$0.0044 a run),
replayed free under the fixed prefix; a bench pass per added adoption (100 rows and calls, $0.00185, ~30 s).
Decreases: a 30-row origin; default potter's per-arm panel top-up. The first seat C0 prices the net.

## Proof

- `gate.py --changed` per link; the full gate once at the tip.
- `offline_run.py --against` BASE: potter MOVES on every leg and `--l4=pin`; capo, gepa, capo-pobb, levi: name each
  key move, decisions unmoved. Regenerate the key file, estimator corpus and generated files at the tip.
- The journey fact (no crown cell lies on a row a line member held at its round's open; each arm's `vs_reference`
  is the crown's pairing) is a rule test over a recorded round, not a new leg check: `scripts/offline_run.py` is
  G2's. Name it in the report; T2 moves leg checks into pytest later.
- Rules in `tests/test_scoring.py`'s election section: the unseen order; `RoundWinner.decide` over the adopted; the
  pin refusal. Rewrite the `crowning_cells` and `seated` facts and `test_archive.py`'s `RoundWinner`.
- Print each L4 pin seat's `source_pin.instrument` at BASE and the tip: it moves; later landings equal the tip's.
- Docs, same commit: `candidate-elimination.md` § The θ rule, `verdict-resolution.md`, `l4.md` § The measurand,
  `family.yaml`'s comments. The roadmap is the orchestrator's (per `common.md`): report what it should say. No `potter-self` procedure moves.

## Owns

`optimizers/potter/`, `domain/` (`crowning_bar.py`, `run_standing.py`, `origin_panel.py`, `round.py::Election`),
`runner/measure.py`, `runner/round.py`, `bench/node_context.py`, `optimizer_contract.py::MeasuredRound`,
`optimizer_manifest.py::PARENT_READ`, each holder of `MeasurementRole.PARENT` and `cycle.parent` (grep; webapp
fixtures included), `inner/tasks.py`, `research/datasets/promptpotter-self/`, the election facts in `tests/test_scoring.py`.
**Never touch** `jobs/`, `inner/spawn.py`, `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/gatehouse/`.

## Beside it

- **G2** runs now from the same base and owns `scripts/offline_run.py`: never edit it. The key file and generated
  files are regenerated by their scripts; whichever chain lands second is regenerated at the landing.
- **T1** runs now from the same base and moves `tests/test_archive.py` in its first pass. Edit only its `RoundWinner`
  fact there, as little as the fact needs, and name the edit in the report: the landing ports it to T1's path.
  `test_scoring.py` moves in T1's second pass, after WB1.
- **S2** shares no file, by sequence-v4's text; its slot door moves a cell's clock, so it never lands between WB1's
  seat C0 and the authored round.

## Later in Window B

1. The pooled crown: the line's parent re-read beside the adopted on each fresh draw, pooled over the rounds it
   stands at the most powerful valid bound (decided on a replay); the early-winner stop on it.
2. #94's acceptance gate, potter's crown its first member; #97's transcripts on rows already paid for.
3. Window A's rest: the walk fold, the ruler's statistics, the declared wire, an errored cell as a hole, μ0 and τ,
   the solver pin, race width, the outer clip.
4. The rest of roadmap item 1's list, then a C0, round two, closure 1–4.

**Push:** `arc/wb1-election`. **Report** (`out/wb1-election-report`, ≤400 words): links as +/−; probes before and
after; fingerprint and digest moves; the seat print old → new; the landing key; gate; Rows; Symptoms.

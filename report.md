# lg1 report

Base `17b139f02e2a503c3ec10a91edec21b0e09de8f0` · `origin/main` dated Fri Dec 18 12:00:05 2026 +0100 · `arc/lg1` = `42a2eb6`, `b72b34b`.

## Rows closed
- **R15, the halt between a round's last arm and its election: closed, `42a2eb6`.** Reachable for levi and gepa: the adopted's re-read buys cells after the last arm. Base, cap at `1:adopted:2`: stops `spend_budget`, round 1 never closes, the resume re-enters it. Tip: round 1 closes on the adopted's 16 rows, the resume starts at round 2. The root is `runner/measure.py::measure_population`, not `turns.py::run_walks` (that walk had already returned), so I edited one def outside my files.
- **R29: closed, `b72b34b`; its Re-test's grep is empty.** The door is `offline_run.py::CellAt` (cut at a named round, role and nth cell). `tests/world.py::World.campaign` got no act parameter: no edge fact needs one.

## Written
- `potter/upgraded/`: v0.9.2's own engine, from `git archive`, writes a billed run, user, coupon, upload and dataset. The entry refuses naming `land-data --reset`; refusal and dry run write no byte; the reset drops the runs, keeps the rest byte for byte; a new campaign appends to the old bills. Red with a reset that also drops the coupon (`the reset moved ['projects/default/grant.json']`) and with an entry that plans a reset unasked.
- `capo/worse-arm/` (`arm_gate=author`), `gepa/worse-arm/` (`review`, a round of two arms, a dropped lane parent). Red with the old fixes reverted: without `96517e1` capo ends `crowned, crowned, crowned` (tip `crowned, held, held`); without `15d95b8` gepa crashes, `lift(objective, over=parent) > 0 reads arm … which filed no cell in round 2`.
- `levi|gepa/capped-after-arms/`: the halt above; gepa's selection is then read on 16 of 20 cells (the ungraded Pareto cell, the parent on fewer rows).

## Wishes dropped, by name (the reason is my reading unless it says run)
- A Compare leg paused and resumed: already caught. Run: with `claim_price` emptied, `resumed/` prices 43 keys to `warm/`'s 39 (gepa), 59 to 58 (levi), 108 to 107 (capo), and `leg_reads.py::bought` is compared. The row's "leaves every leg green" was stale.
- A fork that could not be cut: only a fault raised inside the engine makes one; its END line reports it.
- Two origins stopped at once: visible (the second is listed running), and a cancelled root in a leg needs a journey edit.
- An L4 inner rebase under refused credit: the stop is named. An L4 origin past 16k characters: refused by its field's bound.
- Two prompt nodes: an arm's text is filed per node, so a lost one shows. `replicated` with a row gone or a raise: `replicated-unread/` holds the stop, a raise ends the run crashed.
- `every-adoption` with a moved member: the set-aside is held by `capped/`. First-ranked arm eliminated: needs a scripted trajectory; `panel_gate_on`'s table holds the rule.
- A rewind fork on unread rows: changes only which rows are drawn. The authored-arms hold: the authored and worse-arm legs run it. A pause during a prior's catch-up: `pressed-resumed/` holds paid cells filed once.

## Price
- **Wall at or below base: not shown by the full runs.** Alone, cold store: base 290, 298, 326 s; tip 339, 351 s, interleaved, the host slowing over the session. Against that: one unchanged leg, four at once, alternated, takes 11.05 s at base and 10.93 s at tip (four rounds each); the legs swapped out cost 37 to 48 s and those swapped in 40 to 41 s, 3.5 to 4.0% of the rest's seconds before and 3.1 to 3.3% after. Please time it once on the desk.
- Processes: 6 legs out, 5 in; `upgraded` also starts the released engine, so equal, plus one short `git archive`.

## Proof
- `gate.py --py --web --against 17b139f02` at the tip: 32 checks green, 25 of them unchanged since green on this tree's inputs. equals-main: every shared leg UNMOVED, derived UNMOVED; 5 new, 6 gone, as above. `--digests` equal to base, all six; no generated file moved.
- Net lines: package +11 (`package_lines` 111706 → 111717, the cut read), `offline_run.py` +210, `ci.yml` +3, CHANGELOG +1, docs and ledger −33. `test_lines` 16841 → 16841, `test_facts` 230 → 230.
- Not in my file list: `measure.py`, `ci.yml` (Windows checkout takes `fetch-depth: 0`, else the released tree is missing there), `complexity_ledger.py`. A clone without v0.9.2's history fails `upgraded` naming the fetch. Not run on Windows.

## Symptoms
- `optimizers/levi/members.py:144`: a levi calibration round closed by a cut picks its proxy on fewer cells (16 of 40 here) and keeps it on a resume, as the older cut path does.

## Rows to file
- **A CAPO block under the election's floor elects nothing, unsaid** (lg1, 12-24), under R10: a CAPO field no larger than its population settles after one block, so a block smaller than `elimination_n_min` leaves every arm short of `measure.py::measure_population`'s `coverage_floor` and no round can crown. Shipped values (block 30, floor 6) do not reach it. Root: a race's first settling is never below the floor its election reads. **Re-test:** CAPO with a five-cell block and the floor at 6 is refused at Start or can crown.

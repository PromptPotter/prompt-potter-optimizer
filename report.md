# wv1: the wave that empties the debt ledger

Read on `origin/wip/ln27` at `56474e0e` (`arc/ln27` did not exist yet), with the open tips of `fx3` (`affb4ebb`), `fx4` (`1a64b681`) and `fx5` (`833d8cdf`) read beside it where they touch the same files.

**The ledger holds 50 standing rows. Six chains close 29 of them; the other 21 wait on your word, a paid proof, a frozen leg, another machine or another repository** (listed below). R01, R14, R18, R28, R35 and R37 go to DONE, and R07 with question 1. No file has two owners; where a chain needs a line in another's file, its brief names it. All six can run at once, after `ln27` has joined `fx3` to `fx5`.

| Chain | The one thing made true upstream | Rows it closes | Files it owns (chief ones) | Net lines, my guess | Keys that move |
|---|---|---|---|---|---|
| `gw1` | a cell a walk took says what its grade lacked | R32: pass outside a round; live race; terminal's pass lines. R16: second ask | `domain/scoring.py`, `evaluator.py`, `cycle_state.py`, `records/`, `scoring/{closed_rounds,walk,turns,replies}.py`, `runner/measure.py`, `bench/held_out.py` | -20 | ledger |
| `fc1` | a formula is judged at Start by what its call reads | R28: all 3. R32: skipped proof; empty reply; `on_error`; object gold. R10: block under the floor | `scoring/formula/`, `fitness_fold.py`, `round_health.py`, `pipeline_resolve.py`, `race.py`, `draft_build.py` | 0 to -10 | perhaps an evaluator's id |
| `cb1` | what a cell cost is what its sends booked | R16: 5xx; 422; closing pass; relaunch | `backend.py`, `sample_measurement.py`, `bench/line.py`, `money_admit.py`, `admission.py` | 0 to -15 | none |
| `hd1` | a hosted program has its own thread, its failure its own name | R14: Harbor's 3, DSPy's 1. R16: the metric's judge | `connectors/harbor.py`, `dspy_module.py` | -20 | none expected |
| `pe1` | a start, a stop and a process each have one door | R15: Ctrl+C. R18, R01, R07: their only row each | `heartbeat.py`, `spawning.py`, `launching.py`, `mint.py`, `free_tier.py`, `wallet_store.py`, `data_root.py` | -40 | data-root listing |
| `cp1` | a kept answer costs what changed; a cycle has its own evaluator | R37: both. R32: fork's evaluator. R35: `purpose` | `money_fold.py`, `read_model.py`, `evidence/`, `measurement_log.py` | 0 to -10 | checkpoint (a cache) |

**Order.** If not at once: `cb1` and `pe1` first (money, lost stops), then `gw1`, `hd1`, `cp1`, `fc1`. **R06, after the wave:** `pe1` takes one part (`grant`) off `Stores`; the other five leave it as large as it is.

**What I ran, not only read.** The lost cancel: today's `_ended` goes on after a cancel, `asyncio.wait` raises it. The release swap: a process started through the link imports from the new release, one started by the resolved folder from its own. The metered judge: an adapter of ours sees it, in threads too, but not a direct `lm(...)` call. The rest is by reading; each brief says what to prove red first.

## Rows already gone, or no longer true as written
- **R08:** no row stands and "notices as box lines" was decided no (12-11). Its heading can be DONE.
- **R18, half its row:** pruning already spares a release while a job holds spend (`update.sh::prune_releases`). The other half stands.
- **R15 Ctrl+C:** `admission.py` is named wrongly; it raises the cancel again. `main.py::lifespan` and `inner/spawn.py` have the shape and are not named.
- **R37 `derived`:** "sign by the file" would make a live campaign's reads slower: most of the seven callers sign by less on purpose. `cp1` closes it another way.
- **R15 `StopOutcome.SUCCESS`:** its own re-test holds (`git grep -n "is StopReason.NOTHING_KEPT" -- promptpotter` gives 1). It asks for nothing until a second stop has that shape: a note, not debt.
- **R23:** its heading counts one row, two stand.

## Rows that wait, and for what
- **R33**, all: the levers, your word. **R39** licence: your word. **R27** and R16's "spend $X of": a tested prompt. **R32** "Potter's prompt names a role" and **R24** `:.4f` (`levi`, `composite.py`): the same.
- **R16** the agent episode's hold: a paid re-test. **R16** default hosts by name (`model_catalogue.yaml`): moves a shipped default, question 2.
- **R23**, two rows: the backend. **Issue #128**: your word.
- **R10** price list: a refresh moves about 180 prices, question 3. **R10** fixed CAPO race: the leg `capo/worse-arm` runs that very start, question 4.
- **R29** the lagging grader's leg: whoever owns the legs, best frozen before `gw1`, question 5. **R30** Windows kill: a Windows machine.
- **R24** three windows stall: goes with the old interface. The new one should hold one stream a page; the server's feed must then carry the viewed cycle's tail.
- **§ Elsewhere:** other repositories or the box. No chain closes a line of it.

## Questions for the owner
1. **May `grant.json` go?** Only if every account that has one also has its `Granted` line in its money book. Somebody must look on each installation; I did not. *I recommend yes, after that look.* Until then `pe1` leaves R07 open, and nothing else waits on it.
2. **Default hosts as exact tags?** *Yes, in one landing with the price list, since both move what a fresh run pays.*
3. **Refresh the price list?** *Yes, as a landing of its own.*
4. **Refuse a CAPO race that can cut nothing?** *Yes, once the leg's owner has laid that leg another way; then it is one line at Start.*
5. **Who writes the grader leg?** *A leg owner, before `gw1`: it would judge two of its rows, one of which nobody has reproduced.*
6. **Close `StopOutcome.SUCCESS` and R08 by ruling?** *Yes, both.*

## What I doubt
- **`gw1`'s live-race row may not exist.** By reading, a race takes a row only after its own asks end. The brief says prove it or drop it.
- **`gw1`'s second ask** holds more money for a moment near a cap. That is a trade, and the report must say how much.
- **`hd1`'s judge** has no complete door yet: a direct call, or a metric with its own adapter, may stay unmetered.
- **`cp1`'s `derived`** could crowd the store out with superseded answers. The brief has a stop for it.
- **`fc1` and `pe1` are groups.** Their commits share a file set and an idea more than one def; `fc1` is the longest at seven commits. Three of them are close to one edit each (CAPO's floor, the out-of-form share, the object gold), and are there because the file is.
- **An origin gate gets milder:** with the share read by its error, five misses of five out of form no longer halt; six of six do.
- **Net lines are guesses.** The wave shortens `promptpotter/` by perhaps 100 lines; the large cut is R06's.

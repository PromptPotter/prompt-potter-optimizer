# r16b2 report

[base c68e9dbb0c7c; REL a5a57159b529: TAKEN] [step 0: REL and BASE builds exit 0, Symptoms 1-2 printed: TAKEN] [probes ×4: 2→1, 2→1, 2→0, one each in openai_compat and backend: TAKEN] [decision 6: one poll, `spend_book.py::until_moved`: TAKEN] [decision 7: case 1 reachable, built at its root; case 2 not: TAKEN] [`potter/capped`: trace [], derived readout.log+served.json, "counted $0.219 billed", bill $0.219 both sides (readout.log:361): TAKEN] [`levi/capped`: trace [], derived [], active null: TAKEN] [`capped-room` ×2: spend_budget, "$0.250 share counted $0.249", journey green: TAKEN] [89 traces: 87 compared, 2 no base: TAKEN] [`send_waiting` 0 everywhere: TAKEN] [launched twice: capped-room 4, -apart 4, most 2; other capped legs 0: TAKEN] [`sample_started` per row max 1: TAKEN] [`--digests` equal, no key moved: TAKEN] [full gate: 31 green: TAKEN] [`--against` REL: red only on `potter/capped` derived readout.log, served.json and 2 no base; rest UNMOVED: TAKEN]

**Commit** `4f3e5080c` (`arc/r16b2`): `promptpotter/` +187/−143 (py net +44; `package_lines` ceiling 107887→107931, reason in body). Tests 0/0: `test_lines` 17581→17581, `test_facts` 234→234. No fact, step or key.

**LEAN:** the +44 is the hand-back (`walk.py::held_out`, `Walk.collect`, start-once `Walk.launch`), a catch-up's resend on its own walk, and the shared poll with the phase's filed wait (Symptom 7). Deleted: the cell door's first-send `room` and its loops, `room`'s `whole`, the in-process `told`, `_post_once`'s `except HeldOut`, `read_moved`.

**Decided in-run.**
- Decision 7: case 1 (a prior's catch-up dearer than `phase.cell`) is reachable: `model` and `max_tokens` are search axes (`domain/pipeline_params.py:105,108`), so a prior can out-cost every walk, `affordable()` counts in too small a unit, and a handed-back catch-up would loop. Built at the root, not the stall-branch patch: `run_walks` takes the unit over the walks and the priors' passes; then `fits − out()` ≥ 1 implies the door admits. Case 2 unreachable: `run_walks` has one caller, `node_context.py:489` gathers optimizer calls, an inner run bills its own book.
- A held-out resend waits at its door; the phase files one `SendWaiting` per stall (`_ScoringPhase.waited`).
- Step 0's first `gate --py --web` ran while I edited, so it is no base reading; the legs were built from REL and BASE worktrees with absolute `PYTHONPATH`.

## Appendix: CHANGELOG line (for the held landing)

"**A run near its spend cap spends up to it.** A cell that did not fit only because calls still out were holding money was refused, and the run could stop with budget left. Such a cell is now sent once those calls settle, and the run stops once what it spent reaches the cap, past it by at most its last call's bill."
Evidence, `potter/capped-room` at this tip: "the cycle's $0.250 share counted $0.249 billed + priced at our rate" (its cap $0.2496), 4 rows handed back and sent again. Before r16b that leg stopped having counted $0.2207 under a $0.2496 cap: h16c's report (`git show origin/out/h16c-report:report.md`), not mine.

## Appendix: R16β D1, reworded
"A send held out only by others' holds waits for the book's next write: a node's send and a cell's resend at its door (`room`), a cell's first send with its scoring phase, which is handed it back unsent and sends its rows in its own order (one poll, `spend_book.py::until_moved`)."

## Appendix: rows to file
- "**A judge's send parks its cell in `running`**: `scoring/sample_measurement.py::measure_sample` sends its judges inside the cell's task after the cell's hold closed, so a judge send held out waits at its door while `_ScoringPhase.out()` counts its cell and `affordable()` falls for the turn's next row. Root: a judge's send is ordered by its phase, as its cell is. Under R16. **Re-test:** a judged dataset's capped leg scores the cells its uncapped twin scores up to the cap."
- "**No leg files a `SendWaiting`** (under R16, a judge chain's): a scenario where a node send is held out by cells' holds, and one where a phase stalls on another's holds. `r24f-2` link 2 waits on it."
- "**A run stopped inside a walk rests with `active` naming a node**: `potter/capped`'s `dashboard.json` reads `active: {"node": "l1_score"}` after its terminal `run_phase` (before r16b too). Root: the fold closes `active` at the terminal record. Under R24. **Re-test:** `potter/capped` rests on `active: null`."
- Cut (outside the file set): `domain/records/money.py::SendWaiting`'s docstring reads "for the account's book's next write (`spend_book.py::room`). Filed once per send"; a phase's stall files one now too. Under R16.

## For `r24f-2` link 2 (not a ledger row)
"a wait's close is guessed by kind: `domain/cycle_state.py::CycleState` closes the oldest `SendWaiting` of a kind at the next answered part of that kind, whoever sent it; the wait carries no id its send's hold carries." Note: a phase's stall now files `SendWaiting` with the cell's filed kind.

## Appendix: Symptoms
- `application/jobs/spawning.py:25`: a job worker runs the venv's tree, not its spawner's (the `--against` defect; r30i's). Not hit here: `--against` read REL's store entries, built with an absolute `PYTHONPATH`.
- "`sample_started` means launched, not sent": a held launch line `Walk.end` → `release()` files for a cell never sent reads "started". Unfixed, as briefed.
- `application/scoring/turns.py::_CatchUp`: a 4-tuple of a call and three closures. Suspected root: a catch-up is a one-row walk the phase does not hold.

## Appendix: step 0 (REL → BASE), this chain's red
```
levi/capped: trace ['decisions.ledger.arms', 'decisions.ledger.decisions', 'decisions.ledger.phases']; derived ['dashboard.json', 'export.json', 'readout.log', 'rounds/round_0000.json', 'rounds/round_0001.json', 'served.json']
  base: ('spend_budget', "the cycle's $0.295 share counted $0.293 billed + priced at our rate") active=[None]
  tip:  ('spend_budget', "the cycle's $0.295 share counted $0.293 billed + priced at our rate") active=[{'node': 'score'}]  send_waiting=11
     14    12  arm r=2
      1     0  decision r=2
     18     6  flight r=2
      6     3  phase r=2
    152   151  priced_key r=None
     16     4  sample_scored r=2
     27    15  sample_started r=2
      0    11  send_waiting r=None
levi/every-adoption: trace []; derived []
levi/pressed: trace []; derived []
--
potter/capped: trace ['decisions.ledger.standings']; derived ['dashboard.json', 'export.json', 'readout.log', 'rounds/round_0000.json', 'rounds/round_0001.json', 'served.json']
  base: ('spend_budget', "backend_cell was not sent: the $0.221 cycle's share of the campaign ceiling is used up ($0.191 billed + priced at our rate, $0.0220 set aside for the bench, $0.0386 in calls still out)") active=[{'node': 'l1_score'}]
  tip:  ('spend_budget', "the cycle's $0.221 share counted $0.219 billed + priced at our rate") active=[{'node': 'l1_score'}]  send_waiting=4
      7     4  flight r=2
    110   108  priced_key r=None
      1     0  race_standing r=2
      6     4  sample_scored r=2
     10     8  sample_started r=2
      0     4  send_waiting r=None
potter/capped-room: no base
potter/capped-room-apart: no base
potter/capped-unmeasured: trace []; derived []
  base: ('spend_budget', "the cycle's $0.775 share counted $0.103 billed + priced at our rate, $0.675 unreported — price unknown — counted at its hold") active=[{'node': 'l1_score'}]
```

## Appendix: the proof (REL → tip), `python /tmp/legcmp.py /tmp/r16b2-rel.out /tmp/r16b2-tip.out`
```
capo/diverged: trace []; derived []
capo/every-adoption: trace []; derived []
capo/pressed: trace []; derived []
capo/pressed-resumed: trace []; derived []
capo/replicated: trace []; derived []
capo/replicated-unread: trace []; derived []
capo/resumed: trace []; derived []
capo/seed-1: trace []; derived []
capo/skipped: trace []; derived []
capo/skipped-resumed: trace []; derived []
capo: trace []; derived []
capo/unhealed: trace []; derived []
capo/warm: trace []; derived []
capo-pobb/a-a: trace []; derived []
capo-pobb/every-adoption: trace []; derived []
capo-pobb/pressed: trace []; derived []
capo-pobb/pressed-resumed: trace []; derived []
capo-pobb/resumed: trace []; derived []
capo-pobb/skipped: trace []; derived []
capo-pobb/skipped-resumed: trace []; derived []
capo-pobb: trace []; derived []
capo-pobb/warm: trace []; derived []
controlled/arm-capo: trace []; derived []
controlled/arm-gepa: trace []; derived []
controlled/arm-potter: trace []; derived []
controlled/foreign: trace []; derived []
controlled/lone: trace []; derived []
controlled-bare/arm-capo: trace []; derived []
controlled-bare/arm-gepa: trace []; derived []
controlled-bare/arm-potter: trace []; derived []
controlled-refused/arm-gepa: trace []; derived []
controlled-refused/arm-potter: trace []; derived []
gepa/capped: trace []; derived []
  base: ('spend_budget', "the cycle's $0.114 share counted $0.0924 billed + priced at our rate") active=[None]
  tip:  ('spend_budget', "the cycle's $0.114 share counted $0.0924 billed + priced at our rate") active=[None]  send_waiting=0

gepa/every-adoption: trace []; derived []
gepa/pressed: trace []; derived []
gepa/pressed-resumed: trace []; derived []
gepa/resumed: trace []; derived []
gepa/skipped: trace []; derived []
gepa/skipped-resumed: trace []; derived []
gepa: trace []; derived []
gepa/unhealed: trace []; derived []
gepa/warm: trace []; derived []
levi/capped: trace []; derived []
  base: ('spend_budget', "the cycle's $0.295 share counted $0.293 billed + priced at our rate") active=[None]
  tip:  ('spend_budget', "the cycle's $0.295 share counted $0.293 billed + priced at our rate") active=[None]  send_waiting=0

levi/every-adoption: trace []; derived []
levi/pressed: trace []; derived []
levi/pressed-resumed: trace []; derived []
levi/resumed: trace []; derived []
levi/skipped: trace []; derived []
levi/skipped-resumed: trace []; derived []
levi: trace []; derived []
levi/unhealed: trace []; derived []
levi/warm: trace []; derived []
potter/arrived: trace []; derived []
potter/authored-arm: trace []; derived []
potter/banked-arms: trace []; derived []
potter/bench-paused: trace []; derived []
potter/bench-refused: trace []; derived []
potter/capped: trace []; derived ['readout.log', 'served.json']
  base: ('spend_budget', "backend_cell was not sent: the $0.221 cycle's share of the campaign ceiling is used up ($0.191 billed + priced at our rate, $0.0220 set aside for the bench, $0.0386 in calls still out)") active=[{'node': 'l1_score'}]
  tip:  ('spend_budget', "the cycle's $0.221 share counted $0.219 billed + priced at our rate") active=[{'node': 'l1_score'}]  send_waiting=0
      7     6  flight r=2
potter/capped-room: no base
potter/capped-room-apart: no base
potter/capped-unmeasured: trace []; derived []
potter/criteria: trace []; derived []
potter/crossed: trace []; derived []
potter/crossed-l2: trace []; derived []
potter/crossed-resumed: trace []; derived []
potter/every-adoption: trace []; derived []
potter/forked-drifted: trace []; derived []
potter/forked-origins: trace []; derived []
potter/gate-lost: trace []; derived []
potter/healed: trace []; derived []
potter/healed-cut: trace []; derived []
potter/l4-authored: trace []; derived []
potter/l4-forked-resumed: trace []; derived []
potter/l4-pin: trace []; derived []
potter/pressed: trace []; derived []
potter/pressed-resumed: trace []; derived []
potter/rebased: trace []; derived []
potter/resumed: trace []; derived []
potter/resumed-edited: trace []; derived []
potter/resumed-tail: trace []; derived []
potter/served-presses: trace []; derived []
potter/skipped: trace []; derived []
potter/skipped-resumed: trace []; derived []
potter/stepped: trace []; derived []
potter: trace []; derived []
potter/unhealed: trace []; derived []
potter/unpriced: trace []; derived []
potter/warm: trace []; derived []
potter/web-priced: trace []; derived []
9 leg lines, 89 traces: 87 compared, 2 no base
```

## Appendix: proof scripts

legcmp.py: verbatim the brief's § The proof step 3.

Proof 5 (temporary counter in `Walk.launch`, reverted; each launch appended leg home, cwd, pid, walk id, row id, and 1 if the row was already in `launched_at`):
```python
"""Proof 5: per capped leg, how many rows were launched again (a hand-back's resend) and the most launches of one row.
Each line of the log is one `Walk.launch`: leg home, cwd, pid, walk id, row id, 1 when the walk had launched that row before."""
import sys
from collections import Counter, defaultdict

again, launches = defaultdict(Counter), Counter()
for line in open(sys.argv[1], encoding="utf-8"):
    home, cwd, pid, walk, sid, before = line.rstrip("\n").split("\t")
    leg = "/".join(cwd.split("/")[-2:])
    launches[leg] += 1
    if before == "1":
        again[leg][(pid, walk, sid)] += 1
for leg in sorted(launches):
    if "capped" in leg or again[leg]:
        c = again[leg]
        print(f"{leg}: launches {launches[leg]}, rows launched twice {len(c)}, most launches of one row {1 + max(c.values(), default=0)}")
```
```
gepa/capped: launches 80, rows launched twice 0, most launches of one row 1
levi/capped: launches 181, rows launched twice 0, most launches of one row 1
potter/capped: launches 113, rows launched twice 0, most launches of one row 1
potter/capped-room: launches 128, rows launched twice 4, most launches of one row 2
potter/capped-room-apart: launches 128, rows launched twice 4, most launches of one row 2
potter/capped-unmeasured: launches 101, rows launched twice 0, most launches of one row 1
```

Proof 6:
```python
"""Proof 6: `sample_started` per (individual, walk, draw, position) on the capped legs' ledgers; max printed."""
import json, sys
from collections import Counter
from pathlib import Path

sys.path[:0] = ["scripts", "."]
from gatehouse.offline_legs import stored

homes = stored(Path(sys.argv[1]).read_text(encoding="utf-8"))
for name, home in sorted(homes.items()):
    for leg in sorted((home / name).glob("capped*")):
        rows = Counter()
        for events in leg.glob("data/projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl"):
            for line in events.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                r = r.get("record", r)
                if r.get("record_type") == "sample_started":
                    rows[(events.parent.parent.name, r.get("round"), r.get("individual_id"), r.get("walk"), r.get("draw"), r.get("position"))] += 1
        if rows:
            print(f"{name}/{leg.name}: {sum(rows.values())} sample_started over {len(rows)} rows, max {max(rows.values())}")
```
```
gepa/capped: 80 sample_started over 80 rows, max 1
levi/capped: 181 sample_started over 181 rows, max 1
potter/capped: 113 sample_started over 113 rows, max 1
potter/capped-room: 124 sample_started over 124 rows, max 1
potter/capped-room-apart: 124 sample_started over 124 rows, max 1
potter/capped-unmeasured: 101 sample_started over 101 rows, max 1
```

Digests (both trees, equal):
```
{
 "estimator": "e0fa60466fbdbb3b",
 "treatment:capo": "59b062d37b278ad1",
 "treatment:capo-pobb": "18fa9f081d40af63",
 "treatment:gepa": "2b99b32cae956b3b",
 "treatment:levi": "490f28c1c5edaa9c",
 "treatment:potter": "283d96c52150a752"
}
```

`--against` verdict lines that are not UNMOVED:
```
equals-main             parity   FAIL    @3.8s     3.6s     - of 175 MB  0.87 cpu/wall
potter/capped: against a5a57159b52952abecf0e32a2aef003cfb70ee67: UNMOVED; derived MOVED readout.log, served.json
potter/capped-room: against a5a57159b52952abecf0e32a2aef003cfb70ee67: no base; derived no base
potter/capped-room-apart: against a5a57159b52952abecf0e32a2aef003cfb70ee67: no base; derived no base
```

# wr4-judge: the offline judge proves its own keys and reads a controlled arm's files (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why (map E7).** `scripts/offline_run.py` is how every landing proves "nothing moved", and two of its own
answers go unchecked:
- a key file can embed an id cut from itself;
- a controlled arm's derived files are read from the wrong workspace.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `scripts/offline_run.py::_CAMPAIGN_ID`: substituted into inner ids. It once knew two benchmarks, so a third's
  ids embedded `cell_estimator` and the key had no fixpoint (b118 → 816e → c734).
- `scripts/gate.py`'s offline-run check. It reads "ok 2.0 s" on a kept green whose key file the next run
  rewrites.
- `scripts/offline_run.py::BehaviourTrace.derived`. It globs the arm's own workspace, while a controlled arm's
  cycles live under `controlled/data`.

**The collapse.** Two links, one commit each:
1. **A written key is a fixpoint.** No key embeds an id cut from itself, and the check proves the written
   `behaviour_keys.json` a fixpoint on its first run, without a second full run.
2. **A controlled arm's trace carries its own workspace.** `--controlled --against H` then reads every arm's
   derived files. Today it exits "`<home>/controlled/arm-capo` holds 0 cycles", the same as at `c2fa59f04`.

Close these rows:
- **Nothing checks that an offline run reproduces the keys it wrote**;
- **A controlled arm's derived files are read from the wrong workspace**.

**Data.** None. No engine code. Every leg's keys and digests are unmoved.

**Owns:**
- `scripts/offline_run.py`;
- `scripts/gate.py`'s offline-run check;
- `tests/` for the judge.

`scripts/offline_world.py` is read only.

**Done when:**
- every item is accounted for;
- a planted key that embeds itself fails the gate's check on its first run (a test);
- `--controlled --against` a base home reads every arm's derived files (give the command and its tail);
- every leg is unmoved;
- the full gate is green.

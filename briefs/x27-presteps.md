# x27-presteps: the operator's desk data lands too, by steps from the pre-release key it was written under

**BASE:** `0f4b018e3` = `arc/x27-migrate`'s tip (`0f4b018e3`): `application/maintenance/steps.py::STEPS` with nine steps
from v0.9.1's key `f61d4c9329e8295a` onward. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

## The fact (measured on a copy of the operator's desk, 12-04)

`land-data --dry-run` at your base refuses the desk's data root: "written under landing key 6d8b3a3bc9e89b5a, which no
step leaves".

That key is `7d7db809c`'s (2026-12-03, `fix(spend, holds): a run stops on what is billed…`), inside v0.9.1's
ancestry. **17 landing-key commits** stand between it and `f5d69a248` (v0.9.1):
`git log --format='%h %s' 7d7db809c..f5d69a248 -- promptpotter/application/maintenance/landing_key.json`.

The operator's word (12-04): "migrate the data by default … include today's". The desk's 15 campaigns (bench runs
from 12-02) and its one draft carry over.

**The desk's file kinds** (normalized counts):
- `projects/default/measurements/configs/<h>.json` ×276, `measurements/cells/<h>.jsonl` ×276 (+ `.lock`s),
  `measurements/index.jsonl`, `measurements/sample_folds/<h>.jsonl` ×3;
- `projects/default/optimizer_reuse/<h>.json` ×254, `banks/<h>.json` ×11, `ruler.jsonl`, `user.json`;
- `campaigns/<c>/campaign.json`, `.stamp`, `.stamp-epoch` (×10);
- `cycles/cycle_<id>/{index.json, export.json, dashboard.json, optimized.txt, readout.log, rounds/round_<n>.json}`;
- `cycles/cycle_<id>/.runtime/{ledger.jsonl, producer.lock, job.log (×2)}`. No producer is alive; every lock is stale;
- about 40 fork cycles `cycle_<id>_fork_<h>/rounds/round_<n>.json`;
- `datasets/<ds>/{dataset.yaml, origin.yaml, task.md}` ×13;
- top level: `jobs/`, `logs/`, `.cache/ledger-folds/<h>.pickle` ×271, `route_ceilings/<h>.json` ×5, `rates.json`,
  `model_capabilities.json`, `notices.jsonl`;
- `drafts`: one `d_<id>`.

## The work

- **One step per key move** from `6d8b3a3bc9e89b5a` to `f61d4c9329e8295a`, in the same registry and grammar as
  migrate's.
- Read `git diff <a> <b> -- docs/specs/data-root.generated.json` and the commits' diffs for each move.
  - Many moves changed only words or served shapes, not files. Those are empty steps: a key and a one-line reason.
  - `e51150ab7` ("the landing key reads no words") changed the key's derivation; say how its step reads.
- A step that translates names the file kinds above that it touches.
- A cache that a key voids re-cuts, as the landing already rules.

## Owns

`application/maintenance/steps.py`, and the step tests beside migrate's. Nothing else. `arc/x27-land` is landing
migrate right now; your commit lands on top of it.

## Proof

- **The fact, red at base:** a home written by `7d7db809c`'s code lands at your tip with no file dropped.
  - To build it: `git worktree add` at `7d7db809c`, then run its offline world's campaign legs, with a fork leg and a
    draft, into a home.
  - The tip then reads its campaigns: `cycles`, `evidence`, and `resume` of a paused one, which continues.
  - Its money totals equal what `7d7db809c` read.
- Migrate's facts stay green: the v0.9.1 and x25 homes.
- `land-data --dry-run` on the migrated home lists every step with its counts.
- `gate.py --changed` per link; the full gate once at the tip. The landing key does not move.

**Push:** `arc/x27-presteps`. Your **report** (`out/x27-presteps-report`, at most 250 words) covers:
- each step, with its key, whether it is empty, and the files and counts it translates on the `7d7db809c` home;
- what refuses;
- the gate's result;
- Rows to file;
- Symptoms.

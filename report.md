# r02b report

Arc `arc/r02b` = `c8f7fbf1e` (4 links on BASE `aba2adcc3`); `wip/r02b` = `295d2bd0c` (same tree).

## Checklist
- run: census (frozen leg at BASE exits 1 in `banked`: "billed $0.02268 … LLM $0.02844 of sends"; map: parent $0.01548, fork $0.02268, 8 borrowed)
- run: per link probes, `gate.py --changed` green, `--only served-values` green (file unchanged)
- run: `build_specs.py`/`build_ts_types.py`: link 1 SERVED_CONTRACT `b4c3853f014b1de0 → ed9d27aa2974f209` (one description); link 3 KEY `88d7a519e9b05eae → 0502274c00ecab27` (cycle, draft, workspace ledger rows); links 2/4 unchanged
- run: link 2 table; proof 4 (no cell paid twice)
- run: link 3 counts, states, refusals, per-kind table; home 13 files, 2.4M, longest path 198
- run: link 4 dumps (byte-identical)
- run: `gate.py --against 5ed2016cf…` at tip: every existing leg UNMOVED (decisions, derived), `potter/l4-forked-resumed` `no base`. The first pass went red; cause below.
- run: `--digests` both sides: unmoved (estimator e0fa60466fbdbb3b, capo 0a6ea75d84178122, capo-pobb 44d724e3ee2a5d44, gepa d3748ff6df94af4d, levi 17e3ff89e80866a3, potter 10e1bcb7f16170d4)

## Per link
| link | commit | promptpotter +/− | tests +/− | test_lines | test_facts | BASELINE |
|---|---|---|---|---|---|---|
| 1 | 1cc33987b | +11/−8 | 0 | 17553 | 231 | package_lines +3 (description wrap, job-chain walk) |
| 2 | d1814f72b | +38/−65 | +5/−10 | 17553→17548 | 231 | — |
| 3 | 05498e01e | +275/−50 | home +2819 | 17548 | 231 | package_lines →107120 (the step's translator) |
| 4 | c8f7fbf1e | +19/−19 | 0 | 17548 | 231 | — |

LEAN: link 2 is net −27. Link 4 is net 0 on its own, and −6 in `hierarchy_subtree.py` across links 3–4. The step is the fix's own substance.

No optimizer's decisions, requests or derived files moved; fork leg 158/158 requests byte-equal.

## The `--against` red (gate harness, not the arc)
REL's `gate-lost`/`banked-arms` children (`offline_world.py::child`, no `sys.path` insert) imported the venv's editable tree, the tip's code, and stamped KEY `0502274c…` into REL's root, which REL then refused. I rebuilt REL's world with `PYTHONPATH=<REL worktree>` (exit 0) and re-ran `--against`. This hits every chain that moves the key.

## Decided in run
- The brief expected 13/24 inner campaigns (parent/fork). Measured 15/26, the same on link 2's leg and on link 3's walked copy.
- A cell with no armed run raises `RuntimeError("promptpotter connector: no armed run's cycle asks this cell")`.
- An active-session pointer that names a moved campaign reads None afterwards (`latest_launch`'s own rule).

Wipes: none.

---
## Appendix: Rows closed
- **An outer's served overshoot shows its own calls alone** (link 1)
- **An L4 fork's inner tree is its process's, not a fact of the fork** (links 2–3)
- **A nested address's walk is spelled twice** (link 4); § R02 struck whole

## Appendix: Rows to file
- **A world's child process imports the venv's tree** (root: `scripts/offline_world.py::child` starts `python offline_world.py` with no `sys.path` insert, unlike `offline_run.py:53`): under `gate.py --against <rev>`, REL's lost-launch children run the tip's promptpotter, so any chain that moves the landing key reads `equals-main` red at REL. Holdout, for a judge chain.
- **An active session pointer outlives a moved campaign** (root: the pointer names a campaign by path in the account's tree, not by its subject): link 3's step moves a borrowed inner campaign, and the parent tree's pointer then reads None.

## Appendix: Symptoms
- `scripts/offline_run.py::banked`: a bill check is a `SystemExit`, so a bill defect leaves no leg to read (lander's check 6d).
- `domain/narration.py::on_enclosing_ray`: an inner row names its outer arm by its 16-hex id; root R24.
- `scoring_scope.py::open_diagnostic`: names its cycle in `RunControl.enclosing` while a run names its own in `cycle`, which `around_spawn` has to read both of. Root: one field for "the cycle this control is for".
- `infrastructure/store/wallet_store.py`: a `hold_id` embeds its ledger's path. Root: a hold's id is its own.
- `inner/spawn.py::_open_seat`: appends a `SpawnedRecord` on every seat, so a ledger holds several spawn lines (`cycle_state.py:199` keeps the last); link 3's step reads them by last timestamp.
- `scripts/offline_world.py:1350` `child`: see Rows to file.

## Appendix: throwaway outputs
- Link 2 table (map.py over the leg root), before → after: parent $0.01548 → $0.00972 (15 campaigns); fork $0.02268 → $0.02844 (26); borrowed 8 → 0.
- Proof 4: the fork's fresh inner run paid for no cell twice; its cells replayed from the archive.
- Link 3 walk (frozen leg copy): 136 book lines re-pointed, 8 box lines, 37 cycle indexes, 112 files moved, 8 inner campaigns moved, 37 spawn lines named their asker, 37 spawned lines carried. The second walk moves no byte, and `plan_landing` reads None after it. Box workspaces: parent 21 → 13, fork 16 → 24.
- Ordinary states: two askers → moved to the last ("1 inner campaign(s) two cycles ran"); id already in the fork's tree → left where it lies (7 moved); deleted fork → 8 moved, then the reaper reclaims the fork tree.
- Refusals: a non-id `cycle_id`, an unreadable spawn line, a torn move, and another kind's spelling (readout pointer). Each is named with the act that clears it.
- Per kind: box log, charges, command log, fold checkpoint translated; MACHINE rows and the dataset fetch cache not read; every other kind scanned, and it refuses on a spelling.
- Command proof: a set-sample-lookahead filed on a borrowed address is re-addressed to `…;in=promptpotter-self.smoke__4f54e6::cycle_62e00830a34a_fork_bb979a6c`.
- Step home walk: 17 book, 1 box, 2 index, 3 files, 1 campaign moved, 2 spawn lines; `pytest tests/edges/test_step_homes.py` green.
- Link 4: `p9.py` hierarchy dumps of the l4n (21 addresses) and l4f (37 addresses) copies, `cmp` identical.

```python
# map.py (link 2 table)
import json, os, sys
from pathlib import Path
at = Path(sys.argv[1]); repo = Path(sys.argv[2] if len(sys.argv) > 2 else "/home/user/prompt-potter-optimizer")
sys.path.insert(0, str(repo / "scripts"))
import offline_run as o
os.environ.update(o.leg_env(o.data_root(at)))
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import build_stores, inner_tree
from promptpotter.infrastructure.store.layout import inner_trees
from promptpotter.shared.identity import default_identity
from promptpotter.domain.cycle_state import LEDGER_SPEND
stores = build_stores(default_identity(), root=Root.from_env())
hops = stores.campaigns.cycle_hops()
rows = []
for tree, owner in inner_trees(stores.shared_root):
    for camp in sorted((tree / "default" / "campaigns").iterdir()):
        named = set()
        for led in camp.glob("cycles/*/.runtime/cycle_events.jsonl"):
            for line in led.read_text().splitlines():
                r = json.loads(line)
                if r.get("record_type") == "spawned":
                    named.add(r["spawned_by"].get("cycle_id", "<no key>"))
        rows.append((owner[-1].cycle_id if owner else None, camp.name, sorted(map(str, named))))
for hop in hops:
    sp = stores.campaigns.spend(hop, LEDGER_SPEND).spend
    held = [r for r in rows if r[0] == hop.cycle_id]
    print(f"cycle {hop.cycle_id}: spend {sp.total_used_usd}; inner campaigns {len(held)}")
borrowed = [r for r in rows if any(n not in (r[0], "None", "<no key>") for n in r[2])]
print("campaigns whose spawn line names another cycle than its tree's:", len(borrowed))
```

## Appendix: CHANGELOG (`### Fixed`)
- **A forked self-optimization run pays for its own inner runs.** A run that forked while resuming kept its first inner runs in the folder of the run it forked from, which was billed for them. A fork now keeps and pays for its own; existing forks are moved when the update lands.
- **Calls billed past their hold show on the outer run too.** An inner run's call that billed more than was held for it showed only on the inner run's page; the self-optimization run above it now counts it.

## Appendix: base
BASE `aba2adcc3819a1e3ee7f626a62e78318c4f85bcc`; REL `5ed2016cf9235bf9805f4e804f19c59f1cc2c744`; KEY `88d7a519e9b05eae`; `origin/main` dated Sat Dec 12 01:54:04 2026 +0100.

## Appendix: lander's checks owed
1. Write the tree fact before cherry-picking link 2 (6a).
2. Re-chain the `Step` row after r16b link 4 / r10b land; regenerate `landing_key.json`.
3. After each lands, run `pytest tests/edges/test_step_homes.py` on the merged homes, plus a second walk that moves no byte. The committed path max is 198 (≤200).
4. Holdout diff BASE..arc is empty (verified).
5. `land-data --dry-run` on the desk.
6. Brief r30i on holdouts (a)–(e), plus the `offline_world.py::child` path row above.
7. Ledger: the three rows struck, § R02 struck.

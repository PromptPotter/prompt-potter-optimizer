# r10e run 2 — report

**Base** `origin/scn/r10e` = `b77908fac`; start `origin/arc/r10e` = `4e4a54573`. One task (lead, 2026-12-17): the step home for `_breached_levers_are_member_refusals` (from-key `2a9d18bc048cc5b8`).

## Checklist
- [x] Recipe from run 1 (§ Rows to file, "Cut"): scratch worktree at `b77908fac`, `scripts/offline_world.py::_variant_edit` sets `v["pipeline_overlay"] = {"l1_critique": {"layout": {"problem_description": ["no_such_panel"]}}}` for `i == 0` when the item's `pipeline_overlay` property names `l1_critique`; `python scripts/offline_run.py --optimizer potter --straight --l4` (25 s, rc 0); landed stamp of the leg's home reads `2a9d18bc048cc5b8`; its ledgers file `l1_layout_unknown_placeholder` 41×. Scratch edit never committed.
- [x] Trimmed to the smallest tree on which the step bites and the plan proves: the L4 outer's `campaign.json` beside its one cycle ledger. Every other campaign (the inner seats, the nested justlogic run), cycle file, store, book, box log and cache dropped; bytes of the two kept files untouched.
- [x] **Home:** `tests/edges/step_homes/2a9d18bc048cc5b8/` — **2 files, 745,723 bytes** (`campaign.json` 3,649; `cycles/cycle_7cc17c755132/.runtime/cycle_events.jsonl` 742,074).
- [x] **The step's `did` on the home:** `step 2a9d18bc → 9943b7c0 (r10e: …): 6 arm line(s) carried, 4 l1_rejected count(s) re-keyed under the bench's reason, 10 lever breach(es) filed under the bench's reason, 2 round_closed line(s) carried, 2 round_proposed line(s) carried`; `plan_landing` refused None; a second walk: `nothing to translate`.
- [x] `python -m promptpotter land-data` on a copy (landed stamp at `2a9d18bc048cc5b8`): `in all: walked 1 step(s)` / `landed: proven 7 file(s)`.
- [x] `tests/edges/test_step_homes.py`: 1 passed (red at `4e4a54573`: "unbitten").

## Commit
`22651e1d0` on `arc/r10e` (fast-forward from `4e4a54573`): `test(edges): r10e link 1b: the step home a layout breach lands on`. `promptpotter/` +0/−0; test code +0/−0 (data only); `test_lines` 17847 → 17847, `test_facts` 239 → 239.

## Gate
`python scripts/gate.py --changed` against `b77908fac` (whole arc): 26 checks, 2 red, `pytest` ok, `offline-run` ok.
- `doc-claims`: `docs/specs/code-debt-cleanup.md`'s §R10 citations of `l1_wire_schema.py::_lever` (×2) and `validators.py::l1_inner_layout_applies` — expected, the lander's file (run 1).
- `surface-ledger`: `p_reads` 273 vs 272 against merge-base `b77908fac` — run 1's named symptom, already 273 at base (h10d's frozen leg); my commit moves no `promptpotter/` line. `--only surface-ledger` on the full tree reads green.
- `equals-main` not run this run (the designed `potter/l4-renamed-rows` move stands as run 1 measured it).

## Push
`arc/r10e` → `22651e1d0` (fast-forward). **`wip/r10e` was refused as non-fast-forward**: it holds run 1's `wip:` commits (`7b3599a27`), which `arc/r10e` does not contain; no force-push was made, so `wip/r10e` still reads run 1's tip. `-run1` refs untouched.

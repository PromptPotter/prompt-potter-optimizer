# h10b report

(1) done (2) done (3) done, `potter-rows` ≠ `potter` by one manifest dir, see Symptom A (4) done (5) done (6) done: 86 of 86 legs UNMOVED

**Base** `b37a54f7e` (`origin/release/next`, r10 links 1–2 landed; `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100). Landing key `88d7a519e9b05eae`, unmoved. Refs: `arc/h10b` = links 1–4 (`36fa017d2`), `arc/h10b-2` = link 6 on top (`e43a1510e`). `wip/h10b` holds a superseded `wip:` of link 6 (`e6d52e68f`). Nothing under `promptpotter/`, `webapp/`, `tests/journeys`, `scripts/{offline_world,leg_store,gate}.py`, `scripts/gatehouse`, `docs`, `CHANGELOG.md` moves (lander's check 1: empty).

**Lander's lines, verbatim.** CHANGELOG: none of mine. Held: "r10 link 2's CHANGELOG line 'An optimizer manifest may name its rows freely' is HELD (lead, 12-16) until r10b link 1 lands: under a renamed row potter stops at its first critique". BASELINE: `test_lines` 17553 → 17576 (link 1): the as-written manifests are inline bytes now, not a regex over the shipped files.

| link | commit | scripts/tests/examples | test_lines | test_facts |
|---|---|---|---|---|
| 1 | `8ac58aab2` | +95 −72 | 17553 → 17576 | 231 → 231 |
| 2 | `c6d4ce8a8` | +101 −2 (99: the home) | 17576 → 17576 | 231 |
| 3 | `c03fa55cf` | +11 −9 | = | = |
| 4 | `36fa017d2` | +10 −10 | = | = |
| 6 | `e43a1510e` | +67 −10 | = | = |

`promptpotter/`: +0 −0 everywhere. No fact added; no test deleted beyond link 1's two reconstruction helpers (`_gepa_as_key_window_2_found_it`, `_potter_as_window_c_found_it`) and `_MEMBER_LINES`/`_BAR_LINES`.

**(1)** Probes: `_MEMBER_LINES\|_BAR_LINES\|optimizers_root` 9 → 0; `landing_key()` 3 → 2. Green at base (13 passed) and unedited on r10's link 3 draft (13 passed, key `f80e8e84fca3f9e9`). `fca3f95` is gone from origin; the draft was laid as `git diff 25d9be15b 462ccb4` (r10 link 2 → draft). Window-c's potter rows cite `2512d0bab` (= `9308002ca^`): `529c5856a` isn't reachable from origin. Falsifier (`member: {node}x`) red: `StepRefusedError: …/optimizers/bare/pipeline.yaml: its rows are not each a block key under \`nodes\` holding a \`type\` line, so no \`member\` line can be placed`. Counts: 16 rows named, 4 gates declared, 4 knobs.
**(2)** Probes: homes 2 → 3; `STEPS[-1].enters` 0 → 1. Green at base. On the draft, home deleted: `no home from 437e5045d3700d5a on makes these steps count; add one at their key: ['r10 link 3: a manifest row that names its member states no type']`.
**(3)** Guard: `offline_run.py: error: --optimizer potter-rows: no such optimizer under /tmp/h_plain/optimizers`. `unreached` byte-equal before/after for capo, capo-pobb, gepa, levi, potter. `potter-rows` before: also held `application/optimizers/potter/` and `pools/` unreached; after: both reached. It still differs from `potter` by `assets/optimizers/potter/` (Symptom A).
**(4)** `optimizer-plugin` green; ledger nodes `rephrase` (24), `keep` (4); lineage variation `example:rephrase`.
**(6)** Red: `node 'reword' names 'reword/1', which \`resolved_schemas\` does not register.` Past selection (scratch, the `_entry` handed into `_schemas`'s return): first wall was mine (a second `opens` proposer is refused by `_round_plan`; the member now `adds`), then `optimizer-plugin` GREEN: 12 `reword` node records, 23 arms with `example:reword`. No `offline_world.py` wall.
**Cut (1 of 3):** `examples/optimizer-plugin/pyproject.toml` +1 line (`reword = …:REWORD`): a member registers by one entry point.

**Proof at `arc/h10b` tip `36fa017d2`:** `python scripts/gate.py` 31 checks green; `python scripts/gate.py --against b37a54f7e` green, every leg (86) `UNMOVED; derived UNMOVED`: decisions and requests unmoved for capo, capo-pobb, gepa, levi, potter, controlled, nested. `--digests` byte-equal to base (estimator `e0fa60466fbdbb3b`, potter `283d96c52150a752` …). Base world at `/tmp/hb` built green (185 s). On `arc/h10b-2` every `--changed` check is green and `--only optimizer-plugin` is red for its one reason. No wipes. Decided in-run: `reword` adds rather than opens (the bench refuses a second opener); the `-`/`+` diff literal (`_sides`) holds both sides of each manifest inline.

## Rows to file
- (under R10) **An install manifest's reach misses the shipped registries it reads.** `optimizer_manifest.py::_schemas` reads every shipped `resolved_schemas.json` for an install folder, but `selected.directories` names only its own folder, so `offline_run.py::unreached` reads shipped manifest dirs (e.g. `assets/optimizers/potter/`) as unreached for an install optimizer binding a shipped schema: an edit there rebuilds none of its legs. Re-test: the `potter-rows` probe, `unreached["potter-rows"] == unreached["potter"]`.

## Symptoms
- A. `promptpotter/application/optimizer_manifest.py:779` `_schemas`: an install folder reads every shipped registry; reach does not know it. Root: a plugin's schema has no registry of its own (r10b's schema link).
- B. `tests/edges/test_landing_steps.py` `_as_v091_wrote_it` / `_as_window_c_found_it`: rebuild older run data from today's run (planner's § Not in this chain; R29's or a step-home chain's).
- C. Row "A connector's recipe keys are core's": no committed judge (planner's § Not in this chain).
- D. `scripts/gate.py --changed` on link 6's staged examples didn't select `optimizer-plugin` (19 checks green while the check alone was red). Root: `--changed`'s selection under `examples/` (r30g's).
- E. A scratch worktree's offline run files into the main clone's shared leg store (`clone_cache()`), keyed by the git tree, so an uncommitted scratch edit can stand under a committed key. I deleted the entry it filed. Root: `leg_store.py` keys a tree that ignores dirty files.

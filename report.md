# r10 — an optimizer is a manifest of library members (report)

Checklist: (1) script A at base, links 1, 2 and the link 3 draft: run · (2) script B at link 2: run; links 3–4: NOT RUN: link 3 stopped · (3) equals-main per leg at links 1, 2 and the tip: run · (4) step walked twice, three tallies: run on a scratch home, not on a committed step home (none holds a manifest; `tests/edges` is h16b's) · (5) `optimizer-plugin` (link 2) run; `optimizer-schemas`, `definitions-open` run in `--changed` (green); `data_root` door probe run (link 3 draft) · (6) link 5: `git grep -c 'usd_sum' origin/release/next -- promptpotter/application/maintenance/landing.py` printed nothing (0): waits on r16, `r10b`'s · (7) **link 3 STOPPED; green prefix links 1–2 on `arc/r10` (`fca3f95`).**

**Why link 3 stopped.** The brief's step lands, but two holdout facts in `tests/edges/test_landing_steps.py` (h16b's) build "the manifest as an older key wrote it" by stripping `member:` lines from today's *shipped* manifest (`_MEMBER_LINES.sub`, `_gepa_as_key_window_2_found_it`, `_potter_as_window_c_found_it`). With the `type:` lines gone, their reconstruction holds neither `type` nor `member` (refused "a survivor does not load"), and the window-c fact's byte equality now sees link 3's step drop lines. `test_step_homes` also fails "no home … makes these steps count": no committed home holds `optimizers/*/pipeline.yaml`. Each needs an edit to `tests/edges/**` = a re-point, which stops the link (brief § House rules). The draft is on `wip/r10` (`462ccb4`) for `r10b`.

**Per link** (`git diff --shortstat`, promptpotter / tests; `test_lines` 17558 → 17558, `test_facts` 230 → 230 throughout):
- link 1 `82d914e`: +77 −56 / none. Probe "node-name addressing in potter" 3 → 2 (behavior_checks.py:41,289 are r10c's, untouched).
- link 2 `fca3f95`: +104 −85 / none. "one instance under its own name" 1 → 0; `Race("` 3 → 0; `class RowBuilt` 1 → 0. BASELINE `package_lines` 106849 → 106889 (link 1 +21: class-addressed `fire`/`row`; link 2 +19: Race's six read-through properties), `p_member` 12 → 13 (link 1, `NodeContext.row`).
- link 3 draft (not landed): +174 −73; landing key `88d7a519e9b05eae` → `f80e8e84fca3f9e9`, `optimizer manifest` `948dfc5a030f1c90` → `102d3e8e12f47fb7`, `check-in manifest` unmoved (generic `_Manifest[Row]` kept its field order); script A identical to link 2.

**Keys at the tip.** Fingerprints: capo 86993cb6df70e138 → d367ab88e144592e; capo-pobb c45e1ecb6a488984 → 3e0b4bca77a3a066; gepa 2a416563c31a702f → 38474b0ca45613d0; levi f24d5b2ba8f3c2e4 → be5a9e570203c605; potter 8943f49e4e252a76 → f896d8b1067b169b; estimator, world unmoved. `--digests`: estimator e0fa60466fbdbb3b both; treatment capo 0a6ea75d84178122 → 59b062d37b278ad1, capo-pobb 44d724e3ee2a5d44 → 18fa9f081d40af63, gepa d3748ff6df94af4d → 2b99b32cae956b3b, levi 17e3ff89e80866a3 → 490f28c1c5edaa9c, potter 10e1bcb7f16170d4 → 283d96c52150a752. Script A: `rows`, `manifest`, `prompt_hashes`, `levers`, `schemas` equal to base at every link. `landing_key.json`, `SERVED_CONTRACT`, `types.generated.ts` byte-equal at the tip.

**Equals-main at the tip** (`gate.py --against 838b8db73`): all 84 legs decisions+requests UNMOVED. **Derived NOT unmoved** on five potter legs: banked-arms, gate-lost, l4-authored, l4-pin, nested/potter/l4 (readout.log; gate-lost also dashboard/export/rounds). Normalized diffs show campaign/cycle ids (which carry the moved digest), wall-clock lines, and in gate-lost the cells' `answer` references' suffix; no decision or score field. Flagged for the lander, not explained to the byte.

Decisions taken: 1 (three `Race` entries, `Test.name`), 2 (shipped rows keep their names), 3 (row left whole for r10c), 4 (two row types — drafted only), 5–6 not reached.

## Appendix: Rows closed (lander files them)
- **Every member but `rewrite` is one instance under its own name** — closed (links 1, 2): every row runs its member under the row's own name (`NodeMember.built`); a member addressing another by class needs exactly one row of it.
- **A race is an instance by name whose datum is a class** — closed (link 2): "each test declares its library name; three entries of one `Race` class, which reads its test's declarations through".

## Appendix: Standing under R10
- **A member row's `type` restates its member's `kind`** — open; link 3 stopped (above); `r10b`, after h16b re-points the two edge facts and commits a step home at `88d7a519e9b05eae` holding an install manifest.
- **A plugin node's reply model has no schema registry** — open (link 4 not run), `r10b`.
- **A connector's recipe keys are core's** — open (link 5 waits on r16), `r10b`.
- **A banked L1 variant reaches the browser untyped** — whole, untouched, `r10c`'s.
- R21's **An inner seat's selection refusal is typed the operator's** — untouched, `r21b`.
- Owed holdout (row 2's): a leg whose rows differ from their members' names. Script B: `potter-rows` (every row renamed) SELECTS at link 2; its straight run (`offline_run.py --optimizer potter-rows --straight`) died `KeyError: 'potter-rows'` in `scripts/leg_store.py::reached_keys` (plans only shipped optimizers) — gates nothing.

## Appendix: CHANGELOG
- **An optimizer manifest may name its rows freely**: a row runs the library member its `member:` names under the row's own name, so one manifest can hold two rows of one member. (Link 2.)
- **Self-optimization runs ask their cells again after this update**: every optimizer's identity moves with the change, so a cell banked before it is not reused under its old key. Campaigns you already ran still resume, with a note that the optimizer changed since; the first head-to-head arm of each optimizer started after the update counts as replicate 1. (Links 1, 2. The lander words the resume claim once check 3 confirms it.)

## Appendix: Symptoms
- `potter/dispatch/facade.py::PotterView.layout` / `DispatchHub.fill`: rows (`Calls.levers`) and library names (`NODE_LAYOUTS`) mixed; a renamed L1 row would KeyError at render. Root: layouts keyed by library name, levers by row.
- `potter/l1_wire_schema.py:74,77`: reads `NODE_LAYOUTS` by a `PipelineNode` row name. Same root.
- `potter/behavior_checks.py:41,289`: `audit.nodes.get("l1_generate"/"l2_context")` by library name (r10c's file).
- `scripts/offline_run.py:2842`: joins library-keyed `packages` by row name (judge chain's).
- `scripts/leg_store.py::reached_keys`: KeyError for an install optimizer's straight run (judge chain's).
- `potter/resolved_schemas.json`: two entries no node reads (link 4's).
- `inner/tasks.py::_lever`: dumps a row under `exclude_unset`, so a field's presence in a yaml is part of an L4 outer's identity (r02's).
- `tests/edges/test_landing_steps.py:300–386`: reconstructs older manifests from today's shipped files, so any shipped-manifest reshape breaks three facts' setup (h16b's).
- Brief contradiction: link 1 "Owns" lists `behavior_checks.py`, NEVER lists its banked-reply reads; NEVER taken.

## Appendix: link 3 draft — step walked twice (scratch home), door probe
Home `a0c717d2e13faede` copy + shadows of base capo, potter, gepa (one row retyped `sampler`), the plugin, capo-pobb: first walk "1 …/my-gepa/pipeline.yaml: row 'pareto' stated type sampler, and its member 'pareto' is selector: refused at selection before, it now selects as its member's kind, 27 … dropped the `type` line their member's kind states, 3 … kind unread: no shipped member"; second walk counts nothing, no byte moves. Data-root door: base `capo/pipeline.yaml` accepted at base, refused after ("names its member, whose kind is its type: state `member` alone"); `AUTHORED_MANIFEST` count 2 → 2.

Base `838b8db736fbe8418453fd90e7ae08ef59ceaecf`; `git log -1 --format=%cd origin/main` = Sat Dec 12 01:54:04 2026 +0100. Lander's checks owed: 1–6 of the brief (1 only once link 3 lands); the holdout diff of `arc/r10` against base under tests/ and judge scripts is empty.

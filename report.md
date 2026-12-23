# lv1b report: lv1's link 2 is on `arc/lv1b`

**Base** `0ac7a0245`. **Tip** `arc/lv1b` = `b2bb0de6d`, one commit (`wip/lv1b` holds the same tree). `origin/main` last committed Fri Dec 18 12:00:05 2026 +0100.
**Verdict:** proof green but for the one red the stub allows. Link 3 not built.

**Size.** `promptpotter/`: +20/-20, tests and webapp 0. `package_lines` 114854, `test_lines` 17530, `test_facts` 239, each unchanged. LEAN: one keyword (`manifest_values(whole=)`), no new def. No fact added or deleted, no wipe, no step, no ledger hunk, no holdout file.

**Re-tests (before → after).** `exclude_defaults` in `optimizer_manifest.py` 0 → 1; "code defaults in" 1 → 0; "No knob carries a default" 2 files → 0.

**Guards at base.** A knob default is keyed: `n_variants_steer_cap` 3 → 4 moves potter's un-run material (`7cab83a4` / `00fefe98`). The one code default in all 30 members is that knob, marked `Omittable`; no knob model nests another. `manifest_values`' other readers were as briefed.

**Throwaway:** every claim of the brief holds (appendix).

**Gate** `--py --web --against 0ac7a0245`: 33 checks, 1 red, `journeys`: `test_a_waiting_send_names_holds_that_were_open` alone (56 passed). `equals-main` ok: 107 leg lines, none moved, for every optimizer and the L4 legs, so no decision or request moved.

**Digests.** Estimator equal. By the hashed dump potter's alone moves (`0bd1333c` → `77d9ef46`). With the regenerated behaviour keys all five move, so **every optimizer's L4 seats are bought again**: land this before the kept seats.

**Finding: two wording hunks move the four other keys.** `optimizer_contract.py` (`Omittable`'s docstring and `_validate`'s message) moves all five; `row_policy.py`'s docstring moves all but levi. The brief lists both under B. Dropping both files' hunks would leave capo, capo-pobb and gepa and levi unmoved, by my reading of the isolation runs, not run as one tree. `knobs.py` and `optimizer_manifest.py` move no key.

**Decided in-run**
- The panel lays `inner_nodes` per optimizer, not per seat, so the throwaway laid the knob on one seat DATASET's nodes (`justlogic/d234-held`, two seats), the others unlaid.
- The gate ran with `--py --web`; `--release` checks were not asked.

**Not closed:** an `Omittable` knob holding a formula text (`PartText`) whose DEFAULT names a non-role campaign part, or calls a function past revision 1, still adds `knob_text_reads` to the hash, so declaring it re-keys. No such knob exists. E2's texts should be checked against this.

## Appendix: link 3's lines at this tip

Under each row of `promptpotter/assets/optimizers/potter/pipeline.yaml`:
```yaml
  paired_election:
    optimizer:
      param_keys: [next_parent]
  pobb:
    optimizer:
      param_keys: [epsilon, stops_on]
```
Loaded in a scratch tree: accepted, potter's treatment digest equal to the tip's. `lever_schemas` serves each with its knob's description and:

| lever | schema | default |
|---|---|---|
| `paired_election.next_parent` | string, enum crowned, not_lost, leading | not_lost |
| `pobb.epsilon` | number, over 0.0, under 0.5 | 0.05 |
| `pobb.stops_on` | string, enum p_best, e_process, off | p_best |

These are pre-E2 names and values. Where E2 renames or retypes `stops_on` or `epsilon`, re-read both the keys and the schema on the merged tree.

**`crown`'s condition FAILS at this tip.** With `param_keys: [next_parent, crown]` and `param_allowed_values: {crown: [paired_point, sign_test]}`:
- it loads, and `lever_schemas` still serves all three enum values: the row's menu does not narrow a knob;
- an off-menu `crown: e_process` laid on the row is accepted.

Today's enum comes from the `Literal`. If E2 makes `crown` a free text, the menu would be neither served nor enforced without a `.py` edit (`optimizer_manifest.py::ManifestSelection.lever_schemas` and a refusal). So file `crown`, unless E2 itself adds that read.

## Appendix: behaviour keys and digests

| built-in | key base | key tip | treatment base | treatment tip |
|---|---|---|---|---|
| capo | `d1d7f3123b0170b6` | `65bc4542151190a3` | `715296c36fa4abf2` | `40667827dd4e54b8` |
| capo-pobb | `36385e88039149ea` | `9c72b9b23eb2f868` | `a86e102a0187d61c` | `bddfbaa2cfead87d` |
| gepa | `a726c90f16e7c772` | `911f03092eff8950` | `e56aaffc36050d91` | `74647c6bd69d8ea3` |
| levi | `9ca4237da1e309ef` | `6388c16a3fd363c7` | `21783fb7441e9086` | `ea590bc9aa263830` |
| potter | `8787437d78b4d73b` | `6e026937c0dbfe40` | `0bd1333c2cf7e2d7` | `325ee5247153e9df` |

Base's committed keys regenerate unchanged at base. Estimator `0eaf045f5b3b9f0f` at both.

Un-run material on the tip's own traces, one file at a time read at base (first 6 hex):

| tree | capo | capo-pobb | gepa | levi | potter |
|---|---|---|---|---|---|
| tip | 987c82 | fd2d91 | ea1a59 | 9f4713 | 2eeaac |
| `optimizer_contract.py` at base | d19de4 | b327ae | 41b95b | 000df6 | 485f6b |
| `row_policy.py` at base | 2ab346 | 0debbd | a1a172 | 9f4713 | 0b507f |
| `knobs.py` at base | 987c82 | fd2d91 | ea1a59 | 9f4713 | 2eeaac |
| `optimizer_manifest.py` at base | 987c82 | fd2d91 | ea1a59 | 9f4713 | 2eeaac |
| base whole | d3f027 | 39cf83 | fb42b3 | 000df6 | 7cab83 |

## Appendix: the throwaway, `promptpotter-self/smoke` on the offline world's mixed panel (five seats, two datasets)

Scratch knob: `ElectionKnobs.probe_knob`, `Omittable`, default 7. Committed behaviour keys held fixed (as they stood at base), so the behaviour half is equal by construction: this proves the manifest half.
```
tree                      seat                    Treatment.manifest  cell_key          filed probe_knob
base                      d234/seed-0             4adb5bd42c475c9c    4f167b2d2a76d211  -
                          d234-held/seed-0        4adb5bd42c475c9c    1a86013ed3e36755  -
tip                       d234/seed-0             ad6b8910e6f20b8d    803df5e5197d1b8b  -
                          d234-held/seed-0        ad6b8910e6f20b8d    a3c1771a699d50ff  -
tip + knob, unstated      d234/seed-0             ad6b8910e6f20b8d    803df5e5197d1b8b  7
                          d234-held/seed-0        ad6b8910e6f20b8d    a3c1771a699d50ff  7
laid 9 on d234-held       d234/seed-0             ad6b8910e6f20b8d    803df5e5197d1b8b  7
                          d234-held/seed-0        397a8a81f2571a51    26007ce502d16fe2  9
spelled 7 on d234-held    d234/seed-0             ad6b8910e6f20b8d    803df5e5197d1b8b  7
                          d234-held/seed-0        ad6b8910e6f20b8d    3231823e17c8363b  7   (root id moved)
```
The three other seats (d234 seeds 1 and 2, d234-held seed 1) read alike.
- base → tip: only `Treatment.manifest`, so the digest and `cell_key`; root ids, prompt hashes and the filed `manifest_laid` equal (`n_variants_steer_cap: 3` still filed).
- tip → knob unstated: nothing moves but the filed dump, which gains `knobs.paired_election.probe_knob: 7`; `measured_values` equal.
- laid off its default: `measured_values` moved. Spelled at its default: equal.
- Shipped `pobb.epsilon` 0.05 → 0.06, `d234-held` laying its own 0.07: every d234 seat's manifest and key move, no d234-held seat's does.

**As the brief's limit says,** a new knob is still un-run member code and re-keys its optimizer's behaviour.

## Rows closed

None whole. R33's "links 2 and 3" loses link 2.

## Lines for the lander

- `code-debt-cleanup.md:47` and `:475`: R33 PARTLY (lv1 links 1 and 2); next link 3; its T moved again, and its keys gain B.
- `code-debt-cleanup.md`, "Structure with no lever": `crown`'s condition failed, as above.
- CHANGELOG: "Every built-in optimizer's key changes" already covers this if it ships in the same release as link 1. No line of its own.

## Rows to file (R33)

- **A row's `param_allowed_values` does not bind a member knob** (`application/optimizer_manifest.py::ManifestSelection.lever_schemas`): the menu loads, is served nowhere and refuses nothing. Root: a declared lever's menu is one read, served and enforced at the same door. **Re-test:** declare `paired_election` with `param_keys: [crown]` and `param_allowed_values: {crown: [paired_point]}` in a scratch manifest; the served enum has 3 values, target 1, and laying `e_process` is accepted, target refused.

## Symptoms

- `application/optimizers/row_policy.py` (`RowKnobs`) and `application/optimizer_contract.py` (`Omittable`): prose edits move behaviour keys, though `scripts/offline_run.py::_unvouched` says a docstring keys nothing for a def. Suspected: a class read by definition keeps its docstring.

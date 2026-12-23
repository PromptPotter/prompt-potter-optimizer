# lv1 report: link 1 of 3 is on `arc/lv1`; links 2 and 3 wait on e2b

**Base** `2a7ecf5d0`. **Link 1** `03face623`, proof green but for the two reds below. **Links 2, 3 not built:** at this report e2b is interim (its link 3 building, nothing on `arc/e2b`), so the stub stops the chain here.

**Size.** `promptpotter/`, `tests/`, `webapp/`: +270/-87. `package_lines` 114676 → 114856 (BASELINE raised on this branch): the tail step is about 90, the rest the lever's schema, its refusal and its serving. `test_lines` 17540 → 17540, `test_facts` 239 → 239. No fact added.

**Probes (before → after).** `outer_levers` in `promptpotter/` 11 → 0; "the knobs are left out" 1 → 0; `pipeline_schema.view` in `l1_wire_schema.py` 1 → 0. WAITS-ON held; `n_variants_steer_cap` is keyed (`ac5adf2d` / `3f3b1098`).

**Gate** `--against 2a7ecf5d0`: 33 checks, 2 red.
- `journeys`: `test_a_waiting_send_names_holds_that_were_open` alone, the known red.
- `doc-claims`: `roadmap.md` twice cites `LlmNode.outer_levers` (yours, below); `code-debt-cleanup.md` cites `archive_row.py::Grading`, red at base too.

**Decisions:** every leg of every optimizer UNMOVED, L4 legs included. **Requests:** my own compare of the stored request files, tip against base: equal on every leg.

**Expected move that did not show.** The L4 outer's L1 wire gains `l2_context.layout` and `l3_plan.layout` (throwaway, whole chain), but no leg sends them: `bundle.py::l1_target_schema` holds a prompt node the cells never saw run, and no leg's inner run fires L2 or L3. So **no leg covers either layout on the wire**. Member rows are not held there.

**Digests:** all five treatments moved, as listed; estimator equal. Behaviour: potter alone moved for this link.

**Behaviour keys are stale at base.** `behaviour_keys.json` at `2a7ecf5d0` is not what that tree generates: `offline_run.py` there rewrites all five. Regenerate at your landing.

**Decided in-run**
- The landing key hashes stored schemas and this link moved none, so the step would never have run. `RunWiringRecord.manifest_laid` now refuses a leaf the manifest hash does not read, `optimizer` among them: that moves the key to `2a71371244721ad2`. `domain/records/run_wiring.py` was not in Owns.
- `resolved_overrides` refuses an undeclared knob but passes call settings: `family.yaml` tells an operator to steer an inner node's `model` on a fork.
- A lever's start is said in its description ("Starts at …"), as the closed wire drops `default`.
- A switch needs no line: `ManifestSwap` has no `optimizer`, and its node comes with its source's block.

**Not proven:** a standing L4 outer's resume after its seats' keys move. No step home still holds an L4 outer at the tail.

## Appendix: digests

| treatment | base | tip |
|---|---|---|
| capo | d43ea25852bcef98 | 60ae204a60681725 |
| capo-pobb | 9e17a8454f79a54a | f5d7715b66164d3b |
| gepa | 5d35a45e156bad11 | b3ce00d919c8b814 |
| levi | c0c8341de31f5ca1 | 7148dfa237c03112 |
| potter | c8602cf3c96fb307 | cd01c0181e58f464 |
| estimator | 0eaf045f5b3b9f0f | 0eaf045f5b3b9f0f |

| behaviour | committed at base | regenerated at base | tip |
|---|---|---|---|
| capo | e547ab2cee2e27d0 | 634465519ff529a3 | 634465519ff529a3 |
| capo-pobb | d231bf2700150b69 | 4bc59d6c59d2a485 | 4bc59d6c59d2a485 |
| gepa | 7eff47c84509014e | fc4b62d661dfd90d | fc4b62d661dfd90d |
| levi | e0bdb702629b9760 | 3c39b95ef1facab2 | 3c39b95ef1facab2 |
| potter | 2f224d6f9ee54b11 | 6ce9101ff2e3f074 | 55083e37e9d6db50 |

## Appendix: the throwaway, `promptpotter-self/smoke`

Shipped manifest, base → tip:
```
pipeline() equal; own schema equal; running, scored, offers equal; origin id and params equal
wire: gained {l2_context.layout, l3_plan.layout}, lost none, changed none
seat 1 cell_key 3359a3e38352071e -> 087bbe6fa845c44d
seat 2 cell_key 7e59cbd1c1943853 -> 347df9d24e08d657
  both: root id, rounds, parts equal; treatment.manifest c9357bee8cde965c -> 4adb5bd42c475c9c,
  treatment.behaviour f0cc44f7e73ceabe -> 465b25a993f1da31, every other field equal
outer root cycle id cycle_d98d309c32a9 -> cycle_294633fd8739 (it reads the seats' keys)
```
Tip → tip with `paired_election: [next_parent]` declared in a scratch shadow:
```
every seat's cell_key and Treatment equal; origin id and params equal; own schema equal
pipeline() gains paired_election, off the walks, fired_on [default]
wire: gained {paired_election.next_parent}, enum [crowned, not_lost, leading], "Starts at \"not_lost\". ...", changed none
no arm            own {}                                              justlogic.d234__07550c0fadbe
the seat's value  own {}                                              justlogic.d234__07550c0fadbe
leading           own {paired_election: {next_parent: leading}}       justlogic.d234__12b992a5c9f4
crowned           own {paired_election: {next_parent: crowned}}       justlogic.d234__acb9aab1fa2e
undeclared        OptimizerOutputError: pobb: its row in optimizer 'potter' declares no lever ['epsilon']
model steer       passes                                              justlogic.d234__c5d4193394a2
```
An ordinary campaign's setup screen was compared through the schema it reads (`own schema`, every row's params), not by calling `optimizer_setup`. That `owners` refuses two seats running one declared lever at two values was not exercised.

## Appendix: the data step

`b4a64a69a794c846` → `2a71371244721ad2`.
- `gate.py --only step-homes` green: 7 of 14 homes carry something at this step, and a second walk counts nothing.
- On a copy of base's own nested L4 leg (written at the key it leaves): 46 launches carried, 5 L4 seats counted bought again (all "cost unknown"), a second walk counts nothing.
- A ledger that files no manifest (`manifest_laid` null, from an older launch) has nothing to carry, so its seats are bought again and are NOT counted. The count is a floor.
- Shadow manifests: base's shipped `potter` as a shadow (LF and CRLF) gains its four lines. Refused by name: a plugin's member in a shadow of a shipped optimizer that states no `param_keys`; one of the four rows stating other `param_keys`; `optimizer: null` spelled out on one of those four.

## Rows closed

None in `code-debt-cleanup.md`. In `roadmap.md` § L4 closure item 9: its first half (link 1).

## Lines for the lander

- `roadmap.md:426` and `:446`: `application/optimizer_contract.py::LlmNode.outer_levers` → `application/optimizer_contract.py::NodeMember.lever_schemas`, declared by a manifest row's `optimizer.param_keys`.
- `roadmap.md` § "One measuring loop": its switches are knobs; none is a lever until link 3 declares `paired_election.next_parent` and `pobb.{epsilon, stops_on}`.
- CHANGELOG: "An L4 run can vary an optimizer's settings, not only its prompts: a manifest row lists the settings an outer run may write." True for a manifest that lists some; the shipped ones do from link 3.

## Shared files touched

`maintenance/steps.py`: the tail, one reader on `_ManifestLines` (`line`), the docstring of `_b1b_seats` (reused). `optimizer_manifest.py`: the defs the brief names, `_lever_keys`, `_knob_fields`, `_refuse_undeclarable_levers`. `scripts/complexity_ledger.py`: `package_lines`. No holdout file.

## Rows to file (the lever root)

- **Spend levers** (`adaptive_queue.sp_budget_round`, `l1_generate.{n_variants, recombine}`, `mating.offspring`): not until L4 is read per dollar; `sp_budget_round` first needs `tasks.py::overrun_split` asked of the ARMED plan at the arm's door.
- **The behaviour key's two halves** (a knob's field, and the branch reading it at a new value): new behaviour as a new member in a file the roster does not reach. R19's successor.
- **Nothing refuses a shipped manifest that states an `Omittable` knob.**
- **`crown` as a lever**, if link 3's condition fails; #97's window × fidelity value and NPO's point have no knob.
- **Holdout: an L4 leg whose authored arm writes a declared knob** (`potter/l4-authored`, `next_parent`).
- **Holdout: an L4 leg whose inner run fires L2**, so an escalation's `layout` lever is on a wire some leg sends.
- **`family.yaml`'s `checkin` narrowing names no node** (inert).

## Symptoms

- `application/maintenance/steps.py::_b1b_seats` globs every inner campaign on the seat's dataset, so one unpriced cell anywhere reads its cost unknown.
- A data step whose shapes do not move the landing key can never run (`landing.py::pending_steps`); this link had to move a type to ship one.

## To resume

Merge `origin/arc/e2b` into `arc/lv1` once e2b reports complete, then links 2 and 3 as briefed; push to `arc/lv1-2`.

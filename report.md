# l1c report: a citation is scored, never a refusal

Base `c276e84c6`; `origin/main` Fri Dec 18 12:00:05 2026 +0100. Tip `a822178` on `arc/l1c`: one link, complete.
`wip/l1c` holds the same tree in three `wip:` commits.

**Please rule: capo and gepa arms inside `controlled/` read MOVED.** The stub stops the chain on a moved capo or gepa
leg. I went on, because none of their choices or requests moved:
- The capo, capo-pobb, gepa and levi entries, keys and treatments are all unmoved.
- In `controlled/` and `controlled-bare/` the capo and gepa arms' `rounds` are equal. They share one harness and ruler with
  potter's arm: `backend_cells` rose by 20 for all, and the moved requests are all potter's `L1*`/`L2*`.
- In `controlled/` alone, `level_series` (ability on the shared ruler) moved, and `export.json` and `readout.log` with it.

**Lines:** `promptpotter/` +52/-64; with `webapp` +95/-105; tests +0/-0. `package_lines` 114674 to 114661 (ceiling set
to it), `test_lines` 17530 and `test_facts` 239, both unmoved. No fact added; none pinned the validator.

**Gate** (`gate.py --against c276e84c6`, 33 checks), 2 red:
- `journeys`: 56 passed, 1 failed: `test_a_waiting_send_names_holds_that_were_open`, the red the stub expects at base.
- `equals-main`: moved, as above and in the appendix.

| Key | base | tip |
|---|---|---|
| landing key | `b4a64a69a794c846` | equal |
| `SERVED_CONTRACT` (descriptions) | `6a3f2e02a4acefb4` | `dcdf93d598c487c6` |
| potter behaviour | `0fc16ca55c057e81` | `516671b3c9e7856d` |
| estimator | `0eaf045f5b3b9f0f` | `f1a655406f5fbd86` |
| `treatment:potter` | `644dfbd5fffec890` | `3aa80ab5270b8fdf` |

**Decided in-run**
- `ValidatorContext.groundings: Mapping[str, EvidenceGrounding | None]`, keyed `variants.<i>`. A variant no arm names is
  absent: unknown, never an offence.
- One reason per variant, in order: `missing`, `in_no_panel`, `uncitable=<panel>`, peaked axis.
- The CLAUDE.md probe reads `promptpotter/application/*.py`; over the whole folder it counts its own comment.
- `paper/README.md` says nothing about a citation rejecting, so it is untouched.

No wipe, step or paid call. The webapp heading passed `tsc`, eslint and vitest; nobody has looked at it in a browser.

# Appendix: proofs

1. **Scripted miss** (potter straight, round 2, `variants.2`). Base: `cut`, reason null, `citation_not_in_panel`; the check
   read "3/3 variants cite a panel". Tip: `measured`, no failure, grounding null; the check reads "1/3 variants lack valid
   evidence: C3(in_no_panel)".
2. **A quote of the prompt under edit.** Base: refused. Tip: `field="rendered_prompt"`; where the citable `diagnostics`
   holds it too, `diagnostics`.
3. **Each state at the tip**, with the check's verdict:

   | State | Grounding | Check |
   |---|---|---|
   | in a citable panel | that panel | pass |
   | stall licence | `stall_exploration` | pass |
   | only in a panel not citable | that panel | fail, `uncitable=rendered_prompt` |
   | in no panel | null | fail, `in_no_panel` |
   | empty, TIGHT budget | null | fail, `in_no_panel` |
   | not said | null | fail, `missing` |
   | no arm names the variant | absent | pass |
4. **Request** `L1GenerateOutput_0`: `response_format` equal; the prompt differs by the one deleted clause.
5. **Old round.** The base run's round 2, read at the tip through `closed_round`: arm `7eaddded5ef96481` is still `cut`,
   `invalid`, kind `invalid`, its key unmoved.

**Treatment** as `campaign.json` files it: `prompt_hashes` `121171738f20a59a` to `332b3c57c1039eee`; `manifest`
`844951d8058f8727` equal. That tip leg ran before the keys were regenerated, so its filed `behaviour` still reads as at
base; `treatment:potter` in the table is the digest with both parts moved.

**Re-tests** (base to tip): `CITATION_NOT_IN_PANEL` in application `*.py` 1 to 0; `_shared_words|_first_unshared` 4 to 0;
"which rejects" 1 to 0; "rejected mechanically" 2 to 1; "Grounded in" 1 to 0. Every guard held at base.

**Round-1 conformance:** `git grep` over `promptpotter` and `scripts` finds it in potter's own `l1.py` and `members.py`
alone. No L4 proxy names it.

**First moved entry of `decisions.rounds`, per moved leg.** A leg not listed has equal rounds; its requests may still
differ by the deleted clause.
- `rounds[2].arms.C2.3.failures`, 1 to 0 (the freed arm): `potter` (straight), `arrived`, `every-adoption`, `every-judge`,
  `forked-origins`, `graded-fitness-resumed`, `healed`, `healed-cut`, `pressed`, `pressed-resumed`, `renamed-rows`,
  `resumed`, `resumed-edited`, `skipped`, `skipped-resumed`, `stepped`, `unpriced`, `warm`, `nested/potter`, and
  `arm-potter` and `foreign` under `controlled/`, `arm-potter` under `controlled-bare/`.
- `rounds[0].arms.C0.prompts.*.answer_format` (the origin's own text): `l4-authored`, `l4-forked-in-walk`,
  `l4-forked-resumed`, `l4-pin`, `l4-renamed-rows`, `l4-replayed`, `l4-seat-refused`, `nested/potter/l4`.
- `crossed`, `crossed-resumed`: C2.1's elimination, p_best 3.9% to 4.0%, now over 3 priors instead of 2.
  `crossed-l2`: C2.3 is now eliminated by the race.
- `rebased`: round 2's three arms hold the same cells in another order, and nothing else in its rounds moved. I read that as
  the ruler holding the freed arm's cells from the rounds the rewind left; inferred, not traced.

# Rows closed
- This brief's root (never filed): **a variant is lost to its citation**.

CHANGELOG: a proposed prompt edit is no longer dropped because the reason it quoted could not be found; the run measures it
and the round reports where the quote was found.

# Rows to file
- **The judge's comment is stale** (`scripts/offline_world.py::_variant_edit`, "so its arm is refused"): the retyped
  citation now scripts the `in_no_panel` score. A one-line edit.
- **No offline leg walks an L1-refused arm any more** (holdout). The world's one scripted L1 refusal of a parsed variant is
  gone. Recounted: no fact in `tests/journeys` and no line of `scripts/offline_run.py` names that arm. The holdout: script
  one variant whose anchor its field holds twice (`edit_anchor_not_one_span`).
- **`mask/load.py::_mask_eligible` drops an arm carrying any failure, fatal or not**, while the live election asks
  `invalid`. Root: one eligibility rule. Re-test: an arm with a stripped phantom node reads the same in both. (Carried from
  the brief, not re-verified.)
- **A vocabulary member with no producer** (`ValidationReason.CITATION_NOT_IN_PANEL`), kept for banked rounds.

# Symptoms
- `promptpotter/application/runner/round.py:325` (`_one_arm_each`): two variants building one individual keep the first's
  grounding, so the second is scored on the first's quote. Suspected root: grounding is said per reply item but filed per
  individual.

# l1c: a variant is never lost to its citation

**ROOT (new; the lander files it):** potter's `CLAUDE.md` says a validator either REJECTS (`validators.py`, a
`ValidationFailure` the layer heals) or SCORES (`behavior_checks.py`, onto the round's facts), never both. The
citation check sits on the wrong side. `validators.py::l1_evidence_grounding` REJECTS a variant whose quote no citable
panel holds, before a cell is measured, though the edit is valid and no election, ruler, stop or key reads the
grounding. **The root sentence:** where a citation was found is a fact about the proposal, filed on its lineage and
scored at the round's close; it is never a reason to discard the individual.

**Why this is "impossible" and not "rarer".** Not every provider enforces a wire schema (line 1 of `validators.py`), so
any offered-set wire (a row id or a line id in place of the quote) still needs a parse twin, and what that twin does
with an off-set answer is the same question: discard or keep. Narrowing the wire and re-asking both leave the discard
standing. Only removing the discard removes the loss. Both were weighed and are **not built**:
- *A citation chosen from an offered set.* Rows carry `[#id]`, lines do not; a header, a critique line or a
  `mutation_memory` row has no id to offer, so every citable panel's rendering would change (a measurement change on
  every dataset) to close a claim nothing downstream reads.
- *The schema repair ask* (`infrastructure/llm/openai_compat.py`, `RETRY_SCHEMA_REPAIR` then `RETRY_CLEAN_REASK`). It
  is a whole-reply ladder, each rung a full paid call, and a ladder that fails loses every variant of the reply
  (`l1.py::l1_generate` returns no proposals). Riding it turns one variant's miss into a second bill and, failing, the
  round's loss.
- *A non-fatal failure* (`domain/failures.py::_NON_FATAL_REASONS`). Banked rounds hold `Cut(reason=None)` arms whose
  only failure is this one; turned non-fatal they fail `arms.py::Cut._invalid_carries_no_reason` on load and re-key
  (`arm_key`), and `mask/load.py::_mask_eligible` drops every arm that carries any failure.

**What the grounding buys downstream (census at BASE, every reader):**
| Reader | Reads | Decides |
|---|---|---|
| `validators.py::l1_evidence_grounding` | the quote against the citable panels | the discard (this root) |
| `behavior_checks.py::_check_evidence_grounding_present` | the wire variant: missing, or a peaked axis cited with no rebut | a round fact (`behavior_pass_rate`, round-1 conformance); its docstring hands "whether a panel holds the quote" to the validator |
| `behavior_checks.py::_check_targets_a_cluster` | the wire variant's `row` against `targets_rows` | a round fact |
| `domain/dashboard_rows.py`, `webapp/components/node-surface/L1Variants.tsx` | `lineage.evidence_grounding` | display ("Grounded in", shown today over a refused quote too) |
| `l1_failures._validation_block`, `mutation_memory`, `inner/transcript.py`, the readout | the `ValidationFailure` | the next round's L1 and L2 read one line per refusal |
| `l1.py::l1_readout`, `yield_facts`, the yield line of `dispatch/injections/panels.py` | the failure, as a fatal reason | `l1_yield`, `l1_rejected`: a citation refusal lowers the yield the next prompt and the round's facts show |
| `l1.py::_compute_round_1_verdict` | the checks' pass count | round-1 conformance: one failed check reads `degraded`, two `broken` |
| `domain/l4/proxies.py::_spoiled` | `arm.invalid` over a round | an L4 cell's round counts as spoiled where every proposal was refused |

The field itself stays on the wire, first in `L1Variant`: field order is generation order, so its work is upstream (the
generator picks evidence before it states a mechanism), and that is untouched.

**Rows it dissolves:** none filed; the lander files the root with this chain's close. **One link.** Model: Opus. Chain
id `l1c`. Push only `wip/l1c`, `arc/l1c`, `out/l1c-report`. No paid call, no xdist, no WSL gate.
**BASE:** `c3f35f463`. Start with `git checkout -B arc/l1c c3f35f463`. Cite defs, recount.

**FILE SET** (any other file is a cut):
- `promptpotter/application/optimizers/potter/validators.py`: `l1_evidence_grounding`, and `_shared_words`,
  `_first_unshared` (deleted: they word the refusal alone).
- `promptpotter/application/optimizers/potter/l1.py`: `l1_generate`'s call, `_behavior_per_round`.
- `promptpotter/application/optimizers/potter/behavior_checks.py`: `ValidatorContext`,
  `_check_evidence_grounding_present`.
- `promptpotter/domain/opt_search_point.py`: `EvidenceGrounding`'s docstring and `field`'s description (words only).
- `promptpotter/assets/optimizers/potter/pipeline.yaml`: one clause of `l1_generate/1`'s `answer_format`.
- `promptpotter/application/optimizers/potter/CLAUDE.md` § L1: one rule line with its probe.
- `webapp/components/node-surface/L1Variants.tsx`: the heading over the quote, and its test where one names it.
- Docs that say a citation rejects, each hit read: `docs/concepts/dispatch-hub.md`,
  `docs/research/structured-output.md`, `.claude/skills/potter-self/SKILL.md`, `paper/README.md`. Never
  `docs/research/benchmarks.md` (history).
- Generated files, regenerated on your branch, never hand-edited.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function.** Proof is the probes, the printed throwaways, `gate.py --changed`, and at the tip
   `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **No judge file and no step:** `scripts/offline_run.py`, `scripts/offline_world.py`, `scripts/leg_store.py`,
   `scripts/gatehouse/*`, `scripts/gate.py`, `tests/journeys/*`, `application/maintenance/steps.py`.
   `offline_world.py::_variant_edit` scripts a retyped citation on turn 1's third variant with the comment "so its arm
   is refused": the script is your in-tree proof; the stale comment is the lander's (§ Report).
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
4. **The wire does not move.** `dispatch/schemas.py::VariantEvidenceGrounding` (its docstring and field descriptions
   are sent) and `dispatch/l1_wire_schema.py` are read, never opened for a write. Print one `l1_generate` request's
   `response_format` at base and tip: equal.
5. **`domain/failures.py` is not edited.** `ValidationReason.CITATION_NOT_IN_PANEL` stays, fatal, with no producer:
   banked rounds hold arms that were refused under it, and that is what happened (decision 5).
6. One commit naming `l1c link 1`; push `wip/l1c` after it. The co-author line names your model.

**GUARDS** (at `<BASE>`; any false: stop, build nothing, say which):
| Guard | Check | Must print |
|---|---|---|
| one producer | `git grep -c "CITATION_NOT_IN_PANEL" <BASE> -- promptpotter` | `potter/validators.py` 1, `domain/failures.py` 1 |
| one caller | `git grep -c "l1_evidence_grounding(" <BASE> -- promptpotter` | `potter/l1.py` 1, `potter/validators.py` 1 |
| the diagnostic's only users | `git grep -c "_shared_words\|_first_unshared" <BASE> -- promptpotter` | `potter/validators.py` 4 |
| the check defers to the validator | `git grep -c "which rejects" <BASE> -- promptpotter/application/optimizers/potter/behavior_checks.py` | 1 |
| the prompt promises a rejection | `git grep -c "does not hold is rejected mechanically" <BASE> -- promptpotter/assets` | `potter/pipeline.yaml` 1 |
| the world scripts a miss | `git grep -c '"retyped"' <BASE> -- scripts/offline_world.py` | 1 |
| the keys, recorded | `SERVED_CONTRACT`; `landing_key.json`'s `key`; `behaviour_keys.json`; `--digests` | as printed |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Symptoms (the planner counted these off banked round files; the lander holds the homes)
1. **A paid L1 reply's valid edits are discarded for a string match.** An L4 pilot on `trec-coarse-8b`
   (minimax-m3.1-flash, temperature 0), inner rounds read off `rounds/round_*.json`: 19 of 87 proposals refused, every
   one for `citation_not_in_panel` alone; in round 1, 14 of 24.
2. **The rate drifts with the hosted model, on unchanged code.** The same dataset, origin and seeds in December
   refused 2 of 39 and 0 of 39 in round 1. A control today on December's code refuses 5 of its 21 round-1 proposals.
   Whether this tree's changes since add to it is not settled at this sample, and after this chain it no longer
   matters to the loss.
3. **Whole rounds are spoiled.** In 4 of the pilot's 31 proposing rounds (1 of the control's 22) every proposal was
   refused for its citation: an L1 call billed, no cell measured, and `l4/proxies.py::_spoiled` true.
4. **The refused quotes are the parent prompt's own text**, the same string as the edit's anchor ("answer with one
   code …", "classify the question by the type of …"). `rendered_prompt` is `citable=False` on purpose
   (`dispatch/bundle.py::_Injection`), so the generator's stated reason is the line it rewrites.
5. **Every freed arm is a new individual.** By `sp_hash`, none of the 19 (or the control's 5) equals its round's
   reference arm or a sibling: all would walk cells. (`detect_invariants`' `repeat_variant` was not replayed.)
6. **A prompt reminder does not end it.** `docs/research/benchmarks.md` (arm A2, "the citation is never the edit's own
   anchor"): the refusal lines fell from 22 to 13 and did not reach 0.
7. **The pane says "Grounded in" over a quote no panel holds** (`L1Variants.tsx`: the quote is the reply's, the panel
   the arm's, and the heading shows with the panel absent).

## Decided
1. **`l1_evidence_grounding` returns the grounding and no failure.** Its answer is `EvidenceGrounding | None`.
   `l1_generate` adds nothing to the child's `failures` from it. No other validator changes.
2. **Four states, each on disk:**
   - *found in a citable panel*: `EvidenceGrounding(field=<panel>, …)`, as today;
   - *the stall licence* (an empty quote where `citable` offers `STALL_EXPLORATION`): as today;
   - *found only in a panel that is not citable*: `EvidenceGrounding(field=<that panel>, …)`. The search reads the
     citable panels first, in today's order, then every other rendered panel (`filled.rendered`); the row rule is
     unchanged. `field` then names `rendered_prompt` for every quote of symptom 4. Whether a panel is citable is the
     registry's fact (`injection_table()[name].citable`), asked by the check, never copied onto the lineage;
   - *held by no rendered panel, or empty with no licence, or not said*: `lineage.evidence_grounding` is `None`, as it
     is for a refused arm today; the filed reply keeps the quote (`variants.<i>.evidence_grounding`) and the round's
     check names the variant (decision 3).
   No model's shape moves: `field` stays a `str`. **The lineage alone still cannot tell "not said" from "found
   nowhere"** (true at base, where only the failure did): the round's check fact (`missing` against `in_no_panel`)
   and the filed reply through `built_from` derive it. Putting it on the lineage means a nullable `field`, which
   moves the landing key and owes a step in `steps.py` (shared with e2b, lv1 and r24g): not built here, and the one
   contested choice of this brief (operator item 5).
3. **The existing check scores it.** `_check_evidence_grounding_present` counts, beside `missing` and the peaked-axis
   offence, a variant whose arm's grounding is `None` though it quoted (`in_no_panel`) and one whose `field` is not
   citable (`uncitable=<panel>`). It cannot find a quote itself (the audit banks no panel text), so
   `ValidatorContext` gains one field, filled in `l1.py::_behavior_per_round` off `round_data`'s proposed arms by
   their `built_from` item `variants.<i>`: per variant, the arm's `lineage.evidence_grounding`. The check's docstring
   stops naming a rejecter; its pass message says what it counted.
4. **The prompt stops promising a rejection.** In `l1_generate/1`'s `answer_format`, the clause "; a quote that entry
   does not hold is rejected mechanically" is deleted, nothing put in its place. No reminder is added: A2 measured
   that one, and wording the generator is the L4 outer's lever.
5. **`CITATION_NOT_IN_PANEL` keeps its place and its fatality.** A banked `Cut(reason=None)` arm under it was refused,
   and reads so for good. No step: no stored byte changes meaning or shape. (No honest translation exists: the arm
   walked no cell.)
6. **Nothing replaces the next-round line.** `L1 VALIDATION FAILURES` and `mutation_memory`'s "refused before a cell"
   no longer carry a citation; the freed arm's row in `mutation_memory` is its measured reading. No new panel, no new
   steer: a SCORE is not healed by a layer.
7. **The pane names what it shows.** The heading over the quote reads neutral ("Cites"), the panel beside it where the
   arm holds one, and "in no panel" where the reply quoted and the arm holds none. No served field is added.
8. **Test ruling: no fact.** A variant lost to its citation is a silent loss, and the shape holds it: the validator
   holds no call that builds this failure, and potter's `CLAUDE.md` gains the probe
   `git grep -c "CITATION_NOT_IN_PANEL" -- promptpotter/application == 0`.

## Probes (`<BASE>` → after)
| Check | Before | After |
|---|---|---|
| `git grep -c "CITATION_NOT_IN_PANEL" -- promptpotter/application` | `potter/validators.py` 1 | nothing |
| `git grep -c "_shared_words\|_first_unshared" -- promptpotter` | 4 | nothing |
| `git grep -c "which rejects" -- promptpotter/application/optimizers/potter/behavior_checks.py` | 1 | nothing |
| `git grep -c "rejected mechanically" -- promptpotter/assets/optimizers/potter/pipeline.yaml` | 2 | 1 (the no-op edit's) |
| `git grep -c "Grounded in" -- webapp/components` | 1 | nothing |
| `landing_key.json`'s `key` | as at base | **equal** |

## Link 1: the citation is scored
**Owns.** The file set. **Change.** Decisions 1 to 8.
**Proof,** printed, base then tip:
1. **The scripted miss, in tree.** Potter's straight offline leg: the turn-1 variant whose citation the world retypes.
   Base: its arm is `cut`, `reason` null, one `citation_not_in_panel` failure, no cell. Tip: it walks cells, carries
   no failure, its lineage grounding is `None`, and its round's `evidence_grounding_present` fact names it
   `in_no_panel`. Print both arms and the fact.
2. **A quote of the prompt under edit.** A throwaway calling `l1_evidence_grounding` on a rendered set holding
   `rendered_prompt` and one citable panel, the quote a run of words of a prompt line: tip answers
   `field="rendered_prompt"`; the same quote also present in the citable panel answers that panel.
3. **Each of the four states**, one call each, with the check's verdict for it.
4. **The request.** One `l1_generate` request, base and tip: `response_format` equal, the prompt differing by the one
   clause.
5. **Old rounds load.** The round your base run of proof 1 wrote (its arm cut under `citation_not_in_panel`) loads at
   the tip through the round store and reads `invalid`, `kind == "invalid"`, its arm key unmoved.
**Stop-if.** A gate check demands a producer for every `ValidationReason`. A reader outside the census decides on
`lineage.evidence_grounding` or on this failure. The check needs a file outside the set to reach the arms. The landing
key moves. The wire moves.

## What moves (named for the operator before it runs: this changes what potter DECIDES)
- **L:** holds; no step. **Measured target cells:** hold; no target prompt, row or grader moves, so a banked answer
  of an unchanged individual on an unchanged row still replays.
- **B:** potter's behaviour key moves (decisions and requests), and with it the L4 estimator key and its corpus. Print
  every optimizer's key at base and tip; any other built-in's move is a stop. As potter's `CLAUDE.md` says of any
  such move, banked potter origins are voided.
- **The treatment** (`optimizer_manifest.py::ManifestSelection.treatment`): two of its parts move for every potter
  campaign on every dataset, `behaviour` (the key) and `prompt_hashes["l1_generate"]` (the clause). A potter campaign
  paused before the landing and resumed after it reads as diverged and takes the divergence door it has today
  (`resume --on-divergence fork`); a comparison's arms minted across the landing are two treatments. Print one potter
  campaign's `Treatment` at base and tip.
- **L4:** the shipped `l1_generate/1` text loses a clause, so a `promptpotter-self` origin minted after the landing is
  a new C0, and every banked L4 cell stops replaying (the origin's text and potter's key both moved): `--digests`
  **moves**, every line printed at both. That is why this lands before the kept seats are bought.
- **The round's facts:** `l1_yield` rises and `l1_rejected` loses the reason; `evidence_grounding_present`, which
  ignored panel-holding, now fails on a round holding any `in_no_panel` or `uncitable` variant, so round-1 conformance
  reads `degraded` (or `broken` with a second failed check) where it read `healthy`. At the pilot's rate that is most
  first rounds. The planner did not trace whether an L4 proxy reads that verdict: grep it and say.
- **P:** `SERVED_CONTRACT` moves only if it hashes descriptions; regenerate, print both.
- **Offline legs under `--against <BASE>`:** every potter leg that reaches turn 1's third variant moves from that
  round on (one more arm walks; its cells, the election's field, later requests' `mutation_memory` and
  `l1_failures`); the L4 legs' inner halves likewise. Expected red, each named by its first moved entry. A leg of
  capo, gepa or levi that moves is a stop.
- **Behaviour, every dataset:** a variant whose quote no citable panel holds is measured; a round can no longer be
  spoiled by citations; an empty quote under a TIGHT budget, refused today, is measured (operator item 2).
- **Spend:** more arms walk. At the pilot's rate that is 14 more of round 1's 24 and 19 more of 87 overall; the caps
  that bound a round are unchanged.

## Overlap: who shares what
- **lv1** (`arc/lv1`): owns `dispatch/l1_wire_schema.py`, `dispatch/injections/registry.py` (you open neither) and
  `pipeline.yaml`'s `optimizer` lines. **e2b** (`wip/e2b`): `pipeline.yaml`'s election lines. One shared file,
  `pipeline.yaml`, each its own hunk; you rebase onto whichever landed.
- **r19d** landed on `release/next` (`c276e84c6`) over this BASE: of your files it touched potter's `CLAUDE.md`
  alone (which line, the planner did not read); yours is one new line in § L1. Under it an un-run line keys by what
  it means, so your keys at this BASE and on `release/next` differ: the lander regenerates.
- **lv1 and e2b touch `pipeline.yaml` at lines 51 and 112 to 163**; your clause is line 240.
- **r24g** (`wip/r24g`), and the three above: `steps.py`. You hold no step, so none is shared.
- Every one of them moves potter's behaviour key or reads it: the lander regenerates the keys after each cherry-pick.

## Lander's checks (not the chain's; it sees no paid home)
- **Free, on the banked pilots:** count, per inner round, the proposals whose only failure is
  `citation_not_in_panel`, and of those the ones whose `sp_hash` is neither the round's reference arm's nor a
  sibling's. Planner's count: pilot 19 of 87, all 19 new; control 5 of 60, all 5 new. Each is an arm this landing
  measures.
- **One paid check:** the pilot's four seats on the origin arm, same seeds, on the landed tree: four inner runs. Today
  an inner run bills $0.020 to $0.026 of search (`run_standing.search_usd`), so about $0.10 plus the freed arms'
  cells. It settles what the count cannot: zero citation refusals; how often a round's crown goes to an arm whose
  grounding is `None` or uncitable against a citable one; the round-1 spend with every proposal walked; the
  `evidence_grounding_present` rate the outer now reads as the generator's conformance.

## Operator items (recommendation first)
1. **Land it before the kept seats.** Yes: the origin text and potter's key both move.
2. **An empty quote under a TIGHT budget is measured, scored `in_no_panel`.** Accept: the licence was the only thing
   the budget withheld, and the arm's cells say more than its refusal did.
3. **The generator is no longer told of a missed citation next round.** Accept; an L4 arm that wants it back writes it
   as a panel edit and is measured.
4. **`CITATION_NOT_IN_PANEL` stays with no producer.** Keep; the other course rewrites banked rounds to say something
   that did not happen.
5. **"Found nowhere" is not on the lineage.** Keep it off: the round fact and the filed reply derive it, and the
   landing key holds. The other course: `EvidenceGrounding.field` nullable, the quote kept on the lineage, one step
   that translates nothing, `SERVED_CONTRACT` moved.
6. **Paused potter campaigns diverge on resume after the landing**, as after any potter behaviour change. Accept.

## Report
As `common.md` says, and: each proof's output at base and tip; every key, `SERVED_CONTRACT` and `--digests` at both;
`--against <BASE>` per leg with each moved leg's first moved entry; the `ValidatorContext` field as built.
CHANGELOG line: a proposed prompt edit is no longer dropped because the reason it quoted could not be found; the run
measures it and the round reports where the quote was found.
**Ledger hunk** (the lander places it): the root above, closed by l1c. Rows found, never fixed here:
- **The judge's comment is stale** (`scripts/offline_world.py::_variant_edit`, "so its arm is refused"): the retyped
  citation now scripts the `in_no_panel` score. Lander's one-line edit.
- **No offline leg walks an L1-refused arm any more** (holdout, the lander's): the retyped citation was the world's
  one scripted L1 refusal of a parsed variant. At BASE no fact in `tests/journeys` and no invariant in
  `scripts/offline_run.py` names that arm (`git grep -nE "\.invalid|refused before|l1_rejected|l1_yield" --
  tests/journeys scripts/offline_run.py` prints nothing; the trace reads each arm's failure reasons, which move as
  named above); recount it, and stop if a fact reads the arm. What is lost is the run of the refused-arm lines
  (`views/render/candidate.py`, `mutation_memory`'s refused row, `arm_key`'s position branch), which then key by
  their AST. The holdout: the world scripts one variant whose anchor its field holds twice
  (`edit_anchor_not_one_span`).
- **`mask/load.py::_mask_eligible` drops an arm carrying any failure, fatal or not** while the live election asks
  `invalid`: a `hallucinated_node` arm is electable live and masked out. Root: one eligibility rule. Re-test: an arm
  with a stripped phantom node reads the same in both.
- **A vocabulary member with no producer** (`ValidationReason.CITATION_NOT_IN_PANEL`), kept for banked rounds
  (operator item 4).
**Symptoms, never fixed here:** the generator still quotes the prompt it edits (now recorded as
`field="rendered_prompt"` and scored, where the outer can select against it).

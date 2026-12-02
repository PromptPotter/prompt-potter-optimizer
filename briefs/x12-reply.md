# x12-reply: the reply form a prompt asks for is the scorer's, laid by one def, authored at no door

BASE a3e2a239b (`origin/release/next`; x12-steer, x12-stop and x12-chart are landed on it, so the line numbers below,
read at 0291300fc, may have moved). SPEC is this brief, not a ledger section; `common.md` binds the rest. Runs beside
x12-origin (owns `domain/results_health.py`, `scoring/paired.py`, `tests/test_scoring.py`). Ships in v0.9.1, a
data-shape break: no backward compatibility, no migration, no reader of two shapes.

## The root (traced at 0291300fc; re-trace it)
`answer_format` is a free string at every door, and nothing typed says which form the scorer reads at a node. An
upload whose truth was one true/false label got an authored format asking for a bolded JSON object; `label_match`
reads the last bolded span whole, so every valid reply scored 0. 1df4728b9 halts such an origin
(`origin_none_right`); the cause stands.
- `application/scoring/formula/matchers.py::Matcher.note` mixes what scoring reads with the sentence a target prompt
  must carry ("Told to the prompt, never gated"). `datasets/origin_resolve.py::build_origin_consultation` hands it
  to the check-in model as `answer_extraction_requirement`; `assets/checkin/pipeline.yaml` § ORIGIN INVARIANT 1 asks
  it not to retype labels. Both are prose a model may ignore.
- `domain/checkin_draft.py::DraftFile._committed_fields` appends `closed_answer_format(labels)` under whatever was
  authored (one-node chains only), so a format and its label line can ask for two things.
- Doors that write a target's field unchecked: `bench/task_context.py::CheckinOutput.answer_format`,
  `datasets/draft_patch.py` (`patch.origin_prompts`), `datasets/prompts.py::declared_origin_prompts` (`origin.yaml`,
  shipped and uploaded), `domain/command_payloads.py::ForkStart.origin_prompts`, `datasets/ingest.py`, a backend's
  served start, a pooled block (`optimizers/pools/members.py`; `domain/prompt_block.py::PromptPart.ANSWER_FORMAT`),
  an earned block (`intelligence/earned_blocks.py::_REUSABLE_FIELDS`), `presentation/teleprompter.py::Node.tune`,
  and `param_keys` naming the field (two `research/datasets/*/dataset.yaml`).
- Two doors already know, each in its own words: `optimizers/potter/dispatch/bundle.py::L1_HELD_PROMPT_FIELDS` ("The
  scorer parses these") and `matchers.py::admits` (`Presumption.LAST_LINE_ANSWER` gates pooled blocks).
Corrections to the recorded design ("each Matcher declares its form; derived on a closed label set"):
1. **The form is not the Matcher's alone.** `assets/datasets/justlogic/family.yaml` runs `label_match` behind a
   schema with `answer_fields: [answer]`: the matcher gets the slot's value, so its note's bold rule is false there,
   and `admits` grants `LAST_LINE_ANSWER` there too (it reads no mode). The form is a function of the node's mode
   (`response_format`), its `answer_fields` and the matcher. L1 flips the mode per individual
   (`domain/pipeline_overlay.py::output_contract`), so an inherited field goes stale.
2. **The cut is "the scorer declares a form", not "a closed label set".** `research/datasets/hotpotqa-distractor/
   origin.yaml` (`em_match`, no label set) hand-copies the bold rule. The labels are one optional clause, from one
   source (`datasets/tabular_ingest.py::closed_label_set` over the drawn bank's truths; a slot's `enum`).
3. **email-tagging holds format prose** (text mode): its line goes. Only justlogic's line is reasoning prose.
Check, not assumed: a one-answer matcher beside several `answer_fields` (`draft_patch.py::_authored_contract`
accepts it); `optimizers/paper_templates.py::task_description` ends on the origin's field and raises where empty.

## Single change
One pure def (name it once; grep for collisions) answers "the reply form of this node at this point" from the
point's params (mode, `answer_fields`), the matcher and the label set. Each `Matcher` states the sentence a
text-mode prompt carries as data of its own; `note` keeps its name and text (`catalogues.py` reads it). Matcher and
labels are cycle facts read once (the criterion off `Resolution`, the labels at the draw) and handed as data to the
three callers of `pipeline_resolve.py::configured` (`origin.py`, `bench/node_context.py` twice), where the field is
laid: the origin and every child, a mode flip included. Where the def returns a form no door writes the field: the
check-in model is not offered the slot (`checkin_output(offered)`), a patch, an `origin.yaml`, a fork's start, a
`tune` or a `param_keys` naming it is refused by name, pools and earned blocks skip it, and
`L1_HELD_PROMPT_FIELDS` reads the same def. Where it returns none (no matcher, several, or `rr`) the field stays
authored, byte for byte. `_committed_fields`' append, `answer_extraction_requirement` and INVARIANT 1 go. If nothing
then reads `LAST_LINE_ANSWER`, it and `Matcher.admits` go too. Shipped origins lose the line; the recorded design
moves justlogic's five-step cap to `thinking_style`, but its schema's `reasoning` description already states it:
drop it and report, unless the integrator says move. A stored draft or uploaded definition that still authors the
field is refused at Start in the door's words; the release wipes them.

## Facts, red first
Rules (a table on the pure def, `tests/test_archive.py` beside 1df4728b9's origin facts): text + `label_match` +
labels; JSON + one slot (no bold rule); the same point flipped to text; `em_match` with no labels; no matcher -> none.
Edges, through the real doors:
1. An upload with a closed label column, the check-in reply scripted to ask for a bolded JSON object, then Start:
   the origin's prompt carries the def's form and is not `origin_none_right` on a backend answering as asked. Red
   today (0 of n). It is the re-test of `docs/specs/code-debt-cleanup.md` § 07 "Check-in can author an answer form
   that can never equal the truth": delete the row.
2. Each door above refuses or skips the field on a declared-form node, by name. Red today: accepted.
3. Only if red is reachable: `label_match` beside two `answer_fields` is refused before Start.

## Done when (today's count at BASE)
- `git grep -nE "^\s+answer_format:" -- promptpotter/assets/datasets research/datasets` 5 -> 0
- `git grep -n "answer_extraction_requirement" -- promptpotter` 2 -> 0
- `git grep -n "answer_format" -- promptpotter/domain/checkin_draft.py` 6 -> 0
- `git grep -nE "MATCHERS\[.*\]\.note|matcher\.note" -- promptpotter` 3 lines in 2 files -> 1 in 1
- `git grep -n "ORIGIN INVARIANTS 1\|Declare the answer space once" -- promptpotter/assets/checkin/pipeline.yaml`
  2 -> 0
- `git grep -n '("answer_format",)' -- promptpotter` 1 -> 0 (the hand list in `bundle.py`)
- `domain/round_health.py`'s two remedies no longer send an operator to a field no door lets them write.

## Owns
`application/scoring/formula/matchers.py`, `application/pipeline_resolve.py` (`configured`, `campaign_admits`),
`application/origin.py` (the resolve), `application/bench/{node_context,task_context}.py`,
`application/datasets/{origin_resolve,draft_patch,prompts,ingest}.py`, `domain/{checkin_draft,prompt_block,
round_health}.py`, `domain/command_payloads.py` (`ForkStart`), `application/initialization/mint.py` (the
`committed_prompts` callers), `application/optimizers/{paper_templates.py,pools/members.py}`,
`application/intelligence/earned_blocks.py`, `presentation/teleprompter.py`, `assets/checkin/pipeline.yaml`, the five
`origin.yaml`, two research `dataset.yaml` and their READMEs, `docs/research/structured-output.md` § Extraction, the
debt row, `tests/test_archive.py`; after x12-steer: `optimizers/potter/dispatch/bundle.py` (the held list) and the
check-in and block-pool facts of `tests/test_identity.py`.
Not yours: the rest of `optimizers/potter/**`, `optimizer_manifest.py`, `optimizer_contract.py`,
`tests/{test_scoring,test_spend,test_gate,test_world_edges}.py`, `run_stop.py`, `domain/{phases,dashboard_rows,
dashboard_fold}.py`, `scripts/offline_*`, `webapp/**`, `CHANGELOG.md`, generated files and `behaviour_keys.json` by
hand, `complexity_ledger.py` BASELINE (report the numbers). A needed edit there is a stop. Public repo: no box
campaign or job id anywhere.

## Expected to move (name each per leg, with why; anything else is a stop)
- `behaviour_keys.json::fingerprints`: each optimizer whose offline origin runs a declared form moves once (its
  prompt's laid field; check what the world scores with). `estimator` UNMOVED.
- `assets/checkin/resolved_schemas.json` and the served values regenerate (the check-in prompt, its offered slots).
- The landing key: UNMOVED unless a stored shape moves; if one does (`DraftFile`, `CycleStart`), name the kinds
  wiped. Banked origins of the five datasets re-key.

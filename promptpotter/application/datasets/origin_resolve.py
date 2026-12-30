import asyncio
import json
from collections.abc import Sequence
from typing import Any, NamedTuple

from pydantic import ValidationError

from promptpotter.application.bench.task_context import (
    CheckinOutput,
    Consultation,
    checkin_ask,
    checkin_output,
    run_checkin,
)
from promptpotter.application.datasets.draft_build import origin_readiness, part_refusal, proposed_labels
from promptpotter.application.datasets.draft_campaign import PREVIEW_ROWS, draft_ledger
from promptpotter.application.datasets.draft_patch import drafted_split
from promptpotter.application.datasets.origin_readiness import CHECKLIST_FIELDS, checklist_field
from promptpotter.application.datasets.startability import checkin_rows, draft_bank
from promptpotter.application.datasets.tabular_ingest import file_text
from promptpotter.application.jobs.launcher.admission import paid_call
from promptpotter.application.optimizer_manifest import checkin_manifest
from promptpotter.application.pipeline_resolve import Resolution, ServedPipeline, draft_source
from promptpotter.application.scoring.formula.matchers import functions_said
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.checkin_draft import (
    CheckinQuestion,
    DraftFile,
    DroppedFile,
    OriginLastResolution,
    OriginResolution,
    RaisedCommand,
    SetupStep,
    UploadBasis,
)
from promptpotter.domain.draft_edit import EditDraftPatch
from promptpotter.domain.opt_search_point import Author
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_manifest import CHECKIN_NODE
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError, validation_reason


class OriginProposal(NamedTuple):
    field: str
    confident: bool
    # The one edit writing the value at its checklist row's path, which the turn applies or raises.
    patch: EditDraftPatch
    label: str
    evidence: str


def build_origin_consultation(draft: DraftFile, pipeline: Resolution) -> Consultation:
    """Deterministic (no timestamp, no id), so an unchanged turn replays free."""
    nodes, scored = ([] if draft.own_prompt else pipeline.chain.prompt_nodes()), pipeline.chain.scored_node
    files = [file for file in draft.files if not file.block_set]
    may_be = [file.filename for file in files if nodes and scored and scored.rewrite_field]
    response_model = checkin_output({f for node in nodes for f in node.authored_prompt_fields}, may_be)
    state: dict[str, Any] = {
        "uploaded_columns": list(draft.headers),
        "n_samples": draft.n_samples,
        "sample_rows": [dict(row) for row in draft.sample_preview[:PREVIEW_ROWS]],
        "current_values": {
            "column.query": draft.column_query,
            "column.ground_truth": draft.column_ground_truth,
            "task_description": draft.raw_task_description,
        },
        "provenance": {key: said.value for key, said in draft.field_provenance.items()},
        # The step is the screen's: the prompt names the gap, never the fold that closes it.
        "open_gaps": [
            gap.model_dump(exclude={"step"})
            for gap in origin_readiness(draft, pipeline).gaps
            if not CHECKLIST_FIELDS[gap.field].by_rows
        ],
    }
    if (labels := pipeline.labels or proposed_labels(pipeline)) is not None:
        state["answer_space"] = {"target_column": draft.column_ground_truth, "labels": list(labels)}
    user_content = (
        "DRAFT-CAMPAIGN ORIGIN to resolve. Propose values for the OPEN gaps "
        "below, each with cited evidence; write a plain-language "
        "task_description grounded in the sample rows.\n\n"
        f"{json.dumps(state, indent=2, ensure_ascii=False)}"
    )
    if draft.raw_task_description is not None:
        user_content += f"\n\nOperator's stated framing so far:\n{draft.raw_task_description}"
    if draft.fixed_answers is None and (pipeline.bank is None or pipeline.bank.fixed_answers is None):
        user_content += (
            "\n\nSettle `fixed_answers` as a finding of its own: `true` where every answer is one of a closed list (labels, "
            "grades, a rating scale), `false` where a new row could hold an answer no row shows (a sum, a name, free "
            "text). High confidence only where the rows or the files show it."
        )
    if left_open := draft.resolution.task_questions():
        user_content += "\n\nQuestions of yours the operator left open. Ask each again unless the task or a file "
        user_content += "answers it by now, and never assume its answer:\n" + "\n".join(
            f"- {asked}" for asked in left_open
        )
    if files or draft.own_prompt:
        user_content += f"\n\n{_files_block(draft, files, may_be)}"
    if files or draft.raw_task_description is not None:
        user_content += f"\n\n{_grading_block(pipeline)}"
    instruction = (
        "This is a draft-campaign origin. Fill 'assessment', 'findings', and 'next_action' (and 'recap' only when "
        "ready). ALSO decompose the task_description you propose this turn into "
        + (
            "the Layer 1 prompt fields + task_context — that decomposition seeds the campaign's starting prompt."
            if response_model.offered
            else "task_context."
        )
    )
    return Consultation(user_content, instruction, response_model)


def _files_block(draft: DraftFile, files: Sequence[DroppedFile], may_be: Sequence[str]) -> str:
    stated = (
        "FILES the operator dropped beside the data, a source as good as the rows and text to read, never to answer. "
        "Take from them what the task is, what each answer means, the rules for deciding, and what the answer is used "
        "for, and cite the file by name. Ask only for what neither they nor the rows say."
    )
    if may_be:
        stated += (
            " Where one is a prompt already in use, name it in `prompt_file` and leave every Layer 1 field empty: it is "
            "laid as the starting prompt word for word."
        )
    if draft.authored_prompts():
        standing = json.dumps(draft.origin_prompts, indent=2, ensure_ascii=False)
        whose = "the operator's own, which you read and never write" if draft.own_prompt else "which they revise"
        stated += f"\n\nThe starting prompt as it stands, {whose}:\n{standing}"
    return "\n\n".join([stated, *(f"### {file.filename}\n{file.text}" for file in files)])


def _graded_by(config: CampaignConfig, part: str) -> str | None:
    """The text *part* stands on; the composite reads `fitness` where none is laid."""
    graded = config.graded_parts
    return config.evaluator.get(part, graded.fitness if part == graded.composite else None)


def _grading_block(pipeline: Resolution) -> str:
    """What a wish about grading is written in, off the tables its formula is compiled by."""
    config, bindings = pipeline.cycle.config, pipeline.bindings.values()
    fitness, worth = config.graded_parts.fitness, config.graded_parts.composite
    # What a cell is weighed by, and what a grader reads.
    names = [f"{b.name}: {b.description}" for b in bindings if b.factor or b.unit or (b.tells and b.kind == "text")]
    ranks = pipeline.chain.emits_ranking
    words = [word for word in (*names, *functions_said(pipeline.bank)) if ranks or "ground_truth_rank" not in word]
    return (
        "GRADING. Only where the operator or a file says what counts in an answer, add a finding of high confidence "
        "whose proposed_value is one formula per answer, from 0 to 1, and whose evidence is one plain sentence of what "
        f"it rewards, quoting who asked. `evaluator.{fitness}` is how right the answer is, now "
        f"`{_graded_by(config, fitness)}`; `evaluator.{worth}` is what it is worth once its length or time counts "
        f"too, now `{_graded_by(config, worth)}`, and may name `{fitness}`. A round's winner is picked by the run's goal, "
        f"now {config.goal.said}; a wish for answers within some seconds is a finding on `goal.within_s`, one "
        "for a price an answer may cost on `goal.within_usd`, its proposed_value the seconds, or the dollars of one "
        "answer, alone. Write any other in these words "
        "alone, + - * /, comparisons and `a if test else b`, a quoted text only as a function's argument. One that names "
        "no weight gets a small one, which its evidence says. Where they cannot say the wish, propose no formula: say so "
        "in 'assessment', with the nearest they can say.\n" + "\n".join(f"- {word}" for word in words)
    )


async def resolve_origin_turn(
    *, stores: Stores, draft: DraftFile, served: ServedPipeline, pipeline: Resolution
) -> DraftFile:
    """Keeps no draft: its caller keeps the turn's once the answer is built."""
    # Its rows as they stand now.
    draft = await asyncio.to_thread(drafted_split, stores, draft, served)
    consultation = build_origin_consultation(draft, pipeline)
    keys = pipeline.cycle.config.keys
    # No launch admitted this call and no run's book watches it; a check-in has no producer.
    with scoped(ledger=draft_ledger(stores, draft.draft_id)):
        async with paid_call(stores, await checkin_ask(consultation, stores, keys), keys=keys):
            raw, repair_attempts = await run_checkin(consultation, stores)
    raised, refused = raised_commands(draft, raw, pipeline)
    found = _apply_findings(draft, raw, raised, pipeline)
    by = Author(kind="checkin", name=CHECKIN_NODE, model=checkin_manifest(stores.root).config.answered_by()[1])
    updated = found.credited(by, draft, pipeline.chain)
    if (scored := pipeline.chain.scored_node) and scored.rewrite_field and raw.prompt_file:
        file = next(f for f in draft.files if f.filename == raw.prompt_file)
        blob = await asyncio.to_thread(stores.tenant_datasets.upload_path(file.kept).read_bytes)
        brought = {**draft.origin_prompts, scored.name: {scored.rewrite_field: file_text(blob, file.filename)[0]}}
        by = Author(kind="person", name=file.press, label=file.filename)
        updated = updated.patch({"origin_prompts": Provenance.CONFIRMED}, origin_prompts=brought)
        updated = updated.credited(by, found, pipeline.chain)
    if isinstance(draft.basis, UploadBasis):
        rows = await asyncio.to_thread(checkin_rows, stores, draft)
        told = {number for number, row in enumerate(rows, start=1) if row in draft.sample_preview}
        updated = updated.patch(shown=tuple(sorted(told.union(draft.shown))))
    # The columns this turn found cut the bank its split ranks, and its rows bound the labels a turn may lay. Ones that
    # cut none stand proposed, for a person to settle: the turn is paid, so kept.
    try:
        updated = await asyncio.to_thread(drafted_split, stores, updated, served)
    except OperatorInputError as uncut:
        refused.append(str(uncut))
        held = {k for k, said in draft.field_provenance.items() if said is Provenance.CONFIRMED} | {"task_description"}
        updated = updated.patch(dict.fromkeys(updated.field_provenance.keys() - held, Provenance.PROPOSED))
        updated = await asyncio.to_thread(drafted_split, stores, updated, served)
    degraded = _degraded_cause(raw, bool(raw.prompt_file) or found is not draft, repair_attempts, refused)
    bank = await asyncio.to_thread(draft_bank, stores, updated, draft_source(stores, updated).dataset)
    # The rows it was shown are read from here, its draft kept after: a search starts from what it wrote. A person may
    # still pick other columns, so each cell shown is a question read.
    shown = {text for row in draft.sample_preview for text in row.values() if text}
    read = [Sample(id=0, query=text, ground_truth=None) for text in shown]
    read += [row for row in (bank.samples if bank else ()) if row.query in shown]
    await asyncio.to_thread(stores.tenant_datasets.file_questions, frozenset(row.question_key for row in read))
    if updated.fixed_answers and draft.fixed_answers is None and (bank is None or not bank.repeats_answers):
        updated = updated.patch({"fixed_answers": Provenance.UNSET}, fixed_answers=None)
    questions = []
    for asked in raw.next_action.questions:
        if (row := checklist_field(asked.field)) is not None:
            questions.append(
                CheckinQuestion(
                    field=asked.field,
                    path=list(row.patch_path),
                    step=row.step,
                    prompt=asked.prompt,
                    options=asked.options or (list(updated.headers) if row.of_headers else []),
                )
            )
    resolution = OriginResolution(
        last_resolution=OriginLastResolution(assessment=raw.assessment, questions=questions, recap=raw.recap),
        raised=[
            RaisedCommand.of(updated.draft_id, proposal.patch, proposal.field, proposal.label, proposal.evidence)
            for proposal in raised
            # A part or a model the operator laid may be asked for anew.
            if proposal.patch.config is not None
            or updated.field_provenance.get(proposal.field) is not Provenance.CONFIRMED
        ],
        degraded_cause=degraded,
    )
    return updated.patch(resolver_ran=True, unread=False, resolution=resolution)


def _degraded_cause(output: CheckinOutput, applied: bool, repair_attempts: int, refused: list[str]) -> str | None:
    """Served, never raised: the turn was paid, so its answer is kept with the cause beside it,
    each proposal the draft refused said by its reason."""
    asking = output.next_action.kind == "ask" and bool(output.next_action.questions)
    causes = [f"the draft refused {said}" for said in refused]
    if not applied and not asking and not output.recap.strip():
        reasons = ["it produced no usable setup, recap, or question"]
        if repair_attempts > 0:
            reasons.append("the retry after the empty/truncated first response also failed to recover")
        causes.insert(0, "the check-in model returned an empty/degraded response — " + "; ".join(reasons))
    elif repair_attempts > 0:
        causes.insert(
            0,
            "the model's first response was empty or truncated and was retried "
            "(~2x cost and latency); the resulting setup may be thin",
        )
    return "; ".join(causes) or None


def raised_commands(
    draft: DraftFile, output: CheckinOutput, pipeline: Resolution
) -> tuple[list[OriginProposal], list[str]]:
    """The turn's proposals, and each one whose patch the draft or its *pipeline* refuses, said by its reason."""
    raised: list[OriginProposal] = []
    refused: list[str] = []
    for finding in output.findings:
        row, value = checklist_field(finding.field), finding.proposed_value.strip()
        # A settled field takes only a confident finding; dropped whole, or CONFIRMED would be
        # stranded on an unvouched value.
        settled = draft.field_provenance.get(finding.field) is Provenance.CONFIRMED
        if row is None:
            refused.append(f"{finding.field}: no field a turn proposes")
        elif not finding.evidence.strip():
            refused.append(f"{finding.field}: no evidence")
        elif (settled or row.by_rows) and finding.confidence != "high":
            continue
        elif row.step is SetupStep.SCORING and value == _graded_by(pipeline.cycle.config, row.patch_path[-1]):
            continue  # What stands, said back.
        elif not value or (row.of_headers and value not in draft.headers):
            said = "not one of the uploaded headers" if value else "blank"
            refused.append(f"{finding.field} = {value!r}: {said}")
        else:
            body: dict[str, object] = {row.patch_path[-1]: value}
            for key in reversed(row.patch_path[:-1]):
                body = {key: body}
            said = row.proposal.format(value)
            try:
                patch = EditDraftPatch.model_validate(body)
            except ValidationError as fault:
                refused.append(f"{finding.field} = {value!r} ({validation_reason(fault, shown=1)})")
                continue
            if (unproven := part_refusal(pipeline, patch)) is not None:
                refused.append(f"{finding.field} = {value!r} ({unproven})")
                continue
            raised.append(OriginProposal(finding.field, finding.confidence == "high", patch, said, finding.evidence))
    return raised, refused


def _apply_findings(
    draft: DraftFile, output: CheckinOutput, raised: list[OriginProposal], pipeline: Resolution
) -> DraftFile:
    values: dict[str, Any] = {}
    provenance: dict[str, Provenance] = {}
    for proposal in raised:
        # A model moves spend, a part and the graded field the score: each lands only as its raised edit, a model's route
        # refusal served by its start's preview (`head_to_head_price.py::StartPreview`).
        if proposal.patch.config is None and proposal.patch.answer_field is None:
            values.update(proposal.patch.model_dump(exclude_unset=True))
            provenance[proposal.field] = Provenance.CONFIRMED if proposal.confident else Provenance.PROPOSED
    written = {
        node.name: fields
        for node in ([] if output.prompt_file else pipeline.chain.prompt_nodes())
        if (
            fields := {
                name: text
                for name in node.authored_prompt_fields
                if name in PROMPT_FIELDS and (text := getattr(output, name)).strip()
            }
        )
    }
    if written:
        values["origin_prompts"] = {
            **draft.origin_prompts,
            **{step: {**draft.origin_prompts.get(step, {}), **f} for step, f in written.items()},
        }
        provenance["origin_prompts"] = Provenance.PROPOSED
    decomposed = output.task_context.model_dump()
    if any(str(value).strip() for value in decomposed.values()):
        values["decomposed_task_context"] = decomposed
    return draft.patch(provenance, **values) if values else draft

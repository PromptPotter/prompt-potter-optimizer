import asyncio
from collections.abc import Mapping
from typing import Any

from promptpotter import connectors
from promptpotter.application.datasets.checkin_files import answer_shape, with_files
from promptpotter.application.datasets.draft_build import drafted_parts
from promptpotter.application.datasets.draft_campaign import PREVIEW_ROWS, draft_modes, mode_exclusions
from promptpotter.application.datasets.startability import checkin_rows, draft_bank, labelled_rows, quoted
from promptpotter.application.datasets.tabular_ingest import answer_terms_from_rows, parse_answer_terms
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    draft_pipeline,
    draft_source,
    resolved_output_schemas,
    source_served,
)
from promptpotter.application.scoring.sample_measurement import newest_channels
from promptpotter.domain.bank import Bank
from promptpotter.domain.bench import partition_bank, upload_bench
from promptpotter.domain.campaign_config import CAMPAIGN_RULE
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile, OriginResolution, UploadBasis
from promptpotter.domain.draft_edit import START_RULE, EditDraftPatch, NodeOutputEdit, StartAsked, StartPatch
from promptpotter.domain.layer_fold import Layer, fold_layers
from promptpotter.domain.opt_search_point import Author
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_params import PipelineParams, laid_calls
from promptpotter.domain.pipeline_schema import (
    ANSWER_FIELDS_KEY,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_TOGGLE_PARAM,
    PipelineNode,
    PipelineSchema,
    description_key,
    description_path,
    description_paths,
)
from promptpotter.infrastructure.store.dataset_access import claim_own_definition
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError

# An upload under this many rows races fewer of them at a time, so more races find rows nobody read.
SMALL_UPLOAD, SMALL_RACE = 200, 20


async def patched_draft(
    stores: Stores, draft: DraftFile, patch: EditDraftPatch, press: str
) -> tuple[DraftFile, ServedPipeline]:
    """*draft* with the *patch* of the command *press* applied, refused whole where any part is, and what its
    connector serves after it, read once for the edit and the wire built over it."""
    changes: dict[str, Any] = {}
    provenance: dict[str, Provenance] = {}
    if patch.slug is not None and patch.slug != draft.slug:
        claim_own_definition(stores.dataset_roots, patch.slug, new=True)
        changes["slug"] = patch.slug
    if patch.connector is not None:
        connectors.uploading(patch.connector)
        if not isinstance(draft.basis, UploadBasis):
            raise OperatorInputError(f"patch.connector: {draft.slug!r} runs the backend its definition names.")
        if patch.connector != draft.basis.connector:
            # A chain is its connector's pipeline: a switch runs the new one's upload chain.
            changes["basis"] = draft.basis.model_copy(update={"connector": patch.connector, "chain": None})
    held = await source_served(stores, draft_source(stores, draft))
    served = (
        await source_served(stores, draft_source(stores, draft.patch(basis=changes["basis"])))
        if "basis" in changes
        else held
    )
    if patch.start is not None:
        changes["start"] = laid_start(draft.start, patch.start)
    if (library := await _answer_terms(stores, draft, patch)) is not None:
        changes["answer_terms"] = library
    if patch.files is not None:
        files = await asyncio.to_thread(with_files, stores, draft, patch.files, press)
        told = any(not file.block_set for file in files if file.press == press)
        changes |= {"files": files, "unread": draft.unread or told}

    _columns(draft, patch, changes, provenance)
    if patch.fixed_answers is not None:
        changes["fixed_answers"] = patch.fixed_answers
    was = draft_pipeline(stores, draft, held)
    config = draft.patch(**changes).config
    sent = {} if patch.config is None else dict(patch.config.stated)
    if sent or patch.config is not None:
        provenance |= _operator_laid(sent)
        source = draft_source(stores, draft)
        # An upload's definition is written off the draft itself, so it sets no call beneath it.
        nodes = {} if source.dataset is None else laid_calls(was.read.dataset_overlay)
        shown = {"keys": was.cycle.config.keys, "pipeline_overlay": nodes}
        onto = source.layers._replace(campaign={}).folded().document | shown
        config = fold_layers(
            CAMPAIGN_RULE, [Layer("draft", config), Layer("edit", sent, pressed=True)], onto=onto
        ).document
        # Filed naming it, so a basis that runs another drops them (`ScopedBy`).
        config = source.layers._replace(campaign=config).addressed()
    if patch.mode is not None:
        config = _picked_mode(changes, draft, config, patch.mode, served, was.declared)
    if patch.origin_prompts is not None:
        changes["origin_prompts"] = {**draft.origin_prompts, **patch.origin_prompts}
        provenance["origin_prompts"] = Provenance.CONFIRMED
    output = patch.node_output
    if output is None and (shape := answer_shape(patch.files or ())) and (scored := was.chain.scored_node):
        said = {"node": scored.name, "output_schema": shape}
        output = OperatorInputError.validating(NodeOutputEdit, said, under=("files",))
    if output is not None:
        if (declared := was.chain.get_node(output.node)) is None:
            raise OperatorInputError(f"patch.node_output.node {output.node!r} is no node of the pipeline.")
        config = _authored_contract(config, was.params, output, declared, scored=declared is was.chain.scored_node)
    config = draft.patch(config=config).grading(was.chain, [patch.answer_field] if patch.answer_field else [])
    if isinstance(draft.basis, UploadBasis) and changes.keys() & {"column_query", "column_ground_truth"}:
        config = _drafted_evaluator(stores, draft.patch(provenance, **changes), config, was)
    if config != draft.config:
        laid = draft_pipeline(stores, draft.patch(**changes, config=config), served)
        if sent.keys() & {"evaluator", "optimization"}:
            # Proven here, so a map no cell could be graded by, or a knob's text it cannot read, is refused, never stored.
            laid.proven_evaluator()
        _goal_counted(stores, draft.slug, laid, _block(sent.get("goal")))
        changes["config"] = _locks_follow_schema(config, was, laid)
    if (task := _task(draft, patch)) is not None:
        changes["raw_task_description"] = task
        provenance["task_description"] = Provenance.CONFIRMED
    if patch.answers:
        changes["unread"] = True
    settled = {*provenance, *(patch.model_dump(exclude_none=True).keys() & {"fixed_answers", "answer_field"})}
    raised = [command.payload.patch for command in draft.resolution.raised]
    # A column the turn did not propose makes another task of the rows: nothing it said stands.
    retold = any(
        getattr(patch, key) not in {None, getattr(draft, key), *(getattr(said, key) for said in raised)}
        for key in ("column_query", "column_ground_truth")
    )
    changes["resolution"] = OriginResolution() if retold else draft.resolution.past(settled, patch.answers or ())
    edited = draft.patch(provenance, **changes).credited(Author(kind="person", name=press), draft, was.chain)
    recut = changes.keys() & {"column_query", "column_ground_truth"} or edited.keeps != draft.keeps
    split = sent.keys() & {"dataset_split", "run_seed"} or "optimizer" in _block(sent.get("optimization"))
    if recut or split or output is not None or edited.sends != draft.sends:
        edited = await asyncio.to_thread(drafted_split, stores, edited, served)
    return edited, served


def laid_start(held: StartAsked, patch: StartPatch) -> StartAsked:
    layers = [Layer(name, start.model_dump(mode="json")) for name, start in (("draft", held), ("edit", patch))]
    return OperatorInputError.validating(StartAsked, fold_layers(START_RULE, layers).document, under=("start",))


def _goal_counted(stores: Stores, dataset: str, run: Resolution, stated: Mapping[str, object]) -> None:
    """Refuses a price or a time *stated* of the goal where *run*'s answers have none: an L4 cell's, or one the
    newest answers of *dataset* leave out."""
    asked = {key: counts for key, counts in (("within_s", "time"), ("within_usd", "price")) if stated.get(key)}
    if stated.get("then") or stated.get("more_right"):
        asked["then"] = run.cycle.config.goal.then
    if not asked:
        return
    newest = [] if run.bank is None else [*newest_channels(stores, dataset, run.bank, run.params)]
    for key, counts in asked.items():
        if run.connector.self_optimization:
            why = f"a cell here is a whole inner run, which no answer {counts} is asked of"
        elif newest and not any({"price": "cost", "time": "latency"}[counts] in row for row in newest):
            why = f"{run.connector.name} reports no answer {counts}, so none can be scored"
        else:
            continue
        raise OperatorInputError(f"patch.config.goal.{key}: {why}.")


def _task(draft: DraftFile, patch: EditDraftPatch) -> str | None:
    """The task's text past *patch*: each answer under its question, after the text it was asked beside, which is the
    turn's own proposal while none is set."""
    if patch.answers is None:
        return patch.raw_task_description
    if unasked := sorted(patch.answers.keys() - set(draft.resolution.task_questions())):
        raise OperatorInputError(
            f"patch.answers: the check-in has no open question on the task that reads {unasked[0]!r}."
        )
    raised = [c.payload.patch.raw_task_description for c in draft.resolution.raised if c.field == "task_description"]
    text = patch.raw_task_description or draft.raw_task_description or next(iter(raised), None)
    said = "\n".join(f"{asked} {answer.strip()}" for asked, answer in patch.answers.items())
    return said if text is None else f"{text}\n\n{said}"


def _columns(
    draft: DraftFile, patch: EditDraftPatch, changes: dict[str, Any], provenance: dict[str, Provenance]
) -> None:
    for name, key in (("column_query", "column.query"), ("column_ground_truth", "column.ground_truth")):
        if (column := getattr(patch, name)) is None:
            continue
        if column not in draft.headers:
            raise OperatorInputError(
                f"patch.{name} {column!r} is not one of the uploaded headers {list(draft.headers)}."
            )
        changes[name] = column
        provenance[key] = Provenance.CONFIRMED
    if patch.kept_columns is not None:
        truth = changes.get("column_ground_truth", draft.column_ground_truth)
        offered = [h for h in draft.headers if h != truth] if isinstance(draft.basis, UploadBasis) else []
        if strays := [name for name in patch.kept_columns if name not in offered]:
            why = "a saved dataset's definition states its own, and the right answer's column is never kept"
            raise OperatorInputError(f"patch.kept_columns {strays}: this check-in can keep {offered}; {why}.")
        changes["kept_columns"] = tuple(patch.kept_columns)


def _operator_laid(sent: dict[str, Any]) -> dict[str, Provenance]:
    """A value an upload's columns draft is the operator's once laid: they never re-draft it
    (`_drafted_evaluator`, `drafted_split`)."""
    laid = [f"evaluator.{name}" for name in _block(sent.get("evaluator"))]
    if "bench" in _block(sent.get("dataset_split")):
        laid.append("dataset_split.bench")
    for node, block in _block(_block(sent.get("optimization")).get("nodes")).items():
        laid += [f"{node}.{knob}" for knob in _block(_block(block).get("config"))]
    return dict.fromkeys(laid, Provenance.CONFIRMED)


def drafted_split(stores: Stores, draft: DraftFile, served: ServedPipeline) -> DraftFile:
    """*draft* less the upload's rows its start prompt quotes, with the bench its columns draft (`bench.py::upload_bench`)
    and, on fewer than `SMALL_UPLOAD` rows, races of `SMALL_RACE` where a race asks rows no other did, never over a
    number the operator set, the field of its reply a run grades, a dataset's rows counted as they stand now, and the
    preview of its search side alone: the check-in's model reads it, and what it read before the columns were known
    (`DraftFile.shown`) stays on that side."""
    if upload := isinstance(draft.basis, UploadBasis):
        inputs = [row.get(draft.column_query or "", "") for row in checkin_rows(stores, draft)]
        draft = draft.patch(given_away=quoted(draft.sends, inputs)[1])
        if len(draft.given_away) == draft.n_samples:
            raise OperatorInputError("The starting prompt quotes every row and leaves none to ask: take some out.")
    bank = draft_bank(stores, draft, draft_source(stores, draft).dataset)
    fields, graded = draft.reply_shape(chain := (run := draft_pipeline(stores, draft, served)).chain)
    if bank and not graded:
        draft = draft.patch(config=draft.grading(chain, _graded(fields, draft.column_ground_truth, bank)))
    if upload:
        distinct = 0 if bank is None else len({s.key for s in bank.samples})
        drafted: dict[str, Any] = {}
        if draft.field_provenance.get("dataset_split.bench") is not Provenance.CONFIRMED:
            drafted["dataset_split"] = {"bench": upload_bench(distinct)}
        node, knob = (sampler := run.optimizer.sampler).name, sampler.size_knob
        told = draft.field_provenance.get(f"{node}.{knob}") is Provenance.CONFIRMED
        if 0 < distinct < SMALL_UPLOAD and sampler.reads_unseen and knob and not told:
            races = {node: {"config": {knob: SMALL_RACE}}}
            drafted["optimization"] = {"optimizer": run.optimizer.name, "nodes": races}
        laid = [Layer("draft", draft.config), Layer("rows", drafted)]
        draft = draft.patch(config=fold_layers(CAMPAIGN_RULE, laid).document)
    if bank is None:
        return draft
    config = draft_pipeline(stores, draft, served).cycle.config
    part = partition_bank(bank.samples, config.dataset_split, seed=config.run_seed)
    if upload:
        keys = {s.key for s in part.search}
        # One question may stand on both sides, its columns apart.
        searched = {s.query for s in part.search} - {s.query for s in bank.samples if s.key not in keys}
        rows = [row for row in checkin_rows(stores, draft) if row.get(draft.column_query or "") in searched]
    else:
        rows, copies = labelled_rows(part.search), isinstance(draft.basis, DatasetBasis) and draft.basis.campaign_id
        draft = draft.patch(n_samples=len(bank.asked if copies else labelled_rows(bank.samples)))
    return draft.patch(sample_preview=tuple(rows[:PREVIEW_ROWS]))


def _graded(fields: dict[str, dict[str, Any]], column: str | None, bank: Bank) -> list[str]:
    """The fields of an answer's shape that hold *bank*'s truths: each one an object truth names, the one called as the
    target *column* in any case, the one whose allowed values hold every truth, `answer`, a lone one. None is asked."""
    told = {truth.casefold() for truth in bank.distinct_truths}
    if all(truth.startswith("{") for truth in told):
        return [name for name in fields if any(f'"{name.casefold()}"' in truth for truth in told)]
    allowed = {n: said.get("enum") or [True, False] * (said.get("type") == "boolean") for n, said in fields.items()}
    tiers = (
        [name for name in fields if name.casefold() == (column or "").casefold()],
        [name for name, values in allowed.items() if told <= {str(value).strip().casefold() for value in values}],
        [name for name in fields if name.casefold() == "answer"],
        [*fields],
    )
    return next((tier for tier in tiers if len(tier) == 1), [])


def _drafted_evaluator(stores: Stores, columned: DraftFile, config: dict[str, Any], was: Resolution) -> dict[str, Any]:
    """*config* with the parts an upload's columns draft (`drafted_parts`)."""
    if not (drafted := drafted_parts(columned, was.cycle.config, draft_bank(stores, columned, None))):
        return config
    laid = {**_block(config.get("evaluator")), **drafted}
    return {**config, "evaluator": {part: text for part, text in laid.items() if text is not None}}


def _picked_mode(
    changes: dict[str, Any],
    draft: DraftFile,
    config: dict[str, Any],
    mode: str,
    served: ServedPipeline,
    held: PipelineSchema,
) -> dict[str, Any]:
    """An upload's definition runs *mode*'s steps, so its exclusions and locks go with the chain they
    were set on; a reused dataset's runs its own chain less what *mode* leaves out."""
    modes = draft_modes(served.over({}))
    if (steps := modes.get(mode)) is None:
        raise OperatorInputError(f"patch.mode {mode!r} is none of {sorted(modes)}.")
    basis = changes.get("basis", draft.basis)
    if isinstance(basis, UploadBasis):
        changes["basis"] = UploadBasis(connector=basis.connector, kept=basis.kept, chain=tuple(steps))
        return {k: v for k, v in config.items() if k not in ("exclude_nodes", "optimizer_narrowing")}
    if (excluded := mode_exclusions(held, steps)) is None:
        raise OperatorInputError(
            f"patch.mode {mode!r}: {draft.dataset_name!r} runs {list(held.active_steps)}, which does not hold {steps}."
        )
    return {**config, "exclude_nodes": excluded}


def _block(value: object) -> dict[str, Any]:
    return dict(value) if isinstance(value, dict) else {}


def _authored_contract(
    config: dict[str, Any], params: PipelineParams, edit: NodeOutputEdit, declared: PipelineNode, *, scored: bool
) -> dict[str, Any]:
    """*params*, what the node runs before this edit, says whether it already declares a contract:
    a reused dataset's own counts. A key *declared*'s door does not read is laid only where the
    edit names it, so the mint refuses it by name (`preflight.py::refuse_off_contract`)."""
    overlay = _block(config.get("pipeline_overlay"))
    node = _block(overlay.get(edit.node))
    running = params.node(edit.node).laid_keys()
    fields = list(_block(edit.output_schema.get("properties")))
    authored = [f for f in edit.answer_fields or () if f in fields]
    kept = [f for f in running.get(ANSWER_FIELDS_KEY) or () if f in fields]
    # The LAST field where no score reads it: reasoning generates first. The scored one's is `drafted_split`'s, or asked.
    inferred = [] if scored else ["answer"] if "answer" in fields else fields[-1:]
    node[OUTPUT_SCHEMA_KEY] = edit.output_schema
    node.pop(ANSWER_FIELDS_KEY, None)
    if answers := authored or (kept or inferred if declared.reads(ANSWER_FIELDS_KEY) else None):
        node[ANSWER_FIELDS_KEY] = answers
    out = {**config, "pipeline_overlay": {**overlay, edit.node: node}}
    if _block(running.get(OUTPUT_SCHEMA_KEY)) or not declared.reads(SCHEMA_TOGGLE_PARAM):
        return out
    # A lock written before any schema existed could only tick `text`: re-open the axis.
    node[SCHEMA_TOGGLE_PARAM] = "json"
    narrowed = _block(config.get("optimizer_narrowing"))
    if edit.node in narrowed:
        locks = {k: lock for k, lock in _block(narrowed[edit.node]).items() if k != SCHEMA_TOGGLE_PARAM}
        out["optimizer_narrowing"] = {**narrowed, edit.node: locks}
    return out


def _description_keys(pipeline: Resolution) -> dict[str, list[str]]:
    return {
        node: [description_key(p) for p in description_paths(schema.json_schema)]
        for node, schema in resolved_output_schemas(pipeline.chain, pipeline.params).items()
        if schema is not None
    }


def _locks_follow_schema(config: dict[str, Any], was: Resolution, laid: Resolution) -> dict[str, Any]:
    """A lock names a description by its PATH: one its schema lost goes, one it gained under a closed parent closes."""
    before, after = _description_keys(was), _description_keys(laid)
    out: dict[str, Any] = {}
    for name, held in _block(config.get("optimizer_narrowing")).items():
        old, new = before.get(name, []), after.get(name, [])
        locks = {k: lock for k, lock in _block(held).items() if k not in old or k in new}
        for key in (k for k in new if k not in old):
            parent = locks.get(description_key((description_path(key) or "").rpartition(".")[0]))
            if _block(parent).get("open") is False:
                locks.setdefault(key, {"open": False})
        out[name] = locks
    return {**config, "optimizer_narrowing": out} if out else config


async def _answer_terms(stores: Stores, draft: DraftFile, patch: EditDraftPatch) -> tuple[str, ...] | None:
    """The library a patch sets, from the one source it sends: the terms, a draft column's
    distinct values, or a parsed file."""
    sources = ("answer_terms", "answer_terms_column", "answer_terms_file")
    if len(sent := [name for name in sources if getattr(patch, name) is not None]) > 1:
        raise OperatorInputError(f"patch sends {sent}; a library comes from one of them.")
    if (upload := patch.answer_terms_file) is not None:
        return await asyncio.to_thread(parse_answer_terms, upload.blob, upload.filename)
    if (column := patch.answer_terms_column) is None:
        return None if patch.answer_terms is None else tuple(patch.answer_terms)
    if column not in draft.headers:
        raise OperatorInputError(
            f"patch.answer_terms_column {column!r} is not one of the dataset's columns {list(draft.headers)}."
        )
    if not (terms := answer_terms_from_rows(await asyncio.to_thread(checkin_rows, stores, draft), column)):
        raise OperatorInputError(
            f"column {column!r} has no usable values.", code="ingest_failed", details={"reason": "empty"}
        )
    return terms

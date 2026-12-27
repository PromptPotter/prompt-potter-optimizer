import asyncio
from typing import Any

from promptpotter import connectors
from promptpotter.application.datasets.checkin_files import with_files
from promptpotter.application.datasets.draft_build import drafted_part
from promptpotter.application.datasets.draft_campaign import PREVIEW_ROWS, draft_modes, mode_exclusions
from promptpotter.application.datasets.startability import checkin_rows, draft_bank, labelled_rows
from promptpotter.application.datasets.tabular_ingest import answer_terms_from_rows, parse_answer_terms
from promptpotter.application.pipeline_resolve import (
    Resolution,
    ServedPipeline,
    draft_pipeline,
    draft_source,
    resolved_output_schemas,
    source_config,
    source_served,
)
from promptpotter.domain.bench import partition_bank, upload_bench
from promptpotter.domain.campaign_config import CAMPAIGN_RULE
from promptpotter.domain.checkin_draft import DatasetBasis, DraftFile, UploadBasis
from promptpotter.domain.draft_edit import EditDraftPatch, NodeOutputEdit
from promptpotter.domain.layer_fold import Folded, Layer, fold_layers
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.pipeline_schema import (
    ANSWER_FIELDS_KEY,
    OUTPUT_SCHEMA_KEY,
    SCHEMA_TOGGLE_PARAM,
    PipelineNode,
    PipelineSchema,
    description_key,
    description_path,
    description_paths,
    narrowing_of,
)
from promptpotter.infrastructure.store.dataset_access import claim_own_definition
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import OperatorInputError


async def patched_draft(stores: Stores, draft: DraftFile, patch: EditDraftPatch) -> tuple[DraftFile, ServedPipeline]:
    """*draft* with *patch* applied, refused whole where any part is, and what its connector
    serves after it, read once for the edit and the wire built over it."""
    changes: dict[str, Any] = {}
    provenance: dict[str, Provenance] = {}
    if patch.slug is not None and patch.slug != draft.slug:
        claim_own_definition(stores.dataset_roots, patch.slug, new=True)
        changes["slug"] = patch.slug
    if patch.connector is not None:
        connectors.uploading(patch.connector)
        if isinstance(draft.basis, DatasetBasis):
            raise OperatorInputError(f"patch.connector: {draft.basis.dataset!r} runs the backend its definition names.")
        if patch.connector != draft.basis.connector:
            # A chain is its connector's pipeline: a switch runs the new one's upload chain.
            changes["basis"] = draft.basis.model_copy(update={"connector": patch.connector, "chain": None})
    held = await source_served(stores, draft_source(stores, draft))
    served = (
        await source_served(stores, draft_source(stores, draft.patch(basis=changes["basis"])))
        if "basis" in changes
        else held
    )
    if patch.origin_prompts is not None:
        changes["origin_prompts"] = patch.origin_prompts
    if (library := await _answer_terms(stores, draft, patch)) is not None:
        changes["answer_terms"] = library
    if patch.files is not None:
        changes |= {"files": await asyncio.to_thread(with_files, stores, draft, patch.files), "unread": True}

    _columns(draft, patch, changes, provenance)
    if patch.fixed_answers is not None:
        changes["fixed_answers"] = patch.fixed_answers
    was = draft_pipeline(stores, draft, held)
    config = draft.config
    sent = {} if patch.config is None else patch.config.model_dump(mode="json", exclude_unset=True)
    if patch.config is not None:
        provenance |= _operator_laid(sent)
        config = fold_layers(CAMPAIGN_RULE, [Layer("draft", config), Layer("edit", sent)]).document
        # Filed naming it, so a basis that runs another drops them (`ScopedBy`).
        config = draft_source(stores, draft).layers._replace(campaign=config).addressed()
    if patch.mode is not None:
        config = _picked_mode(changes, draft, config, patch.mode, served, was.declared)
    if patch.node_output is not None:
        if (declared := was.chain.get_node(patch.node_output.node)) is None:
            raise OperatorInputError(f"patch.node_output.node {patch.node_output.node!r} is no node of the pipeline.")
        config = _authored_contract(config, was.params, patch.node_output, declared)
    if patch.node_narrowing is not None:
        narrowed = _block(config.get("optimizer_narrowing"))
        # Stated against what every other layer permits, so a list a layer below narrowed widens back.
        unnarrowed = draft.patch(config={k: v for k, v in draft.config.items() if k != "optimizer_narrowing"})
        below = draft_pipeline(stores, unnarrowed, held).schema.node_config_schema(steer_bound=False, laid=Folded())
        for node, intents in patch.node_narrowing.items():
            try:
                narrowed[node] = narrowing_of(below.get(node, []), intents).model_dump()
            except ValueError as exc:
                raise OperatorInputError(f"patch.node_narrowing.{node}: {exc}") from exc
        config["optimizer_narrowing"] = narrowed
    if isinstance(draft.basis, UploadBasis) and changes.keys() & {"column_query", "column_ground_truth"}:
        config = _drafted_evaluator(stores, draft.patch(provenance, **changes), config, was)
    if config != draft.config:
        laid = draft_pipeline(stores, draft.patch(**changes, config=config), served)
        if sent.keys() & {"evaluator", "optimization"}:
            # Proven here, so a map no cell could be graded by, or a knob's text it cannot read, is refused, never stored.
            laid.proven_evaluator()
        changes["config"] = _narrowing_follows_schema(config, was, laid)
    if (task := _task(draft, patch)) is not None:
        changes["raw_task_description"] = task
        provenance["task_description"] = Provenance.CONFIRMED
    if patch.answers:
        changes["unread"] = True
    edited = draft.patch(provenance, answered=patch.answers or (), **changes)
    if changes.keys() & {"column_query", "column_ground_truth"} or sent.keys() & {"dataset_split", "run_seed"}:
        edited = await asyncio.to_thread(drafted_split, stores, edited)
    return edited, served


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


def _operator_laid(sent: dict[str, Any]) -> dict[str, Provenance]:
    """A value an upload's columns draft is the operator's once laid, until dropped: they never re-draft it
    (`_drafted_evaluator`, `drafted_split`)."""
    laid = {f"evaluator.{name}": text for name, text in _block(sent.get("evaluator")).items()}
    if "dataset_split" in sent and (not (split := _block(sent["dataset_split"])) or "bench" in split):
        laid["dataset_split.bench"] = split.get("bench")
    return {key: Provenance.UNSET if value is None else Provenance.CONFIRMED for key, value in laid.items()}


def drafted_split(stores: Stores, draft: DraftFile) -> DraftFile:
    """*draft* with the bench its upload's columns draft (`bench.py::upload_bench`), never over a number the operator
    set, and the preview of its search side alone: the check-in's model reads it, so no held-out row may reach it."""
    upload = isinstance(draft.basis, UploadBasis)
    bank = draft_bank(stores, draft, draft_source(stores, draft).dataset)
    if upload and draft.field_provenance.get("dataset_split.bench") is not Provenance.CONFIRMED:
        bench = upload_bench(0 if bank is None else len({s.key for s in bank.samples}))
        split = {**_block(draft.config.get("dataset_split")), "bench": bench}
        draft = draft.patch(config={**draft.config, "dataset_split": split})
    if bank is None:
        return draft
    config = source_config(stores, draft_source(stores, draft))
    part = partition_bank(bank.samples, config.dataset_split, seed=config.run_seed)
    if upload:
        searched = {s.query for s in part.search}
        rows = [row for row in checkin_rows(stores, draft) if row.get(draft.column_query or "") in searched]
    else:
        rows = labelled_rows(part.search)
    return draft.patch(sample_preview=tuple(rows[:PREVIEW_ROWS]))


def _drafted_evaluator(stores: Stores, columned: DraftFile, config: dict[str, Any], was: Resolution) -> dict[str, Any]:
    """*config* with the `fitness` role part an upload's columns draft (`drafted_part`)."""
    running = was.cycle.config
    if (text := drafted_part(columned, running, draft_bank(stores, columned, None))) is None:
        return config
    return {**config, "evaluator": {**_block(config.get("evaluator")), running.graded_parts.fitness: text}}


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
    config: dict[str, Any], params: PipelineParams, edit: NodeOutputEdit, declared: PipelineNode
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
    # The LAST field: fields generate in order, reasoning first.
    inferred = ["answer"] if "answer" in fields else fields[-1:]
    node[OUTPUT_SCHEMA_KEY] = edit.output_schema
    node.pop(ANSWER_FIELDS_KEY, None)
    if answers := authored or (kept or inferred if declared.reads(ANSWER_FIELDS_KEY) else None):
        node[ANSWER_FIELDS_KEY] = answers
    out = {**config, "pipeline_overlay": {**overlay, edit.node: node}}
    if _block(running.get(OUTPUT_SCHEMA_KEY)) or not declared.reads(SCHEMA_TOGGLE_PARAM):
        return out
    # A narrowing written before any schema existed could only tick `text`: re-open the axis.
    node[SCHEMA_TOGGLE_PARAM] = "json"
    narrowed = _block(config.get("optimizer_narrowing"))
    if edit.node in narrowed:
        narrowing = _block(narrowed[edit.node])
        allowed = _block(narrowing.get("param_allowed_values"))
        allowed.pop(SCHEMA_TOGGLE_PARAM, None)
        narrowing["param_allowed_values"] = allowed
        keys = narrowing.get("param_keys")
        if isinstance(keys, list) and SCHEMA_TOGGLE_PARAM not in keys:
            narrowing["param_keys"] = [*keys, SCHEMA_TOGGLE_PARAM]
        out["optimizer_narrowing"] = {**narrowed, edit.node: narrowing}
    return out


def _description_keys(pipeline: Resolution) -> dict[str, list[str]]:
    return {
        node: [description_key(p) for p in description_paths(schema.json_schema)]
        for node, schema in resolved_output_schemas(pipeline.chain, pipeline.params).items()
        if schema is not None
    }


def _narrowing_follows_schema(config: dict[str, Any], was: Resolution, laid: Resolution) -> dict[str, Any]:
    """A stored ``param_keys`` names description keys by PATH, so it follows an edited schema."""
    before, after = _description_keys(was), _description_keys(laid)
    narrowed = _block(config.get("optimizer_narrowing"))
    out = dict(narrowed)
    for name, narrowing in narrowed.items():
        keys = narrowing.get("param_keys") if isinstance(narrowing, dict) else None
        old, new = set(before.get(name, [])), after.get(name, [])
        if not isinstance(keys, list) or set(new) == old:
            continue
        kept = [k for k in keys if description_path(k) is None or k in new]
        for key in new:
            parent = (description_path(key) or "").rpartition(".")[0]
            if key not in old and (not parent or description_key(parent) in kept):
                kept.append(key)
        out[name] = {**narrowing, "param_keys": kept}
    return {**config, "optimizer_narrowing": out} if out != narrowed else config


async def _answer_terms(stores: Stores, draft: DraftFile, patch: EditDraftPatch) -> tuple[str, ...] | None:
    """The library a patch sets, from the one source it sends: the terms, a draft column's
    distinct values, or a parsed file."""
    sources = ("answer_terms", "answer_terms_column", "answer_terms_file")
    if len(sent := [name for name in sources if getattr(patch, name) is not None]) > 1:
        raise OperatorInputError(f"patch sends {sent}; a library comes from one of them.")
    if (upload := patch.answer_terms_file) is not None:
        return await parse_answer_terms(upload.blob, upload.filename)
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

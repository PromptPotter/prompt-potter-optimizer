from __future__ import annotations

import re
import uuid
from collections.abc import Mapping, Sequence
from typing import Any

from pydantic import Field

from promptpotter.application.scoring.formula.compiler import (
    DIALS_KEY,
    parse_dials,
    spell_dials,
    split_scoring_block,
)
from promptpotter.application.scoring.formula.matchers import matcher_of
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.cell_terms import CellTerm
from promptpotter.domain.checkin_draft import DraftBasis, DraftFile
from promptpotter.domain.cycle_paths import CycleDir
from promptpotter.domain.origin_provenance import Provenance
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.pipeline_parsing import merge_node_blocks
from promptpotter.domain.pipeline_schema import DEFAULT_PIPELINE, PipelineSchema
from promptpotter.domain.scoring_spec import anchored_criterion_dials
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.dataset_access import declared_pipelines
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.errors import NotFoundError

#: The sample-preview head a draft keeps and every response serves.
PREVIEW_ROWS = 10

#: The keys of an upload's draft that are its definition's half (`dataset.yaml::pipeline`: the
#: node overlay), never its campaign's.
UPLOAD_DEFINITION_KEYS = frozenset({"pipeline_overlay"})


def upload_pipeline_json(
    connector: Connector, chain: Sequence[str] | None, overlay: Mapping[str, NodeCall]
) -> dict[str, Any]:
    """An upload's ``dataset.yaml::pipeline``: *chain* (``None``: its *connector*'s upload chain),
    *overlay* laid on as each node's ``config``. The one definition its Start writes, the sole route
    for a backend tunable (`assets/datasets/CLAUDE.md`)."""
    uploads = connector.uploads
    assert uploads is not None, "`draft_patch.py` and ingest name only a connector serving uploads"
    steps = list(uploads.chain if chain is None else chain)
    declared = {node: {"config": call.laid_keys()} for node, call in overlay.items()}
    return {
        "connector": connector.name,
        "nodes": merge_node_blocks({node: {} for node in steps}, declared),
        "pipelines": {DEFAULT_PIPELINE: steps},
        "available_models": list(uploads.available_models),
    }


def draft_modes(declaration: Mapping[str, Any]) -> dict[str, list[str]]:
    """Each chain a check-in may pick, once, under the first name its declaration gives it: the
    draft serves a mode by its chain, so a second name for one chain would read back as the first."""
    named: dict[tuple[str, ...], str] = {}
    for name, steps in declared_pipelines(declaration).items():
        named.setdefault(tuple(steps), name)
    return {name: list(steps) for steps, name in named.items()}


def mode_exclusions(held: PipelineSchema, steps: Sequence[str]) -> list[str] | None:
    """What a reused dataset excludes to run *steps* off the chain it *held*; ``None`` where that
    chain does not hold them."""
    chain = held.active_steps
    return [n for n in chain if n not in steps] if set(steps) <= set(chain) else None


class DraftCriterion(StrictModel):
    """The criterion a draft runs, read off its laid ``config.scoring``: what a check-in picks from,
    and sends back as ``EditDraftPatch.config.scoring``."""

    matcher: str | None = Field(
        description="The matcher the per-sample formula calls; null where it calls none or several."
    )
    dials: str = Field(
        description="The composite's weights, `term=weight` joined by commas: the declared dials, "
        "or a pinned formula's own; empty scores correctness alone."
    )


def draft_criterion(
    scoring: str | dict[str, str] | None, terms: Mapping[str, CellTerm]
) -> DraftCriterion:
    """*terms*: what the draft's backend lets a dial weigh (`compiler.py::campaign_terms`)."""
    spec = split_scoring_block(scoring, judge_instrument=None)
    if isinstance(scoring, dict) and DIALS_KEY in scoring:
        weights = parse_dials(scoring[DIALS_KEY], terms)
    else:
        pinned = anchored_criterion_dials(spec.per_cell) if spec.per_cell else None
        weights = {name: dial.weight for name, dial in (pinned or {}).items()}
    return DraftCriterion(matcher=matcher_of(spec.per_sample), dials=spell_dials(weights, terms))


def owned_draft(stores: Stores, draft_id: str) -> DraftFile:
    """Asked before a draft's claim is taken; the tenant directory is the owner."""
    if (draft := stores.drafts.read_draft(draft_id)) is None:
        raise NotFoundError(f"draft {draft_id!r} not found.", code="draft_not_found")
    return draft


def draft_ledger(stores: Stores, draft_id: str) -> CycleEventLog:
    """What a draft's resolver turn bills, which Start moves into the root cycle it mints."""
    return CycleEventLog.open(CycleDir(stores.drafts.draft_dir(draft_id)))


def owned_drafts(stores: Stores) -> list[DraftFile]:
    return [d for i in stores.drafts.draft_ids() if (d := stores.drafts.read_draft(i)) is not None]


def new_draft(
    *,
    slug: str,
    basis: DraftBasis,
    n_samples: int,
    sample_preview: list[dict[str, str]],
    headers: list[str],
    first_blank_row: dict[str, int] | None = None,
) -> DraftFile:
    """A header named as a column's own role is that column, confirmed."""
    now = utcnow_iso()
    query = "query" if "query" in headers else None
    truth = "ground_truth" if "ground_truth" in headers else None
    return DraftFile(
        slug=slug,
        n_samples=n_samples,
        sample_preview=tuple(dict(row) for row in sample_preview[:PREVIEW_ROWS]),
        basis=basis,
        config={},
        raw_task_description=None,
        created_at=now,
        updated_at=now,
        headers=tuple(headers),
        column_query=query,
        column_ground_truth=truth,
        first_blank_row=dict(first_blank_row or {}),
        field_provenance={
            key: Provenance.CONFIRMED
            for key, column in (("column.query", query), ("column.ground_truth", truth))
            if column is not None
        },
        origin_prompts={},
        decomposed_task_context={},
        answer_terms=(),
        resolver_ran=False,
    ).at(mint_draft_id())


def mint_draft_id() -> str:
    return f"d_{uuid.uuid4().hex[:16]}"


def default_slug_from_filename(filename: str) -> str:
    """The file's stem in the dataset-name charset, so a derived slug is refused only where a typed
    one would be."""
    stem = re.split(r"[/\\]", filename)[-1]
    stem = stem.rsplit(".", 1)[0] if "." in stem else stem
    cleaned = "".join(
        c if c.isascii() and (c.isalnum() or c in "-_") else "-" for c in stem.lower()
    )
    return cleaned.strip("-_") or "upload"

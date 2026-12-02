from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from promptpotter.application.scoring.walk import SCORING_ERROR_ABORT, Walk
from promptpotter.domain.archive_row import ArchiveEntry
from promptpotter.domain.arms import (
    Broken,
    Concluded,
    Cut,
    DegradationContext,
    Eliminated,
    Elimination,
    Measured,
    Measuring,
    Proposed,
    Refused,
    Skipped,
)
from promptpotter.domain.failures import NurseOwner, RuntimeFailure
from promptpotter.domain.phases import WalkEnd
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.search_point import JobSearchPoint
from promptpotter.domain.validators import BrokenSignal
from promptpotter.shared.errors import ErrorCategory

_CONFIG_DETERMINISTIC_ABORT = frozenset({ErrorCategory.CLIENT.value, ErrorCategory.PIPELINE.value})


def _abort_is_config_break(cr: DegradationContext) -> bool:
    """An empty histogram is transient: never halt on ambiguity."""
    wt = cr["warning_types"]
    if not wt:
        return False
    dominant_cat = max(wt.items(), key=lambda kv: kv[1])[0]
    return str(dominant_cat) in _CONFIG_DETERMINISTIC_ABORT


def read_breakage(
    signal: BrokenSignal,
    *,
    effective_pipeline_params: PipelineParams,
    round_num: int,
    changes_description: str,
) -> Broken:
    cr = signal.check_result
    params = effective_pipeline_params
    aborted = signal.check_name == SCORING_ERROR_ABORT
    # An abort names an error, not a node, so it shows the whole config.
    node = None if aborted else cr["dominant_warning"].split(":", 1)[0]
    operator_terminal = cr["fatal"] or (aborted and _abort_is_config_break(cr))
    return Broken(
        failure=RuntimeFailure(
            source="scoring_error_abort" if aborted else "degradation_check",
            dominant_warning=cr["dominant_warning"],
            node=node,
            degraded_rate=cr["degraded_rate"],
            degraded_count=cr["degraded_count"],
            total_scored=cr["total_scored"],
            observed=params
            if node is None
            else PipelineParams.model_validate({node: params.node(node)}),
            first_seen_round=round_num,
            changes_description=changes_description,
            owner=NurseOwner.OPERATOR if operator_terminal else NurseOwner.L1,
        ),
        degradation=cr,
    )


def measuring(
    arm: Proposed,
    sp: JobSearchPoint,
    entry: ArchiveEntry,
    *,
    walk: int,
    expected: int,
    sample_order: Sequence[int] = (),
    n_priors: int = 0,
    block: Mapping[str, int] | None = None,
) -> Measuring:
    """*entry* is the one *sp*'s cells are filed under (`walk.py::filed_entry`):
    ``sp_hash`` what it sends, ``config_key`` its archive address."""
    return Measuring(
        role=arm.role,
        position=arm.position,
        individual=arm.individual,
        overlay=arm.overlay,
        validation_failures=arm.validation_failures,
        sp_hash=entry.prompt_fields_id,
        config_key=entry.config_key,
        resolved_params=sp.config_params.dump(),
        sample_order=list(sample_order),
        n_priors=n_priors,
        block=None if block is None else dict(block),
        expected_samples=expected,
        walk=walk,
    )


# What a walk carries into its end: every field the walked states share but their discriminator.
_CARRIED = (
    Measuring.model_fields.keys() & Cut.model_fields.keys() & Measured.model_fields.keys()
) - {"state"}


def _concluded_fields(arm: Measuring) -> dict[str, Any]:
    return {name: getattr(arm, name) for name in _CARRIED}


def cut_invalid(arm: Measuring) -> Cut:
    return Cut(**_concluded_fields(arm), reason=None)


def cut_past_draw(arm: Measured, elimination: Elimination) -> Cut:
    """Its race stopped it on the origin panel's top-up, past its draw's end."""
    return Cut(
        **{name: getattr(arm, name) for name in _CARRIED},
        reason=Eliminated(elimination=elimination),
    )


def conclude(
    arm: Measuring, walk: Walk | None, *, round_num: int, elimination: Elimination | None = None
) -> Concluded:
    """Every walk's end, a broken one's read here: an origin or a parent read breaks as an arm does.
    *walk* is ``None`` for an origin that measures no cell."""
    fields = _concluded_fields(arm)
    signal = None if walk is None else walk.signal
    stopped = None if walk is None else walk.stopped
    stop = signal.outcome if signal is not None else None
    if stop is None and stopped is WalkEnd.SKIP:
        assert walk is not None, "a skip ends a walk"
        return Cut(**fields, reason=Skipped(depth=len(walk.results)))
    if stop is None:
        return Measured(**fields, locked_in=None)
    if stop == "locked_in":
        assert elimination is not None, "a lock-in is the eliminator's stop"
        return Measured(**fields, locked_in=elimination)
    if stop == "broken":
        assert isinstance(signal, BrokenSignal) and walk is not None, (
            "a broken stop is a `BrokenSignal`"
        )
        if stopped is WalkEnd.PARAMETER_REFUSED:
            # An abort pads no tail, so the walk's last errored cell is the refusal it ended on.
            ended_on = next(c.facts for c in reversed(walk.sheet.cells) if c.facts.errored)
            parameter = ended_on.refused_parameter
            assert parameter is not None, "a refusal's send named its parameter with its category"
            return Cut(**fields, reason=Refused(parameter=parameter))
        breakage = read_breakage(
            signal,
            effective_pipeline_params=arm.individual.pipeline_params,
            round_num=round_num,
            changes_description=arm.changes_description,
        )
        return Cut(**fields, reason=breakage)
    assert elimination is not None, "an elimination is the eliminator's stop"
    return Cut(**fields, reason=Eliminated(elimination=elimination))

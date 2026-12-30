from collections.abc import Mapping, Sequence
from typing import Any

from promptpotter.application.scoring.walk import Walk
from promptpotter.domain.archive_row import ArchiveEntry
from promptpotter.domain.arms import (
    Broken,
    Concluded,
    Cut,
    Eliminated,
    Elimination,
    Measured,
    Measuring,
    Proposed,
    Refused,
    Skipped,
)
from promptpotter.domain.failures import RunHealthStop, RuntimeFailure
from promptpotter.domain.phases import WalkEnd
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.search_point import JobSearchPoint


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
        built_from=arm.built_from,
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
_CARRIED = (Measuring.model_fields.keys() & Cut.model_fields.keys() & Measured.model_fields.keys()) - {"state"}


def _concluded_fields(arm: Measuring) -> dict[str, Any]:
    return {name: getattr(arm, name) for name in _CARRIED}


def cut_invalid(arm: Measuring) -> Cut:
    return Cut(**_concluded_fields(arm), reason=None)


def conclude(arm: Measuring, walk: Walk | None, *, round_num: int, elimination: Elimination | None = None) -> Concluded:
    """Every walk's end, a broken one's read here: an origin or a parent read breaks as an arm does.
    *walk* is ``None`` for an origin that measures no cell."""
    fields = _concluded_fields(arm)
    if walk is None or (signal := walk.signal) is None:
        if walk is not None and walk.stopped is WalkEnd.SKIP:
            return Cut(**fields, reason=Skipped(depth=len(walk.results)))
        return Measured(**fields, locked_in=None)
    if isinstance(signal, RunHealthStop):
        # Its end, never ``stopped``: a refusal on its last row is one too.
        if walk.outcome is not None and walk.outcome.ended_on is WalkEnd.PARAMETER_REFUSED:
            # An abort pads no tail, so the walk's last errored cell is the refusal it ended on.
            ended_on = next(c.facts for c in reversed(walk.sheet.cells) if c.facts.errored)
            parameter = ended_on.refused_parameter
            assert parameter is not None, "a refusal's send named its parameter with its category"
            return Cut(**fields, reason=Refused(parameter=parameter))
        params, node = arm.individual.pipeline_params, signal.node
        # An abort names an error, not a node, so it shows the whole config.
        ran = params if node is None else PipelineParams.model_validate({node: params.node(node)})
        failure = RuntimeFailure(**dict(signal), observed=ran, first_seen_round=round_num)
        return Cut(**fields, reason=Broken(failure=failure))
    assert elimination is not None, "a stop no run-health rule made is the eliminator's"
    if signal.outcome == "locked_in":
        return Measured(**fields, locked_in=elimination)
    return Cut(**fields, reason=Eliminated(elimination=elimination))

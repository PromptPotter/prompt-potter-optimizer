"""Never the package ``__init__``, which a config imports: a built-in pulls in the LLM clients."""

from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from typing import NamedTuple

from promptpotter.application.scoring.judges.grounding import ANSWER_GROUNDING, EVIDENCE_RETRIEVAL
from promptpotter.application.scoring.judges.simpleqa import SEALQA, SIMPLEQA
from promptpotter.domain.cell_bindings import CellBinding
from promptpotter.domain.judges import Judge, JudgeSpec
from promptpotter.domain.scoring import JudgeReading, MeasuredCell
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.plugin_registry import Registry

ENTRY_POINT_GROUP = "promptpotter.judges"
"""Published: renaming it un-registers every third-party plugin at once."""

_BUILTIN: tuple[Judge, ...] = (SIMPLEQA, SEALQA, EVIDENCE_RETRIEVAL, ANSWER_GROUNDING)


def _validate(j: object, origin: str) -> Judge:
    if not isinstance(j, Judge):
        raise TypeError(f"[{origin}] resolved to {type(j).__name__}, not a Judge.")
    where = f"judge {j.name!r} [{origin}]"
    if not j.version:
        msg = "declares no version, so a behaviour change with unchanged text moves no identity"
        raise ValueError(f"{where}: {msg}.")
    if not j.rubric:
        msg = "declares no rubric, so the measurement fingerprint cannot see its prompt"
        raise ValueError(f"{where}: {msg}.")
    if not callable(j.grade):
        raise ValueError(f"{where}: grade is not callable.")
    if unknown := set(j.to_score) - set(j.labels):
        raise ValueError(f"{where}: to_score scores labels it never emits: {sorted(unknown)}.")
    if ungraded := set(j.labels) - set(j.to_score):
        raise ValueError(f"{where}: emits labels with no declared score: {sorted(ungraded)}.")
    if bad := {k: v for k, v in j.to_score.items() if not 0.0 <= v <= 1.0}:
        raise ValueError(f"{where}: to_score values outside [0, 1]: {bad}.")
    return j


JUDGES = Registry(ENTRY_POINT_GROUP, lambda: ((__name__, j) for j in _BUILTIN), _validate)


def judge_instrument(specs: Mapping[str, JudgeSpec]) -> str | None:
    if not specs:
        return None
    return stable_hash([[term, JUDGES.get(spec.name).fingerprint(spec)] for term, spec in sorted(specs.items())])


def judge_bindings(specs: Mapping[str, JudgeSpec]) -> tuple[CellBinding, ...]:
    """A campaign's judges as rows of its table (`compiler.py::campaign_bindings`): each binding takes its judge's
    score set, so one scoring 0 and 1 alone is a hit or a miss."""
    return tuple(
        CellBinding(
            name=term, source="judge", description=judge.description, value_set=frozenset(judge.to_score.values())
        )
        for term, judge in ((term, JUDGES.get(spec.name)) for term, spec in specs.items())
    )


class JudgedTerm(NamedTuple):
    score: float | None
    reading: JudgeReading


class SampleTerms(NamedTuple):
    values: dict[str, float]
    judged: dict[str, JudgeReading]


@dataclass(frozen=True, kw_only=True)
class JudgeSend:
    """One judge's send on a cell, banked under its binding's name."""

    name: str
    # ``None`` = nothing to measure, and the key is OMITTED: a zero is a verdict, an absence is not.
    compute: Callable[..., Awaitable[JudgedTerm]]
    # True ⇒ a comparison AGAINST A LABEL: undefined, not 0.0, on a verifier-graded backend.
    needs_labels: bool


async def _compute(*, result: MeasuredCell, judge: Judge, spec: JudgeSpec) -> JudgedTerm:
    # Its replies cache in the bound account's `judge_reuse` (`call.py::ask`).
    verdict = await judge.grade(spec, result)
    return JudgedTerm(
        verdict.score, JudgeReading(label=verdict.label or None, why=(verdict.error or verdict.explanation) or None)
    )


def judge_sends(specs: Mapping[str, JudgeSpec]) -> tuple[JudgeSend, ...]:
    """A name another binding holds is refused by the campaign's table (`Resolution.bindings`)."""
    out: list[JudgeSend] = []
    for term, spec in specs.items():
        if not term.isidentifier():
            msg = "is no Python identifier, so no formula can address it by name"
            raise ValueError(f"judge term {term!r} {msg}.")
        judge = JUDGES.get(spec.name)
        if judge.max_stages is not None and len(spec.stages) > judge.max_stages:
            asks = f"{spec.name!r} asks {judge.max_stages} of {len(spec.stages)} stages"
            raise ValueError(f"judge term {term!r}: {asks}; an unread stage re-cuts every key.")
        # Undefined, not zero, on a verifier-graded bank: `materialize_sample_values` skips it.
        out.append(
            JudgeSend(name=term, compute=partial(_compute, judge=judge, spec=spec), needs_labels=judge.needs_gold)
        )
    return tuple(out)


async def materialize_sample_values(result: MeasuredCell, sends: Sequence[JudgeSend]) -> SampleTerms:
    """A campaign's judges on one built cell; never process-global."""
    values = SampleTerms({}, {})
    for send in sends:
        if send.needs_labels and result.verifier_graded:
            continue
        value = await send.compute(result=result)
        if value.reading != JudgeReading():
            values.judged[send.name] = value.reading
        if value.score is not None:
            values.values[send.name] = float(value.score)
    return values

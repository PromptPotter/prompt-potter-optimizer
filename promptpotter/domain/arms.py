from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import TYPE_CHECKING, Annotated, Any, Literal, NamedTuple, Self, TypedDict, get_args

from pydantic import ConfigDict, Field, model_validator

from promptpotter.domain.failures import RuntimeFailure, ValidationFailure, failure_text, fatal_validation_failures
from promptpotter.domain.opt_search_point import CandidateDelta, OptSearchPoint, candidate_delta, edits_text
from promptpotter.domain.paired_reading import ArmKey, ArmName, RoundArm
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.scoring import CellSheet, GradedCell, is_answer_collapsed
from promptpotter.domain.search_point import JobSearchPoint, TaskDecomposition
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import ConflictError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded

if TYPE_CHECKING:
    from promptpotter.domain.bank import Sample


def candidate_label(round_num: int, idx: int) -> str:
    if round_num == 0:
        return "C0"
    return f"C{round_num}.{idx + 1}"


#: Why an arm stopped short of its panel AGAINST it: refused before a cell, by the operator, by the
#: bench's run-health rules, by the endpoint it calls, or by the eliminator (`Eliminator.stop_disqualifies` says if that rejects).
CutKind = Literal["invalid", "skipped", "broken", "refused", "eliminated"]
#: How an arm's walk ended short of its panel: cut against it, locked in for it, or halted with its run.
ArmEnd = Literal[CutKind, "locked_in", "halted"]


class ArmEndInfo(NamedTuple):
    label: str
    tone: Tone
    sentence: str


ARM_END_INFO: Worded[ArmEnd, ArmEndInfo] = Worded(
    {
        "invalid": ArmEndInfo(
            "invalid",
            "danger",
            "Refused before its first cell: its own validation failed fatally, so nothing was measured.",
        ),
        "skipped": ArmEndInfo("skipped", "quiet", "An operator cut it short."),
        "broken": ArmEndInfo(
            "broken",
            "danger",
            "Its measurements kept failing, so the bench stopped it. That is the candidate's own"
            " fault, and it is charged to it.",
        ),
        "refused": ArmEndInfo(
            "refused",
            "warn",
            "What it calls refused a value it sent: one this model does not serve, or an edit the inner"
            " optimizer does not take, so its cells measure nothing about the prompt.",
        ),
        "eliminated": ArmEndInfo(
            "eliminated",
            "quiet",
            "The optimizer's eliminator stopped buying it: a budget call, not a verdict on the idea.",
        ),
        "locked_in": ArmEndInfo(
            "locked in", "quiet", "The optimizer's eliminator stopped it far enough ahead to call."
        ),
        "halted": ArmEndInfo(
            "halted",
            "attention",
            "Its run stopped buying its cells, at a cap or a backend that left them unanswered: the run's stop"
            " says which, and it is no verdict on the idea.",
        ),
    }
)

#: The same ends for a reader who knows no eliminator, bench or cell.
ARM_END_PLAIN_WORDS: Worded[ArmEnd, str] = Worded(
    {
        "invalid": "Never asked: it was not valid.",
        "skipped": "Stopped by hand.",
        "broken": "Stopped: its answers kept failing.",
        "refused": "Stopped: the model does not take a value it sets.",
        "eliminated": "Stopped early to save money.",
        "locked_in": "Stopped early: it was far enough ahead.",
        "halted": "Cut off when the run stopped.",
    }
)
assert ARM_END_PLAIN_WORDS.keys() == ARM_END_INFO.keys()
#: Where an arm's walk stands: each ``ArmState`` member's discriminator.
ArmStateKind = Literal["proposed", "measuring", "cut", "measured"]
#: What an arm IS in its round: the origin, a proposal, or a reference re-read on the round's cells.
ArmRole = Literal[MeasurementRole.ORIGIN, MeasurementRole.PANEL, MeasurementRole.ADOPTED, MeasurementRole.PROPOSER]


class ArmPosition(FrozenModel):
    """Where an individual was walked as an arm, its latest walk for a re-read: the ``idx``-th of its round's ``total``."""

    round: int
    idx: int
    total: int

    @property
    def label(self) -> str:
        return candidate_label(self.round, self.idx)


def arm_key(individual: OptSearchPoint, failures: Iterable[ValidationFailure], round_num: int, idx: int) -> ArmKey:
    """A refused proposal is keyed by its POSITION: its content is often its parent's or a sibling's."""
    if fatal_validation_failures(failures):
        return ArmKey(stable_hash([round_num, idx, individual.id]))
    return ArmKey(individual.id)


class ReplyItem(FrozenModel):
    """Where in one optimizer call's reply an arm was written."""

    call_id: str = Field(description="The `llm_call` line that answered.")
    node: str = Field(description="The row that call was filed under (`LLMCallContext.node`).")
    item: str = Field(
        description="Where in that call's reply: a filed reply's dotted path (`variants.2`, `recombinations.0`);"
        " for a text reply, the index of the text its member read off it where one reply made several"
        " children, else empty: the reply whole."
    )


@dataclass(frozen=True)
class Replied[T]:
    """A call's reply with the call that said it: what a member reads, and the item it names."""

    said: T
    call_id: str
    node: str

    def item(self, item: str = "") -> ReplyItem:
        return ReplyItem(call_id=self.call_id, node=self.node, item=item)


_BUILT_FROM = (
    "The reply items that wrote it, in the order they wrote it; `[]`: no reply wrote it (the origin, a"
    " reference re-read, an operator's arm, a deterministic variation, a rejoined member)."
)


def joined_items(*held: list[ReplyItem]) -> list[ReplyItem]:
    """Reply items held apart, in order, none twice."""
    return list(dict.fromkeys(item for items in held for item in items))


class Proposal(FrozenModel):
    """What a proposer hands the round: an individual, its sparse overlay, and why it is invalid."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    individual: OptSearchPoint
    # The sparse fork transport; the individual's own params are the resolved whole.
    overlay: dict[str, dict[str, Any]] = Field(default_factory=dict)
    validation_failures: list[ValidationFailure] = Field(default_factory=list)
    built_from: list[ReplyItem] = Field(description=_BUILT_FROM)

    @property
    def invalid(self) -> bool:
        return bool(fatal_validation_failures(self.validation_failures))

    def key(self, round_num: int, idx: int) -> ArmKey:
        return arm_key(self.individual, self.validation_failures, round_num, idx)


def draft_rows(drafts: Iterable[Proposal], ran_at: Mapping[str, Mapping[str, object]]) -> tuple[Said, ...]:
    """The drafts an arms gate offers, each at the index `submit-arms` keeps it by: its title, its edits (a param's
    value after the one it *ran_at*) and, where keeping it would measure nothing, why."""
    return tuple(
        Said(
            key=f"draft_{idx}",
            tone="warn" if (refused := fatal_validation_failures(draft.validation_failures)) else "quiet",
            label=f"draft {idx}",
            value=draft.individual.lineage.changes_description or "—",
            sub=f"edits {edits_text(draft.individual, ran_at.get(draft.individual.id, {})) or 'nothing'}",
            detail="invalid, never measured: " + "; ".join(failure_text(vf) for vf in refused) if refused else None,
        )
        for idx, draft in enumerate(drafts)
    )


class _Arm(FrozenModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    role: ArmRole
    # Its walk as a proposal — for a re-read, the latest walk it re-reads; ``None``: a reference no
    # round of this cycle walked as an arm.
    position: ArmPosition | None
    individual: OptSearchPoint
    overlay: dict[str, dict[str, Any]] = Field(default_factory=dict)
    validation_failures: list[ValidationFailure] = Field(default_factory=list)
    built_from: list[ReplyItem] = Field(description=_BUILT_FROM)

    @model_validator(mode="after")
    def _only_a_parent_is_unwalked(self) -> Self:
        if self.position is None and self.role.is_proposal:
            raise ValueError(f"a {self.role} arm is walked: it holds its position")
        return self

    @property
    def label(self) -> str:
        return "parent" if self.position is None else self.position.label

    @property
    def invalid(self) -> bool:
        return bool(fatal_validation_failures(self.validation_failures))

    @property
    def changes_description(self) -> str:
        return self.individual.lineage.changes_description or ""


class Proposed(_Arm):
    state: Literal["proposed"] = "proposed"


class _Walked(_Arm):
    # Stamped, never re-derived: it covers each node's rendered ``prompt``.
    sp_hash: str
    # Its archive address (`ArchiveConfig.config_key`): the identity-keyed key its cells file under
    # and its ruler rows are addressed by.
    config_key: str
    # Origin floor ⊕ this individual's delta, schema-resolved: what a steered fork seeds from.
    resolved_params: dict[str, Any]
    expected_samples: int
    # Its walk's ordinal among the arm's walks of its round, as its opener filed it.
    walk: int


class Measuring(_Walked):
    """What is known as the walk opens; its cells and their fold land on their own records."""

    state: Literal["measuring"] = "measuring"
    sample_order: list[int] = Field(default_factory=list)
    n_priors: int = 0
    # The turn's place in a block race — ``n`` of ``of``, ``size`` cells, ``racing`` arms live.
    block: dict[str, int] | None = None


class Elimination(FrozenModel):
    """The eliminator's reading of a stop it made, for the arm or against it."""

    reason: str
    # Opaque to the bench (PoBB's: `race.py::EliminationContext`).
    context: dict[str, Any]


class Eliminated(FrozenModel):
    kind: Literal["eliminated"] = "eliminated"
    elimination: Elimination


class DegradationContext(TypedDict, total=False):
    """The bench's reading of a ``BROKEN`` arm, empty on every other."""

    degraded_rate: float
    degraded_count: int
    total_scored: int
    dominant_warning: str
    fatal: bool
    warning_types: dict[str, int]
    source: str


def degradation_reading(
    *,
    source: str,
    degraded_count: int,
    total_scored: int,
    warning_types: Mapping[str, int],
    dominant_warning: str,
    fatal: bool = False,
) -> DegradationContext:
    return {
        "degraded_rate": degraded_count / total_scored,
        "degraded_count": degraded_count,
        "total_scored": total_scored,
        "dominant_warning": dominant_warning,
        "fatal": fatal,
        "warning_types": dict(warning_types),
        "source": source,
    }


class Broken(FrozenModel):
    """The bench's run-health rules stopped it."""

    kind: Literal["broken"] = "broken"
    failure: RuntimeFailure
    degradation: DegradationContext


class Refused(FrozenModel):
    """The endpoint refused a request parameter the arm sent, or an L4 seat the arm's edits (`spawn.py`)."""

    kind: Literal["refused"] = "refused"
    parameter: str


class Skipped(FrozenModel):
    """The operator stopped it."""

    kind: Literal["skipped"] = "skipped"
    # The cells its walk had taken: the depth a replay of that walk stops at.
    depth: int


CutReason = Annotated[Eliminated | Broken | Refused | Skipped, Field(discriminator="kind")]


class Cut(_Walked):
    """Stopped short of its panel against it; an ``invalid`` one, refused before a cell, carries no
    reason: its own fatal ``validation_failures`` are it."""

    state: Literal["cut"] = "cut"
    reason: CutReason | None

    @model_validator(mode="after")
    def _invalid_carries_no_reason(self) -> Self:
        if (self.reason is None) != self.invalid:
            raise ValueError("a cut names a reason exactly where its own validation did not refuse it")
        return self

    @property
    def kind(self) -> CutKind:
        return "invalid" if self.reason is None else self.reason.kind


class Measured(_Walked):
    state: Literal["measured"] = "measured"
    # Stopped FOR it: the eliminator settled it before its panel ran out.
    locked_in: Elimination | None


Concluded = Cut | Measured
ArmState = Annotated[Proposed | Measuring | Cut | Measured, Field(discriminator="state")]

assert {r.model_fields["kind"].default for r in get_args(get_args(CutReason)[0])} | {"invalid"} == set(
    get_args(CutKind)
), "CutKind is the cut reasons' discriminators and `invalid`"
assert {a.model_fields["state"].default for a in get_args(get_args(ArmState)[0])} == set(get_args(ArmStateKind)), (
    "ArmStateKind is the arm states' discriminators"
)


def arm_end(arm: ArmState) -> ArmEnd | None:
    """The end its state names; one `halted` is read off its cells (`arm_reading.py::walk_end`)."""
    match arm:
        case Cut():
            return arm.kind
        case Measured(locked_in=Elimination()):
            return "locked_in"
        case _:
            return None


def walked_short(arm: ArmState) -> bool:
    """Stopped before its panel ran out, for it or against it; an ``invalid`` arm never started one."""
    return arm_end(arm) not in (None, "invalid")


def arm_elimination(arm: ArmState) -> Elimination | None:
    """The eliminator's verdict on an arm it settled, cut or locked in."""
    match arm:
        case Cut(reason=Eliminated(elimination=elimination)) | Measured(locked_in=elimination):
            return elimination
        case _:
            return None


def leaves_reading(arm: ArmState) -> bool:
    """Measured or eliminated: the bench's own stops and a refusal leave none."""
    return isinstance(arm, Measured) or (isinstance(arm, Cut) and arm.kind == "eliminated")


def is_leader_eligible(arm: ArmState) -> bool:
    """May lead a round or be stood on: no cut arm, whose few rows never rank beside a whole draw's."""
    return isinstance(arm, Measured)


def is_electable(arm: ArmState, rows: Sequence[GradedCell], parent: CellSheet) -> bool:
    """The one eligibility rule, the live election's and the mask's: a failure costs an arm its election only where it
    cut it. NOT the whole election rule: an eliminated arm is read, and leads none (`is_leader_eligible`)."""
    return leaves_reading(arm) and bool(rows) and not is_answer_collapsed(rows, parent)


def arm_name(key: ArmKey, arm: ArmState, round_num: int) -> ArmName:
    """An arm by its position; a parent no round of the cycle walked is the one *round_num* read."""
    if arm.position is None:
        return ArmName(key=key, round=round_num, label=arm.label)
    return ArmName(key=key, round=arm.position.round, label=arm.position.label)


class BankedSearchPointError(ConflictError):
    code = "banked_searchpoint_moved"


@dataclass(frozen=True)
class PointContext:
    schema: PipelineSchema
    framing: TaskDecomposition
    demo: Sequence[Sample]

    def job(self, individual: OptSearchPoint) -> JobSearchPoint:
        return individual.to_job_search_point(schema=self.schema, framing=self.framing, demo=self.demo)

    def measured(self, arm: Concluded) -> JobSearchPoint:
        sp = self.job(arm.individual)
        if (rebuilt := self.schema.sp_hash(sp.pipeline_params)) != arm.sp_hash:
            raise BankedSearchPointError(
                f"{arm.label} rebuilds as searchpoint {rebuilt[:12]}, not the {arm.sp_hash[:12]} its rows were "
                "measured under: the pipeline schema, framing or demo pool has moved under it."
            )
        return sp


# ---- where a child's moved loci may have come from, other than its main parent: matched once, as its round
# proposes it, and filed (`records/lineage.py::GeneSourcesRecord`) ----


class GeneMatch(FrozenModel):
    """The earlier candidate one moved locus of a child most resembles, past its parent's value."""

    locus: str = Field(description="The locus the child moved off its parent, as `node.key`.")
    source: RoundArm = Field(description="The arm whose value it resembles, by the round that proposed it.")
    similarity: float = Field(description="0 to 1, above the child's similarity to its parent.")


def _length_bound(a: int, b: int) -> float:
    """The most two texts of these lengths can share: `SequenceMatcher.real_quick_ratio`."""
    return 2.0 * min(a, b) / (a + b) if a + b else 1.0


def _similarity(a: object, b: object) -> float:
    """Text by its matching blocks, shots by the keys they share, anything else equal or not."""
    if isinstance(a, str) and isinstance(b, str):
        return SequenceMatcher(None, a, b).ratio()
    if isinstance(a, tuple) and isinstance(b, tuple):
        union = set(a) | set(b)
        return len(set(a) & set(b)) / len(union) if union else 1.0
    return 1.0 if a == b else 0.0


def donated_loci(child: OptSearchPoint, delta: CandidateDelta) -> list[str]:
    """What a variation of *child* donated and no later one rewrote: the act's record, never a value match."""
    steps = child.lineage.variations
    return [
        name
        for i, step in enumerate(steps)
        for name in step.donated
        if name in delta.names and not any(name in later.loci for later in steps[i + 1 :])
    ]


def gene_sources(child: OptSearchPoint, earlier: Mapping[str, tuple[RoundArm, OptSearchPoint]]) -> list[GeneMatch]:
    """Per locus *child* moved off its main parent and no donor gave: the candidate of *earlier* (each
    individual's newest arm before the child's round, by id) closest to it, where one is closer than the parent."""
    parent_ids = child.lineage.parent_ids
    if not parent_ids or (held := earlier.get(parent_ids[0])) is None:
        return []
    parent = held[1]
    delta = candidate_delta(child, parent)
    donated = donated_loci(child, delta) if len(parent_ids) > 1 and parent_ids[1] in earlier else []
    mine, theirs = child.loci(), parent.loci()
    others = [(arm, x.loci()) for id_, (arm, x) in earlier.items() if id_ not in (parent_ids[0], child.id)]
    matches: list[GeneMatch] = []
    for locus in delta.moved:
        if locus.name in donated or (value := mine.get(locus)) is None:
            continue
        floor = 0.0 if locus not in theirs else _similarity(value, theirs[locus])
        best: tuple[float, int, RoundArm] | None = None
        for arm, loci in others:
            if (other := loci.get(locus)) is None:
                continue
            # `real_quick_ratio`'s bound off the lengths alone: no matcher is built for a pair it rules out.
            if isinstance(value, str) and isinstance(other, str) and _length_bound(len(value), len(other)) <= floor:
                continue
            alike = _similarity(value, other)
            if alike > floor and (best is None or (alike, arm.round) >= best[:2]):
                best = (alike, arm.round, arm)
        if best is not None:
            matches.append(GeneMatch(locus=locus.name, source=best[2], similarity=round(best[0], 3)))
    return matches

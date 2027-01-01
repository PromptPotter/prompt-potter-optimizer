"""A field edit IS a prompt edit."""

import functools
import re
from collections.abc import Callable
from typing import Annotated, Any, ClassVar, Literal, NamedTuple, Self, Union, cast

from pydantic import (
    BaseModel,
    BeforeValidator,
    Field,
    ValidationInfo,
    WithJsonSchema,
    create_model,
    field_validator,
    model_validator,
)
from pydantic.json_schema import SkipJsonSchema
from pydantic_core import PydanticCustomError

from promptpotter.application.optimizers.potter.dispatch.bundle import MARKUP, RecombinationOffer
from promptpotter.application.optimizers.potter.dispatch.library import PANELS, Names, Shown, panel_set
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.optimizer_template import FILED, OptimizerResponseModel, on_arrival, unbounded_arrays
from promptpotter.domain.records.llm_calls import REPLY_KINDS
from promptpotter.domain.strict_model import NonNegativeWireFloat, WireInt
from promptpotter.shared.answer_text import truncate


def _truncate(max_len: int) -> Callable[[Any], Any]:
    """Pydantic's ``max_length`` alone would discard the ENTIRE reply on one overrun and force a paid repair."""

    def _v(value: Any) -> Any:
        if isinstance(value, (str, list)) and len(value) > max_len:
            return value[:max_len]
        return value

    return _v


class Length(NamedTuple):
    """How long a text of a reply may be: the words it is asked for in, which a model keeps to and characters it does
    not, and the characters that cut it, marked, which no reply heeding the words comes near."""

    words: int
    cut: int


MECHANISM_LENGTH = Length(words=40, cut=640)
CRITIQUE_LENGTH = Length(words=35, cut=320)
L2_NOTE_LENGTH = Length(words=100, cut=900)
L3_PLAN_LENGTH = Length(words=110, cut=1400)
L3_NOTE_LENGTH = Length(words=20, cut=300)
L3_RATIONALE_LENGTH = Length(words=20, cut=300)
CONTROL_REASON_LENGTH = Length(words=50, cut=600)

# A run this short inside prose of another script is a decoding slip, never a quote.
_CJK_RUN = re.compile(r"[぀-ヿ㐀-䶿一-鿿가-힯豈-﫿]+")
_STRAY_RUN_MAX = 3


def _one_script(value: str) -> str:
    runs = _CJK_RUN.findall(value)
    letters = sum(c.isalpha() for c in value)
    if any(len(r) <= _STRAY_RUN_MAX for r in runs) and 2 * sum(map(len, runs)) < letters:
        raise ValueError(f"stray {runs[0]!r} inside prose of another script: write it in one")
    return value


def _free_of_markup(value: str) -> str:
    """A layer's own prose, checked once here and trusted after: the next prompt renders it bare."""
    if (tag := MARKUP.search(value)) is not None:
        raise PydanticCustomError(
            ValidationReason.INJECTED_MARKUP.value,
            "holds the tag {tag}: write prose, never a role or fence tag",
            {"tag": tag.group()},
        )
    return value


_ONE_SCRIPT = on_arrival(_one_script)
# Every free-text field of a reply the next prompt renders bare.
_PROSE = on_arrival(_free_of_markup)


def _truncate_marked(max_len: int) -> Callable[[Any], Any]:
    """The marker is VISIBLE: a silent mid-quote cut reads downstream as a complete-but-wrong steer."""

    # Never beside a wire `maxLength`: a provider grammar enforcing it cuts first, unmarked.

    return lambda value: truncate(value, max_len) if isinstance(value, str) else value


CLUSTER_MECHANISM_MAX = 60
# A cluster is a MECHANISM, and one row shows no mechanism: the next generator rewrites around that row.
CLUSTER_ROWS_MIN = 2
CLUSTERS_MAX = 8


class L1Recombination(OptimizerResponseModel):
    """A recombination spec: ids and loci only, so a child carries no text of L1's own."""

    main: str = Field(
        description="A RECOMBINATION POOL label marked main: the line the child continues, giving "
        "every locus `from_donor` omits."
    )
    donor: str = Field(description="Another pool label, of any round: it gives the `from_donor` loci.")
    from_donor: list[str] = Field(
        description="The loci, as `node.field`, the donor gives: fewer than half of those the two "
        "differ on, one where they differ on two; more drops the child mechanically."
    )
    changes_description: Annotated[
        str, BeforeValidator(_truncate_marked(MECHANISM_LENGTH.cut)), _ONE_SCRIPT, _PROSE
    ] = Field(description=f"What the child takes and why, in at most {MECHANISM_LENGTH.words} words.")


def rows_bound(marked: int) -> int:
    """The most rows one id list may name: every row the prompt marks, and never under the two a
    cluster needs, so the list's schema stays answerable where a round marks fewer."""
    return max(marked, CLUSTER_ROWS_MIN)


class FailureCluster(OptimizerResponseModel):
    # GENERATION order: the cluster says what it holds before its list opens, so the list ends at
    # the last row showing that mechanism; ids first ran a list on to `max_tokens`.
    mechanism: Annotated[str, BeforeValidator(_truncate_marked(CLUSTER_MECHANISM_MAX)), _ONE_SCRIPT, _PROSE] = Field(
        description=("The ONE root cause, as a short label naming the cognitive move that fails.")
    )
    claim: Annotated[str, BeforeValidator(_truncate_marked(CRITIQUE_LENGTH.cut)), _ONE_SCRIPT, _PROSE] = Field(
        description=(
            "WHY these rows land wrong, in your own words: the step that breaks and what was "
            f"said against the truth, in at most {CRITIQUE_LENGTH.words} words. General over the cluster, never "
            "one row's procedure."
        )
    )
    # A host may ignore `minItems`; `critique_response_model` drops what it does not hold.
    sample_ids: Annotated[list[int], Names(Shown.ROWS)] = Field(
        json_schema_extra={"minItems": CLUSTER_ROWS_MIN},
        description=(
            "The rows showing this mechanism, by the `[#id]` marks in the panels — at least two, "
            "and every marked row that shows it. Each id appears ONCE in the whole reply: never "
            "twice in a list, never in two clusters. Two rows that fail for different reasons are "
            "two clusters, never one."
        ),
    )


class L1CritiqueOutput(OptimizerResponseModel):
    # GENERATION order: the working, which no prompt reads, then the clusters written from it, ahead of the tail a
    # truncation takes.
    notes: str = Field(
        default="",
        description="Your working, before any cluster: each condition with its answer, tested on the rows shown.",
    )
    # A host may ignore `maxItems`: the cap is `_capped`'s, after the drop.
    failure_highlights: list[FailureCluster] = Field(
        default_factory=list,
        json_schema_extra={"maxItems": CLUSTERS_MAX},
        description="One per DISTINCT failure cluster, largest first.",
    )
    fix_axis: Annotated[str, BeforeValidator(_truncate_marked(CRITIQUE_LENGTH.cut)), _PROSE] = Field(
        description=(
            "The axis `priority_fix` changes, VERBATIM from the axis list this node's prompt states. One you "
            "invent is dropped downstream, so the next round reads a fix naming no lever it can pull."
        )
    )
    priority_fix: Annotated[str, BeforeValidator(_truncate_marked(CRITIQUE_LENGTH.cut)), _ONE_SCRIPT, _PROSE] = Field(
        description=(
            "The single strongest steer on that axis: the concrete change, any reason after it, in one sentence "
            f"of at most {CRITIQUE_LENGTH.words} words."
        )
    )
    suggested_axes: Annotated[list[str], BeforeValidator(_truncate(4))] = Field(
        default_factory=list, max_length=4, description="≤4 axis names from the same list."
    )

    @model_validator(mode="after")
    def _names_a_fix(self, info: ValidationInfo) -> Self:
        if info.context is not FILED and not self.priority_fix.strip():
            raise ValueError("priority_fix is empty: name the one change")
        return self


REPLY_KINDS.files("potter.l1_critique", L1CritiqueOutput)


def _struck(clusters: list[FailureCluster], *, marked: frozenset[int]) -> list[FailureCluster]:
    """A cluster keeps the ids *marked* by a panel that no earlier one holds: a row
    shows one mechanism, the largest cluster first. One left under `CLUSTER_ROWS_MIN` is dropped
    and the cap counts what stands. As `_truncate` heals an overrun: no bad cluster costs a paid repair."""
    held: set[int] = set()
    kept: list[FailureCluster] = []
    for cluster in clusters:
        ids = [i for i in dict.fromkeys(cluster.sample_ids) if i not in held]
        if len(ids := [i for i in ids if i in marked]) >= CLUSTER_ROWS_MIN:
            kept.append(cluster.model_copy(update={"sample_ids": ids}))
            held.update(ids)
    return kept[:CLUSTERS_MAX]


def critique_response_model(marked: frozenset[int], *, notes_chars: int) -> type[L1CritiqueOutput]:
    """`_struck` over the *marked* roster; the reply's valid clusters, fix and axes stand. The wire
    bounds a cluster's ids by that roster's size, the one bound `_struck` already parses to, and a
    call asked for its notes must say them, a nullable field being one a model may skip. No prompt reads them, so a
    host's grammar may cut them at *notes_chars* and the reply goes on to its clusters; at 0 it has no such field."""

    def _capped(_cls: type, clusters: list[FailureCluster]) -> list[FailureCluster]:
        return _struck(clusters, marked=marked)

    ids, working = FailureCluster.model_fields["sample_ids"], L1CritiqueOutput.model_fields["notes"]
    said = Field(json_schema_extra={"maxLength": notes_chars}, description=working.description)
    highlights = L1CritiqueOutput.model_fields["failure_highlights"]
    spans: dict[str, Any] = {"minItems": CLUSTER_ROWS_MIN, "maxItems": rows_bound(len(marked))}
    cluster = create_model(
        "FailureCluster",
        __base__=FailureCluster,
        sample_ids=(list[int], Field(json_schema_extra=spans, description=ids.description)),
    )
    return create_model(
        "L1CritiqueOutput",
        __base__=L1CritiqueOutput,
        notes=(str, said) if notes_chars else (SkipJsonSchema[str], ""),
        failure_highlights=(
            list.__class_getitem__(cluster),
            Field(
                default_factory=list, json_schema_extra=highlights.json_schema_extra, description=highlights.description
            ),
        ),
        __validators__={
            "_capped": cast(
                "Callable[..., Any]", field_validator("failure_highlights", mode="after")(classmethod(_capped))
            )
        },
    )


# Uncapped on the wire: a decoder held to a length cuts the reason mid-word.
_Reason = Annotated[str, BeforeValidator(_truncate_marked(CONTROL_REASON_LENGTH.cut)), _PROSE]


class ForkProposal(OptimizerResponseModel):
    """Carries no round offset: ``optimizers/potter/CLAUDE.md`` § The layer-control channel."""

    reason: _Reason = Field(
        default="",
        description=f"Why this line is exhausted, and what the fork changes, in at most {CONTROL_REASON_LENGTH.words} words.",
    )


class StandingForkProposal(ForkProposal):
    """A ``fork_proposal`` that may name the arm it stands on; only ``fork_proposal_model`` builds
    one, its ``stand_on`` closed on what ``PotterView.reelect_offer`` lists."""

    stand_on: str = ""


STAND_ON_DESCRIPTION = (
    "An arm label from the STAND ON panel: the fork continues from that arm, its round "
    "re-elected to it. Name one only where its cells there contradict the pick that stands. "
    "Empty lets the engine pick where the fork stands."
)


@functools.lru_cache(maxsize=8)
def fork_proposal_model(offer: tuple[str, ...]) -> type[StandingForkProposal]:
    """``stand_on`` validated against *offer*: a label it does not list fails the parse."""
    return create_model(
        "ForkProposal",
        __base__=StandingForkProposal,
        stand_on=(Literal[("", *offer)], Field("", description=STAND_ON_DESCRIPTION)),
    )


class TerminateProposal(OptimizerResponseModel):
    reason: _Reason = Field(
        default="",
        description=f"The cause and what the operator must fix, in at most {CONTROL_REASON_LENGTH.words} words.",
    )


# A reply carries a control only where `PotterView.terminate_offer` or `.rebase_offered` holds: a model volunteers
# any field its schema carries, an honored stop aborts, and an unoffered proposal would leave no record.
class LayerControls(OptimizerResponseModel):
    terminate_proposal: TerminateProposal | None = None
    fork_proposal: ForkProposal | None = None

    @classmethod
    def of(cls, reply: BaseModel) -> LayerControls:
        return reply if isinstance(reply, LayerControls) else cls()


# A `panels` list as any schema states it: `domain/pipeline_schema.py::ParamFacts.read` orders by its enum.
PANEL_MENU: dict[str, Any] = {
    "type": "array",
    "items": {"type": "string", "enum": list(PANELS)},
    "maxItems": len(PANELS),
    "uniqueItems": True,
}


class L1Overrides(OptimizerResponseModel):
    temperature: NonNegativeWireFloat | None = Field(None, description="L1's sampling temperature.")
    n_variants: WireInt | None = Field(None, ge=1, le=4, description="How many variants L1 writes, 1 to 4.")
    panels: (
        Annotated[
            list[str], WithJsonSchema(PANEL_MENU), on_arrival(lambda asked: panel_set(asked, "l1_generate", None))
        ]
        | None
    ) = Field(None, description="Every panel L1 reads from now on: one left out is taken away.")


_L2Note = Annotated[str, BeforeValidator(_truncate_marked(L2_NOTE_LENGTH.cut)), _PROSE, Names(Shown.EDITS)]
_NOTE_UNTRIED = "What L1 reads before its next edits: what they must do, FIRST, then why. Required on every fire."


class L2ContextOutput(OptimizerResponseModel):
    """Carries neither ``task_context`` (operator-authored, frozen for the run) nor ``action``."""

    # Its order opens it, so a cut never eats it; optional at PARSE time only, so a fire that omits it still lands its
    # lever.
    note: _L2Note = Field(
        default="",
        description=(
            "What L1 reads before its next edits. FIRST what they must do differently and how far they go, from one thing "
            "taken out to most elements anew; then why: which tried edits, by "
            "label, are one mechanism or act on no cluster — or that they are diverse and tailored as they are. "
            "Required on every fire, including one that pulls no lever."
        ),
    )
    l1_overrides: L1Overrides = Field(default_factory=L1Overrides)


class L2RecombiningOutput(L2ContextOutput):
    recombinations: list[L1Recombination] = Field(default_factory=list)


def recombinations_schema(offer: RecombinationOffer) -> dict[str, Any]:
    """The `recombinations` field's wire shape, closed on the pool's labels and the loci a main can take."""
    described = L1Recombination.model_fields
    spec = {
        "type": "object",
        "properties": {
            "main": {"type": "string", "enum": list(offer.mains), "description": described["main"].description},
            "donor": {"type": "string", "enum": list(offer.labels), "description": described["donor"].description},
            "from_donor": {
                "type": "array",
                "items": {"type": "string", "enum": list(offer.loci)},
                "minItems": 1,
                "maxItems": len(offer.loci),
                "description": described["from_donor"].description,
            },
            "changes_description": {"type": "string", "description": described["changes_description"].description},
        },
        "required": ["main", "donor", "from_donor", "changes_description"],
        "additionalProperties": False,
    }
    return {"type": "array", "items": spec, "maxItems": offer.children}


def _recombinations_field(offer: RecombinationOffer) -> tuple[Any, Any]:
    """A reply's `recombinations` under *offer*: its wire shape, and a `from_donor` past the loci
    offered cut to their count."""
    donated = Annotated[list[str], BeforeValidator(_truncate(len(offer.loci)))]
    spec = create_model(
        "L1Recombination",
        __base__=L1Recombination,
        from_donor=(donated, Field(description=L1Recombination.model_fields["from_donor"].description)),
    )
    held: Any = Annotated[list.__class_getitem__(spec), WithJsonSchema(recombinations_schema(offer))]
    return held, Field(default_factory=list)


class OneMove(LayerControls):
    """A layer's reply where a control is offered. Its wire is one ``reply``, the layer's steer or one control
    alone: a control sent as a key ahead of the steer's required ones is closed by the model as its whole answer,
    and a strict decoder pads to `max_tokens`. The union sits under a key since a strict host takes no union at the
    root, and each arm opens on its own key. Its parse reads the fields of what ``reply`` holds."""

    arms: ClassVar[tuple[type[OptimizerResponseModel], ...]]

    @classmethod
    def model_json_schema(cls, *args: Any, **kwargs: Any) -> dict[str, Any]:
        sent = create_model(cls.__name__, __base__=OptimizerResponseModel, reply=(Union[cls.arms], ...))  # noqa: UP007
        return sent.model_json_schema(*args, **kwargs)

    @model_validator(mode="before")
    @classmethod
    def _opened(cls, data: object) -> object:
        if isinstance(data, dict) and data.keys() != {"reply"}:
            raise ValueError('answer {"reply": ...}, holding the steer or one proposal alone')
        held = data["reply"] if isinstance(data, dict) else data
        said = held if isinstance(held, dict) else {}
        for name in LayerControls.model_fields:
            if isinstance(sent := said.get(name), dict) and sent and all(v is None for v in sent.values()):
                raise ValueError(f"{name} says nothing: give its reason, or answer the steer")
        return held


def _controls[M: OptimizerResponseModel](
    steer: type[M], move: type[OneMove], terminating: bool, forking: bool, stand_on: tuple[str, ...]
) -> type[M]:
    """*steer*, else the *move* of it and of each control offered: the stop where *terminating*, the fork
    where *forking*, its ``stand_on`` closed on the re-elections offered."""
    fork = fork_proposal_model(stand_on) if stand_on else ForkProposal
    offered: dict[str, Any] = {
        "terminate_proposal": TerminateProposal if terminating else None,
        "fork_proposal": fork if forking else None,
    }
    if not any(offered.values()):
        return steer
    held: dict[str, Any] = {name: (kind and kind | None, None) for name, kind in offered.items()}
    model = cast(type[OneMove], create_model(steer.__name__, __base__=(move, steer), **held))
    alone: dict[str, Any] = {name: (kind, ...) for name, kind in offered.items() if kind}
    model.arms = (steer, *(create_model(n, __base__=OptimizerResponseModel, **{n: f}) for n, f in alone.items()))
    return cast(type[M], model)


def control_alone(reply: BaseModel) -> bool:
    """Whether a layer's reply is a control and no steer: it holds nothing to land or to judge as one."""
    fields = type(reply).model_fields.items()
    said = {name for name, f in fields if getattr(reply, name) != f.get_default(call_default_factory=True)}
    return bool(said) and said <= LayerControls.model_fields.keys()


@functools.lru_cache(maxsize=4)
def build_l2_response_model(
    recombination: RecombinationOffer | None = None,
    terminating: bool = False,
    forking: bool = False,
    stand_on: tuple[str, ...] = (),
    *,
    tried: bool = True,
) -> type[L2ContextOutput]:
    """``None`` *recombination* offers no field; no *forking*, no fork field; an empty *stand_on*
    offers no re-election; where no edit was *tried*, the note is asked to judge none."""
    base = L2ContextOutput if recombination is None else L2RecombiningOutput
    fields: dict[str, Any] = {} if tried else {"note": (_L2Note, Field(default="", description=_NOTE_UNTRIED))}
    if recombination is not None:
        fields["recombinations"] = _recombinations_field(recombination)
    steer = create_model("L2ContextOutput", __base__=base, **fields) if fields else base
    return _controls(steer, OneMove, terminating, forking, stand_on)


# Potter's L2 reply as its line files it: the whole every model `build_l2_response_model` cuts is read by, stated once;
# its line's `offered` says which of these fields the call sent.
class L2ContextReply(L2RecombiningOutput, LayerControls):
    fork_proposal: StandingForkProposal | None = None


L2_REPLY_KIND = "potter.l2_context"
REPLY_KINDS.files(L2_REPLY_KIND, L2ContextReply, request=L2ContextOutput)


_Plan = Annotated[str, BeforeValidator(_truncate_marked(L3_PLAN_LENGTH.cut)), _PROSE]


class L3PlanOutput(OptimizerResponseModel):
    plan: _Plan = Field(
        description=(
            "The strategy L1, L2 and L3 read until the next replan. Say what L2 and L1 "
            "should DO — L2 tells L1 where its edits are alike or aimed at no failure, and moves which "
            "panels it sees and how wide it explores; L1 changes the target prompt's elements. A plan written in the solver's "
            "vocabulary instructs neither, and rides every downstream call regardless."
        )
    )
    note: Annotated[str, BeforeValidator(_truncate_marked(L3_NOTE_LENGTH.cut)), _PROSE] = ""
    rationale: Annotated[str, BeforeValidator(_truncate_marked(L3_RATIONALE_LENGTH.cut)), _PROSE] = ""


@functools.lru_cache(maxsize=4)
def build_l3_response_model(*, terminating: bool, forking: bool, stand_on: tuple[str, ...] = ()) -> type[L3PlanOutput]:
    return _controls(L3PlanOutput, _PlanOrControl, terminating, forking, stand_on)


class _PlanOrControl(OneMove):
    plan: _Plan = ""

    @model_validator(mode="after")
    def _says_one(self) -> Self:
        if "plan" not in self.model_fields_set and not control_alone(self):
            raise ValueError("no plan and no proposal: write one")
        return self


# Potter's L3 reply as its line files it: the whole every model `build_l3_response_model` cuts is read by.
class L3PlanReply(L3PlanOutput, LayerControls):
    # Empty where the reply is a control alone.
    plan: _Plan = ""
    fork_proposal: StandingForkProposal | None = None


REPLY_KINDS.files("potter.l3_plan", L3PlanReply, request=L3PlanOutput)


# At import, not in a test: a model on plain `StrictModel` typechecks and passes the drift gate.
_leaky = sorted(
    title
    for _model in (L1CritiqueOutput, L2ContextOutput, L3PlanOutput)
    for _schema in (_model.model_json_schema(),)
    for block in (_schema, *(_schema.get("$defs") or {}).values())
    if block.get("description") and (title := str(block.get("title", _model.__name__)))
)

if _leaky:
    raise RuntimeError(
        "Optimizer response schemas carry a class-level `description` — a class docstring "
        f"hoisted onto the wire, read by the model on every call: {_leaky}. Inherit "
        "`OptimizerResponseModel`; put model-facing text in `Field(description=)`."
    )
del _leaky

# The wires the builders above emit at their smallest offer, none with an array unbounded: a list with no `maxItems` is
# one a decoder may run to `max_tokens`.
_one_locus = RecombinationOffer(children=1, mains=("a",), labels=("b",), loci=("f",))
_open = [
    f"{name}{at}"
    for name, wire in {
        "L1CritiqueOutput": critique_response_model(
            frozenset(range(CLUSTER_ROWS_MIN)), notes_chars=1
        ).model_json_schema(),
        "L2ContextOutput": build_l2_response_model(_one_locus, True, True, ("a",)).model_json_schema(),
        "L3PlanOutput": build_l3_response_model(terminating=True, forking=True, stand_on=("a",)).model_json_schema(),
        "recombinations": recombinations_schema(_one_locus),
    }.items()
    for at in unbounded_arrays(wire)
]
if _open:
    raise RuntimeError(f"Optimizer response schemas send arrays with no `maxItems`: {_open}")
del _one_locus, _open

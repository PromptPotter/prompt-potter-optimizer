"""A field edit IS a prompt edit."""

import functools
import re
from collections.abc import Callable, Mapping
from typing import Annotated, Any, ClassVar, Literal, Self, Union, cast

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    Field,
    WithJsonSchema,
    create_model,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError

from promptpotter.application.optimizers.potter.dispatch.bundle import (
    L3_NOTE_MAX_CHARS,
    L3_PLAN_MAX_CHARS,
    LAYOUT_SCHEMA_INSTRUCTION,
    MARKUP,
    RecombinationOffer,
)
from promptpotter.application.optimizers.potter.dispatch.layout import L1_GENERATE_LAYOUT, layout_json_schema
from promptpotter.domain.failures import ValidationReason
from promptpotter.domain.optimizer_template import OptimizerResponseModel, unbounded_arrays
from promptpotter.domain.records.llm_calls import REPLY_KINDS
from promptpotter.domain.strict_model import NonNegativeWireFloat, WireInt
from promptpotter.shared.answer_text import truncate


def _truncate(max_len: int) -> Callable[[Any], Any]:
    """Pydantic's ``max_length`` alone would discard the ENTIRE reply on one overrun and force a paid repair.
    A dict's lists are each cut: a layout edit's regions."""

    def _v(value: Any) -> Any:
        if isinstance(value, dict):
            return {key: _v(held) for key, held in value.items()}
        if isinstance(value, (str, list)) and len(value) > max_len:
            return value[:max_len]
        return value

    return _v


VARIANT_PROSE_MAX = 320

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


# Every free-text field of a reply the next prompt renders bare.
_PROSE = AfterValidator(_free_of_markup)


def _one_script_values(value: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    for fields in value.values():
        for text in fields.values():
            if isinstance(text, str):
                _one_script(text)
    return value


def _truncate_marked(max_len: int) -> Callable[[Any], Any]:
    """The marker is VISIBLE: a silent mid-quote cut reads downstream as a complete-but-wrong steer."""

    # Never beside a wire `maxLength`: a provider grammar enforcing it cuts first, unmarked.

    return lambda value: truncate(value, max_len) if isinstance(value, str) else value


CLUSTER_MECHANISM_MAX = 60
CLUSTER_CLAIM_MAX = 320
# What a claim and a fix are asked for: words, which a model keeps to and characters it does not, well inside the
# character bounds that cut them.
CRITIQUE_SENTENCE_WORDS = 35
# A cluster is a MECHANISM, and one row shows no mechanism: the next generator rewrites around that row.
CLUSTER_ROWS_MIN = 2
CLUSTERS_MAX = 3


class VariantEvidenceGrounding(OptimizerResponseModel):
    """`validators.py::l1_evidence_grounding` reads the quote in the row's own entry or a panel header, else in one panel line."""

    row: WireInt | None = Field(
        default=None, description="The `[#id]` of the row whose entry holds the quote; null for a line naming no row."
    )
    # Never truncated: the check reads it whole.
    citation: str = Field(
        description=(
            "A verbatim run of words from ONE line of that entry, its id left out; `…` stands "
            "where you skip words or where the panel cut the line."
        )
    )


# Keyed by the pipeline's nodes, so `l1_wire_schema.py` states each field per pipeline.
_PER_PIPELINE: dict[str, Any] = {"type": "object", "properties": {}, "additionalProperties": False}

EditOp = Literal["replace", "insert_after", "delete"]


class L1Edit(OptimizerResponseModel):
    # Loose at the parse boundary: `l1_wire_schema.py` closes it on the open prompt fields.
    at: str
    op: EditOp
    anchor: str = Field(description="A verbatim span the field's CURRENT text holds once; empty for the whole field.")
    text: Annotated[str, AfterValidator(_one_script)] = Field(description="The new text; empty for delete.")


class L1Variant(OptimizerResponseModel):
    """Node keys stay loose so a backend-specific node name never fails the parse; a no-op variant parses beside one that edits, and `validators.py::detect_invariants` drops that arm alone."""

    # Field order is GENERATION order; optional at the PARSE boundary only, REQUIRED on the wire (`l1_wire_schema.py`).
    evidence_grounding: VariantEvidenceGrounding | None = None
    # The child's `changes_description`: decided before the edits, it can only state what they carry.
    mechanism: Annotated[
        str, BeforeValidator(_truncate_marked(VARIANT_PROSE_MAX)), AfterValidator(_one_script), _PROSE
    ] = Field(
        description=(
            "The change this variant makes, FIRST, then the failure mechanism it tests: "
            f"at most {VARIANT_PROSE_MAX} characters, the rest is cut."
        )
    )
    # Rows, never a label: a name is coined freely, an id is checked against the prompt.
    targets_rows: list[int] = Field(
        default_factory=list,
        json_schema_extra={"minItems": CLUSTER_ROWS_MIN},
        description=(
            "The rows this edit must hold for, by their `[#id]` marks — at least two, and all "
            "inside ONE critique cluster where the CRITIQUE panel lists clusters."
        ),
    )
    # A field left unedited is no key, so nothing restates the parent.
    edits: list[L1Edit] = Field(default_factory=list)
    pipeline_overlay: Annotated[
        dict[str, dict[str, Any]], WithJsonSchema(_PER_PIPELINE), AfterValidator(_one_script_values)
    ] = Field(
        default_factory=dict,
        description=(
            "Nested {node: {param: value}} — scalar backend tunables and "
            "`output_schema_descriptions.<path>` prose, each a param under ITS NODE, NEVER a "
            "top-level key beside the nodes. Scalar params (temperature, tokens, effort) are a "
            "last resort: at most one, and only where a panel or a runtime failure points there. "
            "Name each param you move in `mechanism`, as `node.param`; one set to the value it "
            "already runs at is no change."
        ),
    )
    shots: Annotated[dict[str, list[int]], WithJsonSchema(_PER_PIPELINE)] = Field(
        default_factory=dict,
        description="Per prompt node, the shots it runs with: demo-pool ids from the DEMO POOL "
        "panel, in order. Replaces that node's list; null keeps it.",
    )


class L1Recombination(OptimizerResponseModel):
    """A recombination spec: ids and loci only, so a child carries no text of L1's own."""

    main: str = Field(
        description="A RECOMBINATION POOL id marked main: the line the child continues, giving "
        "every locus `from_donor` omits."
    )
    donor: str = Field(description="Another pool id, of any round: it gives the `from_donor` loci.")
    from_donor: list[str] = Field(
        description="The loci, as `node.field`, the donor gives: fewer than half of those the two "
        "differ on, one where they differ on two; more drops the child mechanically."
    )
    changes_description: Annotated[
        str, BeforeValidator(_truncate_marked(VARIANT_PROSE_MAX)), AfterValidator(_one_script), _PROSE
    ]


class L1GenerateOutput(OptimizerResponseModel):
    variants: list[L1Variant]
    recombinations: list[L1Recombination] = Field(default_factory=list)


L1_REPLY_KIND = "potter.l1_generate"
# Every call's per-call class (`build_l1_response_model`) files under it.
REPLY_KINDS.files(L1_REPLY_KIND, L1GenerateOutput)


def rows_bound(marked: int) -> int:
    """The most rows one id list may name: every row the prompt marks, and never under the two a
    cluster needs, so the list's schema stays answerable where a round marks fewer."""
    return max(marked, CLUSTER_ROWS_MIN)


# An overlay's writes to those that move what the parent runs (`pipeline_overlay.py::moved_writes`).
type Moved = Callable[[Mapping[str, Mapping[str, object]]], Mapping[str, Mapping[str, object]]]


def _stated_moves(moved: Moved, stated_in: str) -> Callable[[list[L1Variant]], list[L1Variant]]:
    """The reply refused where a variant's statement leaves a lever its overlay *moved* unnamed: a round's memory
    and its reader know an arm by its statement alone."""

    def unnamed(v: L1Variant) -> str:
        levers = [f"{node}.{key}" for node, params in moved(v.pipeline_overlay).items() for key in params]
        return ", ".join(at for at in levers if not re.search(rf"(?<![\w.]){re.escape(at)}(?!\.?\w)", v.mechanism))

    def _v(variants: list[L1Variant]) -> list[L1Variant]:
        if unsaid := [f"variant {i} moves {levers}" for i, v in enumerate(variants, 1) if (levers := unnamed(v))]:
            raise ValueError(
                f"{'; '.join(unsaid)}, unnamed in its `{stated_in}`: name each as written here within its "
                f"{VARIANT_PROSE_MAX} characters, or leave it out of the overlay"
            )
        return variants

    return _v


def build_l1_response_model(
    field_names: Mapping[str, str], *, marked: int, recombination: RecombinationOffer | None, moved: Moved
) -> type[L1GenerateOutput]:
    """``populate_by_name`` stays OFF: the original key must fail, never half-apply a rename. A
    no-op variant is `validators.py::detect_invariants`' to read, on resolved node names. A
    ``targets_rows`` past the *marked* rows is cut to them, as the wire's ``maxItems`` states; *moved*
    reads an overlay's writes against the parent (`_stated_moves`)."""
    variant = _wire_variant(tuple(sorted(field_names.items())), rows_bound(marked))
    # `__class_getitem__` builds `list[variant]` as a VALUE; the subscript form is a type expression mypy rejects.
    stated = AfterValidator(_stated_moves(moved, field_names.get("mechanism", "mechanism")))
    fields: dict[str, Any] = {"variants": (Annotated[list.__class_getitem__(variant), stated], ...)}
    if recombination is not None:
        fields["recombinations"] = _recombinations_field(recombination)
    return create_model("L1GenerateOutput", __base__=L1GenerateOutput, **fields)


@functools.lru_cache(maxsize=16)
def _wire_variant(items: tuple[tuple[str, str], ...], rows: int) -> type[L1Variant]:
    names = dict(items)
    overrides: dict[str, Any] = {}
    for field in {*names, "targets_rows"}:
        info = L1Variant.model_fields[field]
        kwargs: dict[str, Any] = {"description": info.description}
        if (wire := names.get(field)) is not None:
            kwargs.update(validation_alias=wire, serialization_alias=wire)
        if info.default_factory is not None:
            kwargs["default_factory"] = info.default_factory
        elif not info.is_required():
            kwargs["default"] = info.default
        annotation = Annotated[list[int], BeforeValidator(_truncate(rows))] if field == "targets_rows" else None
        overrides[field] = (annotation or info.annotation, Field(**kwargs))
    return create_model("L1Variant", __base__=L1Variant, **overrides)


class FailureCluster(OptimizerResponseModel):
    # GENERATION order: the cluster says what it holds before its list opens, so the list ends at
    # the last row showing that mechanism; ids first ran a list on to `max_tokens`.
    mechanism: Annotated[
        str, BeforeValidator(_truncate_marked(CLUSTER_MECHANISM_MAX)), AfterValidator(_one_script), _PROSE
    ] = Field(description=("The ONE root cause, as a short label naming the cognitive move that fails."))
    claim: Annotated[str, BeforeValidator(_truncate_marked(CLUSTER_CLAIM_MAX)), AfterValidator(_one_script), _PROSE] = (
        Field(
            description=(
                "WHY these rows land wrong, in your own words: the step that breaks and what was "
                f"said against the truth, in at most {CRITIQUE_SENTENCE_WORDS} words. General over the cluster, never "
                "one row's procedure."
            )
        )
    )
    # A host may ignore `minItems`; `critique_response_model` drops what it does not hold.
    sample_ids: list[int] = Field(
        json_schema_extra={"minItems": CLUSTER_ROWS_MIN},
        description=(
            "The rows showing this mechanism, by the `[#id]` marks in the panels — at least two, "
            "and every marked row that shows it. Each id appears ONCE in the whole reply: never "
            "twice in a list, never in two clusters. Two rows that fail for different reasons are "
            "two clusters, never one."
        ),
    )


class L1CritiqueOutput(OptimizerResponseModel):
    # FIRST on purpose: the tail truncates first, and the clusters are what the generator targets.
    # A host may ignore `maxItems`: the cap is `_capped`'s, after the drop.
    failure_highlights: list[FailureCluster] = Field(
        default_factory=list,
        json_schema_extra={"maxItems": CLUSTERS_MAX},
        description="One per DISTINCT failure cluster, ≤3, largest first.",
    )
    priority_fix: Annotated[
        str, BeforeValidator(_truncate_marked(VARIANT_PROSE_MAX)), AfterValidator(_one_script), _PROSE
    ] = Field(
        description=(
            "The single strongest steer, as `<axis>: <concrete change>`, any reason after it: one sentence "
            f"of at most {CRITIQUE_SENTENCE_WORDS} words. The axis leads, before "
            "the colon, named VERBATIM from the axis list this node's prompt states. One you "
            "invent is dropped downstream and takes the steer's axis menu with it, so the next "
            "round reads a fix naming no lever it can pull."
        )
    )
    suggested_axes: Annotated[list[str], BeforeValidator(_truncate(4))] = Field(
        default_factory=list, max_length=4, description="≤4 axis names from the same list."
    )

    @field_validator("failure_highlights", mode="after")
    @classmethod
    def _capped(cls, clusters: list[FailureCluster]) -> list[FailureCluster]:
        return _struck(clusters, marked=None)

    @model_validator(mode="after")
    def _names_a_fix(self) -> Self:
        if not self.priority_fix.strip():
            raise ValueError("priority_fix is empty: name the one change")
        return self


# A per-call critique (`critique_response_model`) strikes to a roster, so the base reads every reply one wrote.
REPLY_KINDS.files("potter.l1_critique", L1CritiqueOutput)


def _struck(clusters: list[FailureCluster], *, marked: frozenset[int] | None) -> list[FailureCluster]:
    """A cluster keeps the ids *marked* by a panel (any, if None) that no earlier one holds: a row
    shows one mechanism, the largest cluster first. One left under `CLUSTER_ROWS_MIN` is dropped
    and the cap counts what stands. As `_truncate` heals an overrun: no bad cluster costs a paid repair."""
    held: set[int] = set()
    kept: list[FailureCluster] = []
    for cluster in clusters:
        ids = [i for i in dict.fromkeys(cluster.sample_ids) if i not in held]
        if len(ids := [i for i in ids if marked is None or i in marked]) >= CLUSTER_ROWS_MIN:
            kept.append(cluster.model_copy(update={"sample_ids": ids}))
            held.update(ids)
    return kept[:CLUSTERS_MAX]


def critique_response_model(marked: frozenset[int]) -> type[L1CritiqueOutput]:
    """`_struck` over the *marked* roster; the reply's valid clusters, fix and axes stand. The wire
    bounds a cluster's ids by that roster's size, the one bound `_struck` already parses to."""

    def _capped(_cls: type, clusters: list[FailureCluster]) -> list[FailureCluster]:
        return _struck(clusters, marked=marked)

    ids, highlights = FailureCluster.model_fields["sample_ids"], L1CritiqueOutput.model_fields["failure_highlights"]
    spans: dict[str, Any] = {"minItems": CLUSTER_ROWS_MIN, "maxItems": rows_bound(len(marked))}
    cluster = create_model(
        "FailureCluster",
        __base__=FailureCluster,
        sample_ids=(list[int], Field(json_schema_extra=spans, description=ids.description)),
    )
    # Named as the base's, so it replaces the cap rather than run after it.
    return create_model(
        "L1CritiqueOutput",
        __base__=L1CritiqueOutput,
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


FORK_REASON_MAX = 400


class ForkProposal(OptimizerResponseModel):
    """Carries no round offset: ``optimizers/potter/CLAUDE.md`` § The layer-control channel."""

    # Uncapped on the wire: a decoder held to a length cuts the reason mid-word.
    reason: Annotated[str, BeforeValidator(_truncate_marked(FORK_REASON_MAX)), _PROSE] = Field(
        default="", description="1-2 sentences: why this line is exhausted, and what the fork changes."
    )
    unlock_schema_field_rename: bool = Field(
        False,
        description=(
            "Let the fork's L1 rename a field on the inner l1_generate's output schema "
            "(it can only describe fields today). Set ONLY when the panels show the search "
            "stalling on what a field is FOR rather than on what it says — a field whose "
            "name misdescribes its content. Default false."
        ),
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


# The reply carries `fork_proposal` only where `PotterView.rebase_offered` holds: a model volunteers
# any field its schema carries, and a proposal the bit does not offer would leave no record.
class Forking(OptimizerResponseModel):
    fork_proposal: ForkProposal | None = None


def proposed_fork(reply: BaseModel) -> ForkProposal | None:
    return reply.fork_proposal if isinstance(reply, Forking) else None


class TerminateProposal(OptimizerResponseModel):
    reason: Annotated[str, BeforeValidator(_truncate_marked(150)), _PROSE] = Field(
        default="", description="1-2 sentences naming the cause and what the operator must fix."
    )


# The reply carries `terminate_proposal` only where `PotterView.terminate_offer` names a
# starved node: a model volunteers any field its schema carries, and an honored stop aborts.
class Terminating(OptimizerResponseModel):
    terminate_proposal: TerminateProposal | None = None


def proposed_terminate(reply: BaseModel) -> TerminateProposal | None:
    return reply.terminate_proposal if isinstance(reply, Terminating) else None


def _layout_edit(withheld: frozenset[str]) -> tuple[BeforeValidator, WithJsonSchema]:
    """What `l1_layout` carries less the *withheld* panels, on a plain dict on purpose (typed, one
    off-enum panel fails the whole model before `validate_l1_layout` can report it): each region's
    list cut at the panels it may place, as its wire's ``maxItems`` states."""
    spec = L1_GENERATE_LAYOUT
    schema = layout_json_schema(spec, description=LAYOUT_SCHEMA_INSTRUCTION, withheld=withheld)
    return BeforeValidator(_truncate(len(spec.possible - withheld))), WithJsonSchema(schema)


class L1Overrides(OptimizerResponseModel):
    temperature: NonNegativeWireFloat | None = Field(None, description="L1's sampling temperature.")
    n_variants: WireInt | None = Field(None, ge=1, description="How many variants L1 writes.")


class L2ContextOutput(OptimizerResponseModel):
    """Carries neither ``task_context`` (operator-authored, frozen for the run) nor ``action``."""

    axis_targeted: Annotated[str, BeforeValidator(_truncate_marked(60)), _PROSE] = Field(
        default="",
        description=(
            "Where the failure cluster's fix lands in the TARGET prompt, as `<node>.<field>` for "
            "a semantic failure or a param for a quantitative one — even where it shares a name "
            "with an l1_layout region. Name it on every fire; it is the anchor the lever is judged "
            "against, not a label for the lever."
        ),
    )
    l1_layout: Annotated[dict[str, list[str]], *_layout_edit(frozenset())] = Field(default_factory=dict)
    l1_overrides: L1Overrides = Field(default_factory=L1Overrides)
    # Optional at PARSE time only, so a fire that omits it still lands its layout edit.
    rationale: Annotated[str, BeforeValidator(_truncate_marked(400)), _PROSE] = Field(
        default="",
        description=(
            "Why this fire, in 1-2 sentences: the failure cluster you are attacking and the "
            "named data point behind it — a sample id, a count, a yield number. Required on "
            "every fire, including one that pulls no lever; a lever with no diagnosis behind "
            "it cannot be told from a guess."
        ),
    )


class L2RecombiningOutput(L2ContextOutput):
    recombinations: list[L1Recombination] = Field(default_factory=list)


def recombinations_schema(offer: RecombinationOffer) -> dict[str, Any]:
    """The `recombinations` field's wire shape, closed on the pool's id heads and the loci a main can take."""
    described = L1Recombination.model_fields
    spec = {
        "type": "object",
        "properties": {
            "main": {"type": "string", "enum": list(offer.mains), "description": described["main"].description},
            "donor": {"type": "string", "enum": list(offer.ids), "description": described["donor"].description},
            "from_donor": {
                "type": "array",
                "items": {"type": "string", "enum": list(offer.loci)},
                "minItems": 1,
                "maxItems": len(offer.loci),
                "description": described["from_donor"].description,
            },
            "changes_description": {"type": "string"},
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


class OneMove(OptimizerResponseModel):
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
        return data["reply"] if isinstance(data, dict) else data


def _controls[M: OptimizerResponseModel](
    steer: type[M], terminating: bool, forking: bool, stand_on: tuple[str, ...]
) -> type[M]:
    """*steer*, else the `OneMove` of it and of each control offered: the stop where *terminating*, the fork
    where *forking*, its ``stand_on`` closed on the re-elections offered."""
    fork = fork_proposal_model(stand_on) if stand_on else ForkProposal
    offered = [(Terminating, "terminate_proposal", TerminateProposal)] if terminating else []
    offered += [(Forking, "fork_proposal", fork)] if forking else []
    if not offered:
        return steer
    fields: dict[str, Any] = {name: (proposal | None, None) for _, name, proposal in offered}
    model = create_model(steer.__name__, __base__=(OneMove, steer, *(base for base, _, _ in offered)), **fields)
    alone = [
        create_model(proposal.__name__ + "Alone", __base__=OptimizerResponseModel, **{name: (proposal, ...)})
        for _, name, proposal in offered
    ]
    model.arms = (steer, *alone)
    return cast(type[M], model)


def control_alone(reply: BaseModel) -> bool:
    """Whether a layer's reply is a control and no steer: it holds nothing to land or to judge as one."""
    said = {n for n, f in type(reply).model_fields.items() if getattr(reply, n) != f.get_default(call_default_factory=True)}
    return bool(said) and said <= {*Terminating.model_fields, *Forking.model_fields}


@functools.lru_cache(maxsize=4)
def build_l2_response_model(
    withheld: frozenset[str],
    recombination: RecombinationOffer | None = None,
    terminating: bool = False,
    forking: bool = False,
    stand_on: tuple[str, ...] = (),
) -> type[L2ContextOutput]:
    """``None`` *recombination* offers no field; no *forking*, no fork field; an empty *stand_on*
    offers no re-election."""
    base = L2ContextOutput if recombination is None else L2RecombiningOutput
    fields: dict[str, Any] = {}
    if withheld:
        fields["l1_layout"] = (Annotated[dict[str, list[str]], *_layout_edit(withheld)], Field(default_factory=dict))
    if recombination is not None:
        fields["recombinations"] = _recombinations_field(recombination)
    steer = create_model("L2ContextOutput", __base__=base, **fields) if fields else base
    return _controls(steer, terminating, forking, stand_on)


# Potter's L2 reply as its line files it: the whole every model `build_l2_response_model` cuts is read by, stated once;
# its line's `offered` says which of these fields the call sent.
class L2ContextReply(L2RecombiningOutput, Terminating, Forking):
    fork_proposal: StandingForkProposal | None = None


L2_REPLY_KIND = "potter.l2_context"
REPLY_KINDS.files(L2_REPLY_KIND, L2ContextReply, request=L2ContextOutput)


_Plan =Annotated[str, BeforeValidator(_truncate_marked(L3_PLAN_MAX_CHARS)), _PROSE]


class L3PlanOutput(OptimizerResponseModel):
    plan: _Plan = Field(
        description=(
            "The strategy every later prompt reads until the next replan. Say what L2 and L1 "
            "should DO with the levers they hold — L2 moves which panels L1 sees and how wide it "
            "explores; L1 rewrites the target prompt's fields. A plan written in the solver's "
            "vocabulary instructs neither, and rides every downstream call regardless."
        )
    )
    note: Annotated[str, BeforeValidator(_truncate_marked(L3_NOTE_MAX_CHARS)), _PROSE] = ""
    rationale: Annotated[str, BeforeValidator(_truncate_marked(125)), _PROSE] = ""


@functools.lru_cache(maxsize=4)
def build_l3_response_model(*, terminating: bool, forking: bool, stand_on: tuple[str, ...] = ()) -> type[L3PlanOutput]:
    model = _controls(L3PlanOutput, terminating, forking, stand_on)
    if model is L3PlanOutput:
        return model
    move = create_model("L3PlanOutput", __base__=model, __validators__=_PLAN_OR_CONTROL, plan=(_Plan, ""))
    return move


def _plan_or_control(reply: L3PlanOutput) -> L3PlanOutput:
    if "plan" not in reply.model_fields_set and not control_alone(reply):
        raise ValueError("no plan and no proposal: write one")
    return reply


_PLAN_OR_CONTROL: dict[str, Any] = {"_plan_or_control": model_validator(mode="after")(_plan_or_control)}


# Potter's L3 reply as its line files it: the whole every model `build_l3_response_model` cuts is read by.
class L3PlanReply(L3PlanOutput, Terminating, Forking):
    # Empty where the reply is a control alone.
    plan: _Plan = ""
    fork_proposal: StandingForkProposal | None = None


REPLY_KINDS.files("potter.l3_plan", L3PlanReply, request=L3PlanOutput)


# At import, not in a test: a model on plain `StrictModel` typechecks and passes the drift gate.
_leaky = sorted(
    title
    for _model in (L1GenerateOutput, L1CritiqueOutput, L2ContextOutput, L3PlanOutput)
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

# The wires the builders above emit at their smallest offer, none with an array unbounded (`l1_wire_schema.py` holds
# L1's): a list with no `maxItems` is one a decoder may run to `max_tokens`.
_one_locus = RecombinationOffer(children=1, mains=("a",), ids=("b",), loci=("f",))
_open = [
    f"{name}{at}"
    for name, wire in {
        "L1CritiqueOutput": critique_response_model(frozenset(range(CLUSTER_ROWS_MIN))).model_json_schema(),
        "L2ContextOutput": build_l2_response_model(frozenset(), _one_locus, True, True, ("a",)).model_json_schema(),
        "L3PlanOutput": build_l3_response_model(terminating=True, forking=True, stand_on=("a",)).model_json_schema(),
        "recombinations": recombinations_schema(_one_locus),
    }.items()
    for at in unbounded_arrays(wire)
]
if _open:
    raise RuntimeError(f"Optimizer response schemas send arrays with no `maxItems`: {_open}")
del _one_locus, _open

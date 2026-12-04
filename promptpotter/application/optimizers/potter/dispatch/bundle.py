"""``Cycle``-free by contract: what a renderer reads is the node's own, through ``facade.py::PotterView``."""

import enum
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from promptpotter.application.optimizers.fence import TrustedText, UntrustedText
from promptpotter.application.optimizers.potter.dispatch.layout import NODE_LAYOUTS
from promptpotter.domain.arms import arm_name, is_leader_eligible
from promptpotter.domain.opt_search_point import OptSearchPoint
from promptpotter.domain.origin_panel import RoundEnding
from promptpotter.domain.paired_reading import ArmKey, PairedReading, RoundArm
from promptpotter.domain.pipeline_schema import SCHEMA_RENAME_PARAM, NodeSearchNarrowing, PipelineNode, PipelineSchema
from promptpotter.domain.round import Round

if TYPE_CHECKING:
    from promptpotter.application.optimizers.potter.dispatch.facade import PotterView


def rotated_by_round[T](items: Sequence[T], round_num: int, step: int) -> list[T]:
    """A panel's window rule: *items* turned *step* places per round, so round 1 reads the head and
    each later round the next window, never one head forever."""
    start = (round_num - 1) * step % len(items) if items else 0
    return [*items[start:], *items[:start]]


# What bounds an `output_schema_descriptions.<path>` value: a winner's description compounds.
SCHEMA_DESCRIPTION_MAX_CHARS = 400


def offers_param(schema: PipelineSchema, node: PipelineNode, param: str, *, schema_field_rename: bool) -> bool:
    """Whether a proposal may set *param* on *node*: an empty menu offers nothing, a layout lever
    only on a node with a layout, the rename only where it is unlocked; the wire, the catalogue and
    the critique's axes ask it alike."""
    if param in ("layout", SCHEMA_RENAME_PARAM):
        return node.name in NODE_LAYOUTS and (param == "layout" or schema_field_rename)
    return schema.param_options(node, param) != []


L3_PLAN_MAX_CHARS = 800
L3_NOTE_MAX_CHARS = 150
# Above the critique distiller's whole quota (`schemas.py::L1CritiqueOutput`): `CLUSTERS_MAX`
# clusters (mechanism, `CLUSTER_IDS_SHOWN` ids, claim) + priority_fix + axes; a runaway backstop.
CRITIQUE_MAX_CHARS = 2400
# The rebut a PEAKED axis is mutated under, which the escalation panel tells L1 to write and the
# behaviour score reads back (`behavior_checks.py::_has_peaked_rebut`).
WIDE_REBUT = "exploration_budget=wide"

SCHEMA_DESCRIPTIONS_INSTRUCTION = (
    "Each `output_schema_descriptions.<path>` key rewrites the JSON-Schema "
    "`description` of that field on this node's OWN output schema. This prose sits "
    "adjacent to the slot it governs, inside the field-filling loop, so it steers the "
    "model harder per token than the instruction does. Paths are FIXED — you describe "
    "a field, you never rename or add one. Rewrite one your prompt edit contradicts, "
    "or that underspecifies what the field should hold."
)

SCHEMA_RENAME_INSTRUCTION = (
    "Rename a field on the inner optimizer's own output schema. The model holds "
    "strong priors about what belongs under a given key, so the name steers "
    "before a single token of the value is written. Keys are the existing field "
    "names; values are the new wire names. Rename only when the current name "
    "misdescribes what the field should hold — a rename the model then fails to "
    "honour makes the round unparseable and scores it maximally dirty."
)

LAYOUT_SCHEMA_INSTRUCTION = (
    "Where in the reader node's own prompt each evidence panel is rendered. A slot is a "
    "position in that prompt, never the target-prompt field the evidence is about: the "
    "reader gets every placed panel whichever slot holds it. Keyed by SLOT — the "
    "properties are the only slots there are — each listing the panels to place there: a "
    "listed panel MOVES to that slot, an omitted one stays where it is, and a panel is only "
    "ever in one place."
)


AXES_ENUM_PREVIEW = 4
NEAR_MISS_RENDER_CAP = 2
SAMPLE_RENDER_CAP = 2
TRANSCRIPT_QUERY_CAP = 1200
TRANSCRIPT_PREDICTED_CAP = 60
SAMPLE_QUERY_CAP = 70
GROUND_TRUTH_CAP = 60
JUDGE_REASON_CAP = 200
# Compressed bytes per char a trace's second half adds to its first; below it the trace loops.
LOOP_NOVELTY = 0.05
DEGENERATE_TRACE_CAP = 600
MISS_QUERY_CAP = 100
MISS_PREDICTED_CAP = 60
MISS_GT_CAP = 40
MISS_NOTE_CAP = 120
MISS_STEP_CAP = 160
# The panel is mandatory on the critique, so this is what bounds its prompt on a dataset of any size.
MISS_ROWS_CAP = 20
# Rows on a δ the ruler hands several cells carry no order among themselves, so a few stand for all.
MISS_TIED_CAP = 5
MEMORY_ROUND_CAP = 4
MEMORY_FIELD_CAP = 2
MEMORY_VALUE_CAP = 90
# One loss is a noisy cell's chance flip; from here it is evidence about EDITING.
LOST_CELL_MIN = 2
NODE_FAILURE_RENDER_CAP = 3
RUNTIME_FAILURE_RECENCY_WINDOW = 6
VALIDATION_RENDER_CAP = 8
ANSWER_LABEL_STEM = 40
ANSWER_TALLY_ROWS = 5
DEMO_QUERY_STEM = 80
RECOMBINATION_VALUE_STEM = 160
# An id is shown, and answered, by its head, resolved over every individual the cycle measured.
RECOMBINATION_ID_CHARS = 8
LENGTH_BUDGET_TEXT = (
    "Together a variant's edits may lengthen or shorten CURRENT PROMPTS by at most {} characters; "
    "past it, either way, the variant is refused."
)
BLOCK_ID_INSTRUCTION = (
    "Each edit replaces its pooled field whole: `text` is the id of a block the PROMPT BLOCK "
    "POOL panel lists for that field."
)
# The scorer parses these, so an edit to one scores near 0 however good its reasoning.
L1_HELD_PROMPT_FIELDS: tuple[str, ...] = ("answer_format",)
# The ELECTIONS panel's reach: its latest rounds, and per round the challengers its pick beat.
ELECTION_ROUNDS_SHOWN = 8
UNELECTED_SHOWN = 2


class ElectionRow(NamedTuple):
    """One round's election as a layer that may re-elect reads it: the pick, else the arm the
    line moved on to uncrowned, and the best of the proposed arms left unelected, in the round's
    own rank."""

    round: Round
    picked: ArmKey | None
    moved_to: ArmKey | None
    unelected: tuple[ArmKey, ...]

    @property
    def stood_on(self) -> ArmKey | None:
        """The round's own arm it ended on, crowned or not: the next rounds' parent."""
        return self.picked or self.moved_to


def election_table_rows(rounds: Sequence[Round]) -> list[ElectionRow]:
    rows: list[ElectionRow] = []
    for rr in rounds:
        if rr.election is None or rr.election.ending is RoundEnding.ADOPTED:
            continue
        picked = rr.election.selected
        moved_to = rr.election.leading if rr.election.ending is RoundEnding.MOVED else None
        ranked = (row.reading.arm.key for row in rr.ranked())
        unelected = tuple(
            key
            for key in ranked
            if key not in (picked, moved_to) and key in rr.proposed and is_leader_eligible(rr.proposed[key])
        )
        rows.append(ElectionRow(rr, picked, moved_to, unelected[:UNELECTED_SHOWN]))
    return rows[-ELECTION_ROUNDS_SHOWN:]


class StandOn(NamedTuple):
    """An arm `fork_proposal.stand_on` may name, and its reading over the arm the line stands on."""

    at: RoundArm
    reading: PairedReading


def reelection_roster(rounds: Sequence[Round]) -> dict[str, RoundArm]:
    """By label, every arm the ELECTIONS panel lists, the one the line stands on now included."""
    roster: dict[ArmKey, tuple[str, RoundArm]] = {}
    for row in election_table_rows(rounds):
        for key in ((row.stood_on,) if row.stood_on is not None else ()) + row.unelected:
            if key not in roster:
                label = arm_name(key, row.round.arms[key], row.round.round).label
                roster[key] = (label, RoundArm(round=row.round.round, arm=key))
    return dict(roster.values())


def l1_target_schema(schema: PipelineSchema, nodes_ran: frozenset[str] | None) -> PipelineSchema:
    """The target as every potter node reads it: `L1_HELD_PROMPT_FIELDS` held on each prompt node,
    and a node *nodes_ran* (`Target.nodes_ran`) observed never running held whole."""
    held = NodeSearchNarrowing(prompt_fields_held=list(L1_HELD_PROMPT_FIELDS))
    return schema.narrow(
        {
            node.name: held
            if nodes_ran is None or node.name in nodes_ran
            else NodeSearchNarrowing(param_keys=[], prompt_fields_held=list(node.prompt_fields))
            for node in schema.prompt_nodes()
        }
    )


class InjectionKind(enum.StrEnum):
    MEASUREMENT = "measurement"
    DERIVED = "derived"
    TRACE = "trace"
    DIRECTIVE = "directive"

    @property
    def divisible(self) -> bool:
        """Evidence thins to a smaller sample of the same story; half a TRACE or DIRECTIVE is a different, wrong thing."""
        return self in (InjectionKind.MEASUREMENT, InjectionKind.DERIVED)


@dataclass(frozen=True)
class _Injection:
    """``citable`` is False for value-space menus and the prompt under edit: citing those grounds a mutation in itself."""

    name: str
    kind: InjectionKind
    render: Renderer
    char_cap: int | None
    citable: bool


@dataclass(frozen=True)
class PoolParent:
    """One recombination pool entry: a measured individual, its θ on the round's one scale (``None``
    where that scale reads none of it), and whether it is in the population a main is drawn from."""

    individual: OptSearchPoint
    theta: float | None
    main: bool

    @property
    def id(self) -> str:
        return self.individual.id[:RECOMBINATION_ID_CHARS]


class RecombinationOffer(NamedTuple):
    """What a host's recombination slot is closed on: the children it may name, the id heads a main
    and a donor may take, and the locus names a donor may give."""

    children: int
    mains: tuple[str, ...]
    ids: tuple[str, ...]
    loci: tuple[str, ...]


@dataclass(frozen=True)
class Item:
    """An ``UntrustedText`` is dataset-derived; the fence around it is the composition's to emit."""

    text: TrustedText | UntrustedText
    # The `[#id]` row this item is about: a grounding citing that row is searched in it.
    row: int | None = None
    # It quotes its row whole.
    whole: bool = False
    # What it says instead once a placed item, in any panel, quotes its row whole.
    short: TrustedText | UntrustedText | None = None


def trusted(text: str) -> list[Item]:
    """A renderer's one trusted item; an empty *text* places nothing."""
    return [Item(TrustedText(text))]


Renderer = Callable[["PotterView"], list[Item]]

_REGISTRY: dict[str, _Injection] = {}


def signal(name: str, *, kind: InjectionKind, char_cap: int | None, citable: bool) -> Callable[[Renderer], Renderer]:
    def deco(fn: Renderer) -> Renderer:
        if name in _REGISTRY:
            raise ValueError(f"duplicate injection signal {name!r}")
        _REGISTRY[name] = _Injection(name, kind, fn, char_cap, citable)
        return fn

    return deco


def injection_registry() -> dict[str, _Injection]:
    """Complete only after every renderer module is imported, which ``registry.injection_table()`` does."""
    return dict(_REGISTRY)

import functools
import json
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from pathlib import Path
from typing import Any, Literal, NamedTuple, cast

from pydantic import BaseModel, ValidationError

from promptpotter.application.config_map import refused_couplings
from promptpotter.application.optimizer_contract import (
    BEHAVIOUR_KEYS_FILE,
    NODE_MEMBERS,
    Adapter,
    BehaviourKeys,
    ClosingRound,
    Controller,
    CountKnob,
    DrawSize,
    Eliminator,
    Initializer,
    LengthKnobs,
    LlmNode,
    MintFacts,
    NodeMember,
    Omittable,
    Proposer,
    RoundWalk,
    Sampler,
    Selector,
    Steer,
    Survivor,
)
from promptpotter.application.scoring.formula.compiler import compile_expression, grader_calls, knob_text_reads
from promptpotter.config.paths import PACKAGE_ROOT, checkin_assets_root, optimizers_root
from promptpotter.config.prompt_blocks import PackShelf
from promptpotter.domain.arms import ArmRole
from promptpotter.domain.campaign_config import ArmGateMode, CallTarget, CampaignConfig, OptimizationConfig
from promptpotter.domain.dashboard_rows import OptimizerLimit
from promptpotter.domain.evaluator import GraderCall, PartText
from promptpotter.domain.opt_search_point import node_source
from promptpotter.domain.optimizer_state import RoundOutput, StatePart, StateSlice
from promptpotter.domain.optimizer_template import PROMPT_FIELDS, OptimizerPromptTemplate
from promptpotter.domain.phase_acts import Coupling
from promptpotter.domain.phases import CampaignPhase
from promptpotter.domain.pipeline_manifest import (
    AUTHORED_MANIFEST,
    CHECKIN_MANIFEST,
    CHECKIN_NODE,
    AuthoredBenchRow,
    AuthoredMemberRow,
    CheckinPipelineManifest,
    ManifestNode,
    ManifestSwitch,
    PipelineManifest,
    checked_call,
    prompt_edits,
    prompt_key,
)
from promptpotter.domain.pipeline_params import CALL_CONFIG_KEYS, NodeCall, lay_nodes, node_config_path, resolved_key
from promptpotter.domain.pipeline_parsing import parse_manifest
from promptpotter.domain.pipeline_schema import (
    DEFAULT_PIPELINE,
    INITIAL_POPULATION,
    JSON_TYPES,
    MEMBER_KINDS,
    PHASE_PIPELINES,
    RUN_INIT,
    ManifestNodeOverlay,
    NodeKind,
    PipelineNode,
    PipelineSchema,
    json_type_admits,
    param_arm,
)
from promptpotter.domain.pool import Access, DemoPool, Pool
from promptpotter.domain.prompt_block import Presumption
from promptpotter.domain.round import OptimizerFact
from promptpotter.domain.scoring import GradedParts, ScoringFormulaError
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.treatment import Treatment
from promptpotter.infrastructure.llm.capabilities import resolve_menu
from promptpotter.infrastructure.llm.model_catalogue import model_row, stated_range_breaches
from promptpotter.infrastructure.store.dataset_access import campaign_defaults
from promptpotter.infrastructure.store.io import Signature, file_sig, read_yaml
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.errors import (
    REFUSED_BY,
    FileKind,
    FileUnreadableError,
    InputAuthor,
    NotFoundError,
    OperatorInputError,
    PayloadInvalidError,
    unknown_slots_said,
    validation_reason,
)
from promptpotter.shared.hashing import normalized_module, stable_hash
from promptpotter.shared.import_walk import import_closure, package_imports
from promptpotter.shared.measurement_context import MeasurementRole


@functools.lru_cache(maxsize=16)
def _read_manifest(path: Path, _sig: Signature | None) -> PipelineManifest | ManifestSwitch:
    """The manifest file at *path*, a whole one resolved row by row (`_resolved_row`), a switch as stated."""
    # Keyed on path AND its validator: an operator's edit or tenant shadow lands without a restart.
    if not path.is_file():
        raise FileNotFoundError(f"no optimizer manifest at {path}")
    authored = AUTHORED_MANIFEST.validate_python(read_yaml(path))
    if isinstance(authored, ManifestSwitch):
        return authored
    stated = {field: getattr(authored, field) for field in authored.model_fields_set}
    nodes = {node: _resolved_row(row) for node, row in authored.nodes.items()}
    return PipelineManifest.model_validate({**stated, "nodes": nodes})


def _resolved_row(row: AuthoredMemberRow | AuthoredBenchRow) -> ManifestNode:
    """The one door from an authored row to a resolved one: a member row's kind is its member's."""
    stated = {field: getattr(row, field) for field in row.model_fields_set}
    if isinstance(row, AuthoredMemberRow):
        stated["type"] = NODE_MEMBERS.get(row.member).kind
    return ManifestNode.model_validate(stated)


Holds = Literal["exactly one", "at most one", "at least one", "any number of"]


def _role(holds: Holds, *kinds: NodeKind) -> dict[str, Any]:
    """A `RoundPlan` field the round walk fills: the node kinds it admits and how many it holds."""
    return {"admits": frozenset(kinds), "holds": holds}


class ReferenceRead(NamedTuple):
    """The round's read of the adopted (`run_standing.py::declared_selection`): pass role, bracket, and for good?"""

    role: ArmRole
    bracket: CampaignPhase
    permanent: bool = False


ADOPTED_READ = ReferenceRead(MeasurementRole.ADOPTED, CampaignPhase.MEASURE)


@dataclass(frozen=True)
class RoundPlan:
    """What the bench walks, by role: built once, at load, so a walk the bench cannot run is refused before a mint."""

    initializers: tuple[Initializer, ...]
    initial_population: tuple[Proposer, ...]
    # Its own round, read against C0 (LEVI's calibration); else the seeds race round 1's offspring (CAPO).
    seeds_alone: bool
    gate: ArmGateMode
    # The round walk, a field per role in the order it lists them (`_round_plan`): a node takes
    # the first role at or past the one before it that admits its kind, so one kind serves two.
    sampler: Sampler = field(metadata=_role("exactly one", NodeKind.SAMPLER))
    proposers: tuple[Proposer, ...] = field(metadata=_role("at least one", NodeKind.LLM, NodeKind.ALGORITHM))
    # Races the measurement node's walk.
    eliminator: Eliminator | None = field(metadata=_role("at most one", NodeKind.ELIMINATOR))
    # The gateway is no member: the bench's scoring walks it, so the plan holds its name.
    measurement: str = field(metadata=_role("exactly one", NodeKind.GATEWAY))
    selector: Selector = field(metadata=_role("exactly one", NodeKind.SELECTOR))
    # Absent, the selector's ``ranked`` is the next population whole.
    survivor: Survivor | None = field(metadata=_role("at most one", NodeKind.ALGORITHM))
    adapters: tuple[Adapter, ...] = field(metadata=_role("any number of", NodeKind.LLM))
    controller: Controller | None = field(metadata=_role("at most one", NodeKind.CONTROLLER))
    # The round's acts, the optimizer's here; check-in's plan holds its own (`origin.py::checkin_plan`).
    reference: ReferenceRead = ADOPTED_READ
    crown: Literal["panel_gate", "origin_gate"] = "panel_gate"
    verify: Literal["saturation", "noise_floor"] = "saturation"

    @property
    def round_walks(self) -> dict[str, tuple[Proposer, ...]]:
        """The proposers of each walk that is a round of its own, by pipeline, as `walk` decides it: seeds heading round 1 are its."""
        walks = (self.walk(stands=True), self.walk(stands=False))
        return {walk.pipeline: walk.proposers for walk in walks}

    def walk(self, *, stands: bool) -> RoundWalk:
        """A round seeds only where no population stands: a resumed one restores its own."""
        if not self.initial_population or stands:
            return RoundWalk(DEFAULT_PIPELINE, (), self.proposers, self.gate)
        if self.seeds_alone:
            return RoundWalk(INITIAL_POPULATION, (), self.initial_population, self.gate)
        return RoundWalk(DEFAULT_PIPELINE, self.initial_population, self.proposers, self.gate)

    @property
    def first_walk(self) -> tuple[NodeMember, ...]:
        """Every role's members as the first rounds walk them: seeds alone walk a round of their own, and the arms' proposers after it close as if it wrote nothing."""
        first = self.walk(stands=False)
        after = self.walk(stands=True).steps if first.pipeline == INITIAL_POPULATION else ()
        walked = (self.sampler, *first.steps, *after, self.eliminator, self.selector, self.survivor)
        return tuple(m for m in (*walked, *self.adapters, self.controller) if m is not None)


def _walk_refused(name: str, why: str) -> PayloadInvalidError:
    return OperatorInputError(f"optimizer {name!r}: {why}", code="optimizer_roster_open")


def row_members(name: str, rows: Mapping[str, ManifestNode]) -> dict[str, NodeMember]:
    """Each of optimizer *name*'s *rows* by the member it runs: the library's entry its `member` names, built under
    the row's name of its `member_data` (`NodeMember.built`). A row naming none is the bench's to run, which no llm row here is."""
    members: dict[str, NodeMember] = {}
    for node, row in rows.items():
        if row.member is None:
            if row.type is NodeKind.LLM:
                raise _walk_refused(name, f"llm node {node!r} names no `member`: the bench runs no llm row of its own.")
            continue
        members[node] = NODE_MEMBERS.get(row.member).built(node, row.member_data)
    return members


def _leaves(at: str, held: object) -> dict[str, Any]:
    if not isinstance(held, dict) or not held:
        return {at: held}
    return {path: v for key, value in held.items() for path, v in _leaves(f"{at}.{key}" if at else key, value).items()}


def _llm_members(members: Mapping[str, NodeMember]) -> dict[str, LlmNode]:
    return {node: member for node, member in members.items() if isinstance(member, LlmNode)}


def reply_schema(node: str, model: type[BaseModel]) -> dict[str, Any]:
    """*node*'s `resolved_schemas` entry for the reply *model* its member declares (the check-in's too)."""
    schema = model.model_json_schema()
    return {
        # DECLARATION order, never sorted: field order is generation order (`NodeOutputSchema`).
        "fields": list(schema.get("properties", {})),
        # The wire ships `strict: True` (`openai_compat.py`), so the manifest says so too.
        "json_schema": {"name": node, "strict": True, "schema": schema},
    }


def _round_plan(
    name: str,
    schema: PipelineSchema,
    members: Mapping[str, NodeMember],
    seeds_walk: Literal["alone", "before_default"] | None,
    gate: ArmGateMode,
) -> RoundPlan:
    walk = schema.pipelines[DEFAULT_PIPELINE]
    declared = {n.name: n.kind for n in schema.declared_nodes}
    if undeclared := [n for n in walk if n not in declared]:
        raise _walk_refused(name, f"`default` walks {undeclared}, which it does not declare.")
    if strays := [n for w in (INITIAL_POPULATION, RUN_INIT) for n in schema.pipelines.get(w, ()) if n not in members]:
        raise _walk_refused(name, f"walks {strays}, which name no member.")
    roles = [f for f in fields(RoundPlan) if "admits" in f.metadata]
    held: dict[str, list[str]] = {role.name: [] for role in roles}
    at = 0
    for node in walk:
        kind = declared[node]
        rank = next((i for i in range(at, len(roles)) if kind in roles[i].metadata["admits"]), None)
        if rank is None:
            raise _walk_refused(
                name,
                f"`default` walks {kind} node {node!r} after its {roles[at].name}, where the "
                f"bench has no role for it: a round runs {[r.name for r in roles]}, in that order.",
            )
        at = rank
        held[roles[at].name].append(node)

    filled: dict[str, Any] = {}
    for role in roles:
        nodes, holds = held[role.name], role.metadata["holds"]
        many = holds in ("at least one", "any number of")
        if (holds in ("exactly one", "at least one") and not nodes) or (not many and nodes[1:]):
            kinds = "/".join(sorted(kind.value for kind in role.metadata["admits"]))
            raise _walk_refused(
                name,
                f"`default` walks {nodes or 'no node'} as its {role.name}, where a round holds "
                f"{holds} {kinds} node: its walk is {walk}.",
            )
        # A gateway is no member: the plan holds its name.
        held_by = [n if declared[n] is NodeKind.GATEWAY else members[n] for n in nodes]
        filled[role.name] = tuple(held_by) if many else next(iter(held_by), None)
    initial = [cast("Proposer", members[n]) for n in schema.pipelines.get(INITIAL_POPULATION, ())]
    walks: tuple[tuple[str, Sequence[Proposer]], ...] = (
        (DEFAULT_PIPELINE, filled["proposers"]),
        (INITIAL_POPULATION, initial),
    )
    for pipeline, walked in walks:
        if misplaced := [p.name for at, p in enumerate(walked) if p.proposes == ("edits" if at == 0 else "opens")]:
            raise _walk_refused(
                name,
                f"`{pipeline}` must walk a proposer that makes or adds arms first, and only ones adding or editing "
                f"arms after — {misplaced} of {[p.name for p in walked]} are out of place.",
            )
    if bool(initial) != (seeds_walk is not None):
        raise _walk_refused(
            name,
            f"a manifest walking `{INITIAL_POPULATION}` declares `initial_population_walks`, and only such a manifest "
            f"does — it walks {[p.name for p in initial]} and declares {seeds_walk!r}.",
        )
    initializers = [members[n] for n in schema.pipelines.get(RUN_INIT, ())]
    if strays := [m.name for m in initializers if not isinstance(m, Initializer)]:
        raise _walk_refused(name, f"`{RUN_INIT}` walks {strays}, which are no pool initializer: it seeds pools alone.")

    plan = RoundPlan(
        initializers=tuple(cast("Initializer", m) for m in initializers),
        initial_population=tuple(initial),
        seeds_alone=seeds_walk == "alone",
        gate=gate,
        **filled,
    )
    return _openers_read(plan) if gate == "author" else plan


def _openers_read(plan: RoundPlan) -> RoundPlan:
    """*plan* under ``author``, the seat the whole proposer side: an opener (an adapter, the controller)
    walks only where a member walking beside it reads what it, or a member it fires, writes. Potter's
    ladder stops, forks and re-elects only off its fired layers' replies, so those acts go with it."""
    openers = tuple(m for m in (*plan.adapters, plan.controller) if m is not None)
    read = {kind for member in plan.first_walk if member not in openers for kind in member.reads}
    walking: list[NodeMember] = []
    while joined := [o for o in openers if o not in walking and read & {k for m in (o, *_fires(o)) for k in m.writes}]:
        walking += joined
        read |= {kind for opener in joined for member in (opener, *_fires(opener)) for kind in member.reads}
    controller = plan.controller if plan.controller in walking else None
    return replace(plan, adapters=tuple(a for a in plan.adapters if a in walking), controller=controller)


class KnobText(NamedTuple):
    """One text a knob of the selected optimizer holds, the knob marked by `PartText` (E7)."""

    node: str
    knob: str
    text: str
    marker: PartText
    # The manifest's own value, no overlay laid over it.
    shipped: bool

    @property
    def subject(self) -> str:
        return f"text {self.text!r} of optimization.nodes.{self.node}.config.{self.knob}"


@dataclass(frozen=True)
class ManifestSelection:
    """``manifest`` is as resolved, a switch laid onto what it extends; ``schema`` is it parsed with the overlay applied."""

    name: str
    manifest: PipelineManifest
    overlay: Mapping[str, Mapping[str, Any]]
    schema: PipelineSchema
    resolved_schemas: Mapping[str, Any]
    plan: RoundPlan
    # The members `plan` walks, closed under what each consults or fires, in declared order.
    member_nodes: tuple[str, ...]
    # Each row's member, by node: every read of "which member is this node" asks it (`member`).
    node_members: Mapping[str, NodeMember]
    # Validated once, at selection: each llm node's config, and each member's knobs.
    node_configs: Mapping[str, NodeCall]
    node_knobs: Mapping[str, StrictModel]
    # Each llm node's outer levers as laid (an L4 cell's, `spawn.py::arm_edit`), refused at selection where unusable.
    node_levers: Mapping[str, Mapping[str, Any]]
    # Each llm node's keys its manifest config leaves to `optimization.call_target`.
    called: Mapping[str, tuple[str, ...]]
    # Every manifest directory it resolved from: its own, then what a switch extends and swaps from.
    directories: tuple[Path, ...]
    # The install it was selected under, whose manifests and templates it reads.
    root: Root
    # What no run reads of a row, its prose and its permissions: no `treatment` nor L4 lever does either.
    ROW_UNRUN = frozenset({"description", "makes", "optimizer"})

    def _carried(self) -> frozenset[type[StatePart]]:
        return frozenset(kind for member in self.members for kind in member.reads | member.writes)

    @property
    def slices(self) -> tuple[type[StateSlice], ...]:
        """Every kind a member it names reads or writes, which its rounds bank."""
        return tuple(sorted((k for k in self._carried() if issubclass(k, StateSlice)), key=lambda k: k.kind))

    @property
    def outputs(self) -> tuple[type[RoundOutput], ...]:
        return tuple(sorted((k for k in self._carried() if issubclass(k, RoundOutput)), key=lambda k: k.kind))

    def node(self, name: str) -> PipelineNode:
        node = self.schema.get_node(name)
        if node is None:
            raise KeyError(f"optimizer {self.name!r} declares no node {name!r}")
        return node

    @property
    def selector(self) -> Selector:
        return self.plan.selector

    def elects_on(self, graded: GradedParts) -> str:
        """The campaign part, by name, its selector elects on under the campaign's *graded* parts."""
        return self.selector.elects_on(self, graded)

    @property
    def admission(self) -> float | None:
        return self.selector.admission(self)

    @property
    def sampler(self) -> Sampler:
        return self.plan.sampler

    def _asked_panel(self, search: int, pipeline: str) -> DrawSize:
        return self.sampler.drawn(self.knobs(self.sampler.name), search, pipeline)

    def round_cells_asked(self, search: int) -> int:
        """Unclamped: an ask above the search split is the finding preflight reports."""
        return self._asked_panel(search, DEFAULT_PIPELINE).cells

    def round_panel(self, search: int, pipeline: str = DEFAULT_PIPELINE) -> DrawSize:
        """An ask above the split (an L4 size) still walks no more cells than the split holds."""
        asked = self._asked_panel(search, pipeline)
        return DrawSize(min(asked.cells, search), asked.block_size)

    def round_cells(self, search: int) -> int:
        return self.round_panel(search).cells

    def round_walk_cells_ceiling(self, search: int) -> int:
        """The most cells one round's arm walks and the parent's and the adopted's reads buy on the panel."""
        ceilings = []
        pooled = self.selector.pools_parent(self)
        for pipeline, walk in self.plan.round_walks.items():
            panel, arms = self.round_panel(search, pipeline), self.walk_arms(walk)
            read = self.selector.adopted_read(panel) + sum(p.parent_read(panel) for p in walk)
            # The parent's reads are a union inside the panel's cells; a pooled parent is a second individual on them, and
            # so, on its block, is the parent of an operator's arm.
            seat = panel.block_size if self.plan.gate == "review" and self.tests_parent else 0
            ceilings.append(arms * panel.cells + min(read, panel.cells) + (panel.cells if pooled else 0) + seat)
        return max(ceilings)

    def node_config(self, name: str) -> NodeCall:
        if (config := self.node_configs.get(name)) is None:
            raise KeyError(f"optimizer {self.name!r} declares no llm node {name!r}")
        return config

    def call_settings(self, name: str) -> dict[str, Any]:
        """*name*'s engine call keys as laid, in key order: what a call is keyed and sent by; a
        node running no call lays none."""
        self.node(name)
        config = self.node_configs.get(name)
        return {} if config is None else dict(sorted(config.model_dump(include=set(CALL_CONFIG_KEYS)).items()))

    def member(self, name: str) -> NodeMember:
        return self.node_members[name]

    def knobs(self, name: str) -> StrictModel:
        if (knobs := self.node_knobs.get(name)) is None:
            raise KeyError(f"optimizer {self.name!r} declares no member {name!r}")
        return knobs

    def knobs_of[T: StrictModel](self, name: str, kind: type[T]) -> T:
        knobs = self.knobs(name)
        if not isinstance(knobs, kind):
            raise TypeError(f"{name}'s knobs are {type(knobs).__name__}, not {kind.__name__}")
        return knobs

    def roster_one(self, member: type) -> str:
        """The load held every class a member addresses (`_edges_of`) to one roster member."""
        (name,) = (n for n in self.member_nodes if isinstance(self.member(n), member))
        return name

    def _owner(self, member: NodeMember, holds: Callable[[NodeMember], bool], what: str) -> NodeMember:
        """It where it *holds*, else the ONE consulted member that does: a reader of that member's
        view never declares it beside it."""
        if holds(member):
            return member
        consulted = (self.member(self.roster_one(c)) for c in member.consults)
        if len(held := [m for m in consulted if holds(m)]) != 1:
            raise LookupError(f"{member.name!r} reaches {what} through {len(held)} members, not one")
        return held[0]

    def knob_owner(self, member: NodeMember, kind: type[StrictModel]) -> str:
        return self._owner(member, lambda m: issubclass(m.knobs, kind), f"{kind.__name__} knobs").name

    def reached_knobs[T: StrictModel](self, member: NodeMember, kind: type[T]) -> T:
        return self.knobs_of(self.knob_owner(member, kind), kind)

    def draw_owner(self, member: NodeMember, pool: type[Pool]) -> NodeMember:
        return self._owner(member, lambda m: pool in m.draws, f"the {pool.kind!r} pool")

    def access(self, member: NodeMember, pool: type[Pool]) -> Access:
        if (draw := member.draws.get(pool)) is None:
            raise KeyError(f"{member.name!r} draws from the {pool.kind!r} pool and does not declare it")
        return draw.access(self, member)

    def draws(self, member: NodeMember) -> frozenset[type[Pool]]:
        """The pools *member* reads entries of: an ``off`` draw reads none."""
        return frozenset(pool for pool in member.draws if self.access(member, pool) != "off")

    @property
    def shot_cap(self) -> int:
        """The most shots an operator's arm may carry: the most any proposer of a round may draw, 0 where none draws the demo pool."""
        return max(
            (
                draw.count(self, proposer)
                for proposer in (*self.plan.initial_population, *self.plan.proposers)
                if isinstance(draw := proposer.draws.get(DemoPool), CountKnob)
            ),
            default=0,
        )

    @property
    def length_budget(self) -> int | None:
        """How far any child's prompt may move from its main parent's: the one member's whose knobs are `LengthKnobs`; ``None`` where none bounds it."""
        held = [k.length_budget for k in self.node_knobs.values() if isinstance(k, LengthKnobs)]
        if len(held) > 1:
            raise TypeError(f"optimizer {self.name!r} declares {len(held)} length budgets, not one")
        return held[0] if held else None

    def pool_refusals(self, *, mint: MintFacts | None) -> list[str]:
        """Why a pool seeds nothing its readers may draw: at load with no *mint*, before a mint with its facts."""
        refused: list[str] = []
        for initializer in self.plan.initializers:
            closed = any(
                self.access(member, pool) == "closed"
                for member in self.members
                for pool in member.draws
                if pool in initializer.writes
            )
            if why := initializer.refusal(self, closed, mint):
                refused.append(why)
        return refused

    def declared_knobs(self, name: str) -> StrictModel:
        return _knobs(self.member(name), self.node(name).kind, self.manifest.nodes[name].config.laid_keys())

    def makes(self, proposer: Proposer) -> str:
        """What *proposer*'s arms are, in plain words; the load refuses a `default` proposer declaring none."""
        if (makes := self.manifest.nodes[proposer.name].makes) is None:
            raise ValueError(
                f"optimizer {self.name!r} walks proposer {proposer.name!r} in `default`, which declares no `makes`."
            )
        return makes

    @property
    def members(self) -> tuple[NodeMember, ...]:
        return tuple(map(self.member, self.member_nodes))

    @property
    def couplings(self) -> tuple[Coupling, ...]:
        """Each shot count's coupling (`CountKnob.coupling`), in roster order; a member's own are
        its knob model's (`config_map.py::coupling_decls`)."""
        return tuple(d.coupling(self, m) for m in self.members if isinstance(d := m.draws.get(DemoPool), CountKnob))

    @property
    def proposing(self) -> tuple[Proposer, ...]:
        """The proposers making each round's arms, in walk order: one that opens or adds arms and adds none here is off."""
        return tuple(p for p in self.plan.proposers if p.proposes == "edits" or p.arms(self) > 0)

    def walk_arms(self, walk: Sequence[Proposer]) -> int:
        return sum(proposer.arms(self) for proposer in walk)

    @property
    def arms_per_round(self) -> int:
        return max(map(self.walk_arms, self.plan.round_walks.values()))

    @property
    def limits(self) -> tuple[OptimizerLimit, ...]:
        return tuple(limit for member in self.members for limit in member.limits(self))

    def round_facts(self, closing: ClosingRound) -> list[OptimizerFact]:
        return [fact for member in self.members for fact in member.round_facts(self, closing)]

    def refuse_pipeline(self, schema: PipelineSchema) -> None:
        for member in self.members:
            member.refuse_pipeline(schema)

    @property
    def phases(self) -> frozenset[str]:
        stated = _llm_members(self.node_members)
        return frozenset(m.phase.phase for n in self.llm_nodes if (m := stated.get(n)) is not None and m.phase)

    @property
    def steered_axes(self) -> dict[str, set[str]]:
        return _steered_axes(self.node_members, self.llm_nodes)

    def lever_schemas(self, node: str) -> dict[str, dict[str, Any]]:
        """Each lever *node*'s row declares, what an outer run may write there beyond its prompt, by its wire schema:
        a knob's its model's field under its row's menu (`_on_menu`), the `default` what this selection runs, any other
        key's its member's. The one read: what is served is what `refuse_off_lever` holds an arm to."""
        if not (keys := _lever_keys(self.manifest, node)):
            return {}
        stated, knobs = self.member(node).lever_schemas, self.knobs(node)
        fields, menus = _knob_fields(self.member(node)), _menus(self.manifest, node)
        runs = knobs.model_dump(mode="json")
        return {
            k: {**(_on_menu(knobs, k, fields[k], menus[k]) if k in menus else fields[k]), "default": runs[k]}
            if k in fields
            else stated[k]
            for k in keys
        }

    def refuse_off_lever(self, edits: Mapping[str, Mapping[str, Any]], *, author: InputAuthor) -> None:
        """An outer arm's *edits* on this selection, *author*'s refusal where one writes a key its row declares no
        lever (its prompt and call settings aside) or a value off that lever's served menu."""
        for node, laid in edits.items():
            levers = self.lever_schemas(node)
            refused = None
            if strays := sorted(laid.keys() - {*PROMPT_FIELDS, *CALL_CONFIG_KEYS, *levers}):
                refused = f"its row in optimizer {self.name!r} declares no lever {strays}"
            for key, value in laid.items():
                if (menu := levers.get(key, {}).get("enum")) is not None and value not in menu:
                    refused = refused or f"{key} {value!r} is off the menu its row declares, {menu}"
            if refused is not None:
                raise REFUSED_BY[author](f"{node}: {refused}", code="optimizer_overlay", details={"refused": refused})

    def declared_levers(self, node: str) -> dict[str, Any]:
        """Each lever *node*'s row declares at the value this selection runs; one its member resolves away is unsaid."""
        if not (keys := _lever_keys(self.manifest, node)):
            return {}
        runs = self.knobs(node).model_dump(mode="json") | self.levers(node)
        return {k: runs[k] for k in keys if k in runs}

    def levers(self, node: str) -> dict[str, Any]:
        """*node*'s laid levers as its member resolves them, the one form every render reads."""
        return {} if (laid := self.node_levers.get(node)) is None else self.member(node).resolved_levers(laid)

    def prompt_hashes(self) -> dict[str, str]:
        """Under the bound L4 edit; a resume diverges at the first round whose banked stamp differs."""
        hashes = {}
        for node, config in self.node_configs.items():
            prompt = None if prompt_key(config) is None else running_prompt(node, config, self.manifest)
            schema_key = resolved_key(config.schema_family, config.schema_version)
            hashes[node] = stable_hash(
                [
                    None if prompt is None else prompt.prompt_fields(),
                    self.levers(node),
                    self.resolved_schemas.get(schema_key) if schema_key else None,
                    # Laid as `bench/llm_call.py::_merged_config` sends it.
                    self.call_settings(node),
                ]
            )
        return hashes

    @property
    def llm_nodes(self) -> tuple[str, ...]:
        """In declared order: `node_configs` holds each llm node's, and only theirs."""
        return tuple(self.node_configs)

    def model_calls(self, evaluator: Mapping[str, str]) -> list[tuple[str, NodeCall | GraderCall]]:
        """THE roster of what a run calls beside its connector's cells, by role, its *evaluator*'s graders included (`compiler.py::grader_calls`): admission prices it and the free tier fences it, so a new kind
        of call is both."""
        return [
            *(("optimizer", self.node_config(node)) for node in self.llm_nodes),
            *(("judge", call) for call in grader_calls(evaluator)),
        ]

    def declared_node_configs(self) -> list[tuple[str, NodeCall]]:
        """Every llm node a run DECLARES beside its pipeline, off the `default` chain too, or an
        escalation node escapes."""
        return [*self.node_configs.items(), (CHECKIN_NODE, checkin_manifest(self.root).config)]

    @property
    def proposer(self) -> str:
        """The first llm node `default` walks — the node whose model is "the optimizer's model"."""
        return next(n.name for n in self.schema.nodes if n.name in self.node_configs)

    def model(self, node: str | None = None) -> str:
        return self.node_config(node or self.proposer).answered_by()[1]

    @property
    def knob_texts(self) -> tuple[KnobText, ...]:
        """THE walk over the selected optimizer's knobs that hold a text, each text of a list its own: what E8's
        refusals (`pipeline_resolve.py::Resolution.proven_evaluator`) and the treatment read; no member checks its own."""
        out: list[KnobText] = []
        for node in self.member_nodes:
            knobs, laid = self.knobs(node), self.overlay.get(node, {})
            for name, info in type(knobs).model_fields.items():
                if (marker := next((m for m in info.metadata if isinstance(m, PartText)), None)) is None:
                    continue
                value = getattr(knobs, name)
                held = value if isinstance(value, list) else [value]
                out += [KnobText(node, name, text, marker, name not in laid) for text in held]
        return tuple(out)

    @property
    def tests_parent(self) -> bool:
        """Whether a knob's text reads an arm against its own `parent`, whose cells the round must then hold."""
        return any(
            "parent" in compile_expression(held.text, source=held.subject).aggregates for held in self.knob_texts
        )

    @property
    def reads_parent(self) -> bool:
        """Whether a proposer walking under the arm gate buys its parent's cells in every round, which a text over
        `parent` reads: `author` walks none, so no such text runs under it."""
        walks = (self.plan.walk(stands=True), self.plan.walk(stands=False))
        return all(
            any(p.parent_read(self._asked_panel(1, walk.pipeline)) > 0 for p in walk.walked.proposers) for walk in walks
        )

    @property
    def initial_sources(self) -> frozenset[str]:
        """The `node_source` of each `initial_population` node: what made an arm a text over `initial` reads."""
        return frozenset(node_source(self.name, p.name) for p in self.plan.initial_population)

    def manifest_values(self, *, whole: bool = False) -> list[dict[str, Any]]:
        """What `Treatment.manifest` hashes, each value once: the roster, each row's kind, member, member data
        and walks, less `ROW_UNRUN`, `main` and `version` (`Treatment`'s own); by node, each walked member's resolved
        knobs, one at its code default (`Omittable`) unsaid unless *whole*, or a memberless row's laid keys. A row's
        `config` is not hashed: its call settings, levers and prompt are `prompt_hashes`'s."""
        rows = self.manifest.laid_over(self.overlay).nodes
        drop = dict.fromkeys(("resolved_prompts", "version", "paper", "main"), True)
        return [
            self.manifest.model_dump(mode="json", exclude=drop | {"nodes": {"__all__": {*self.ROW_UNRUN, "config"}}}),
            {n: self.knobs(n).model_dump(mode="json", exclude_defaults=not whole) for n in self.member_nodes}
            | {n: keys for n, row in rows.items() if n not in self.node_members and (keys := row.config.laid_keys())},
        ]

    def manifest_laid(self) -> dict[str, Any]:
        """`manifest_values` whole, by dotted path, its knobs under `knobs.`, a list one leaf: what a launch files of
        its optimizer, which the next launch's drift compares leaf by leaf (`pipeline_resolve.py::defaults_drift`)."""
        rows, knobs = self.manifest_values(whole=True)
        return _leaves("", rows) | _leaves("knobs", knobs)

    def treatment(self, admits: frozenset[Presumption], shelf: PackShelf, cfg: CampaignConfig) -> Treatment:
        """Under the bound L4 edit too: two inner cells under two arms are two treatments; *admits* is the run's
        admission (`matchers.py::admits`), *shelf* its account's packs, *cfg* the campaign's, whose parts a knob's
        text reads (`compiler.py::knob_text_reads`)."""
        values: list[Any] = self.manifest_values()
        if reads := knob_text_reads((held.text for held in self.knob_texts), cfg):
            values = [*values, reads]
        return Treatment(
            optimizer=self.name,
            version=self.manifest.version,
            prompt_hashes=self.prompt_hashes(),
            manifest=stable_hash(values),
            # What an initializer seeds its pool from is prompt MATERIAL stored as data, which no file hash reads.
            behaviour=stable_hash(
                [
                    behaviour_key(self.name, self.members, self.directories),
                    {i.name: i.starting_content(self, admits, shelf) for i in self.plan.initializers},
                ]
            ),
        )


def _steered_axes(members: Mapping[str, NodeMember], nodes: Iterable[str]) -> dict[str, set[str]]:
    """The steer's roster (`LlmNode.steers`) of each llm node in *nodes*, by the row of the member it lays on
    (`_open_edges` refuses a roster holding none or two of a steered class)."""
    stated = _llm_members(members)
    out: dict[str, set[str]] = {}
    for node in nodes:
        for target, keys in (stated[node].steers if node in stated else {}).items():
            for row in (n for n, m in members.items() if isinstance(m, target)):
                out.setdefault(row, set()).update(keys)
    return out


def _lever_keys(manifest: PipelineManifest, node: str) -> list[str]:
    """What *node*'s row lets an outer run write beyond its prompt (`NodeOptimizerBlock.param_keys`)."""
    block = manifest.nodes[node].optimizer
    return [] if block is None else block.param_keys or []


def _menus(manifest: PipelineManifest, node: str) -> dict[str, list[str]]:
    """The menu *node*'s row lays on each of its levers; any other key's is the row's own search space."""
    block, levers = manifest.nodes[node].optimizer, _lever_keys(manifest, node)
    menus = {} if block is None else block.param_allowed_values or {}
    return {key: menu for key, menu in menus.items() if key in levers}


def _on_menu(knobs: StrictModel, key: str, field: Mapping[str, Any], menu: Sequence[str]) -> dict[str, Any]:
    """*key*'s schema *field* narrowed to *menu*, each value as the knob's model reads it, a text compiled; RAISES on a
    value the model refuses and on a menu of no one type."""
    held = knobs.model_dump(mode="json")
    values = [type(knobs).model_validate(held | {key: value}).model_dump(mode="json")[key] for value in menu]
    if any(isinstance(mark, PartText) for mark in type(knobs).model_fields[key].metadata):
        for text in values:
            compile_expression(text, source=f"menu of {key}")
    json_type = next((t for t in JSON_TYPES if values and all(json_type_admits(t, v) for v in values)), None)
    if json_type is None:
        raise ValueError(f"the menu of {key!r} holds {values}, of no one type")
    return {k: v for k, v in field.items() if k == "description"} | {"type": json_type, "enum": values}


def _knob_fields(member: NodeMember) -> dict[str, dict[str, Any]]:
    """Each knob that can be a lever, one whose schema states one type (`param_arm`), by that schema."""
    fields = member.knobs.model_json_schema().get("properties", {})
    return {
        key: {k: v for k, v in field.items() if k != "title"}
        for key, field in fields.items()
        if param_arm(field) is not None
    }


def running_prompt(node: str, config: NodeCall, manifest: PipelineManifest) -> OptimizerPromptTemplate:
    """The one text *node* runs, its prompt hash's read: the template under its config's field edits (an L4 cell's last)."""
    key = prompt_key(config)
    if key is None or key not in manifest.resolved_prompts:
        raise KeyError(
            f"Optimizer prompt for node {node!r} not found in resolved_prompts "
            f"(check nodes.{node}.config.prompt_family/version)."
        )
    return manifest.resolved_prompts[key].model_copy(update=prompt_edits(config))


def _refuse_unknown_main(selected: ManifestSelection) -> None:
    initializers = {initializer.name for initializer in selected.plan.initializers}
    for ref in selected.manifest.main:
        node, _, knob = ref.partition(".")
        held = (
            node in selected.member_nodes
            and node not in initializers
            and knob in selected.member(node).knobs.model_fields
        )
        if not held:
            raise ValueError(
                f"optimizer {selected.name!r} leads with {ref!r} in `main`, which is no "
                "`node.knob` of a member it walks, a pool initializer's aside: those are its pool's."
            )


def _refuse_stated_omittables(selected: ManifestSelection) -> None:
    """A shipped manifest leaves an `Omittable` knob to its code default; an operator's own may state one."""
    if not all(manifest_file(selected.root, d).is_relative_to(PACKAGE_ROOT) for d in selected.directories):
        return
    for node, member in selected.node_members.items():
        fields, laid = member.knobs.model_fields, selected.manifest.nodes[node].config.laid_keys()
        if stated := [k for k in laid if k in fields and any(isinstance(m, Omittable) for m in fields[k].metadata)]:
            raise ValueError(
                f"optimizer {selected.name!r} states {stated} on row {node!r}: a shipped manifest leaves an `Omittable` "
                "knob to its code default."
            )


def _refuse_undeclarable_levers(selected: ManifestSelection) -> None:
    """A lever is a knob of its row's member or a key it renders: never the measurement's, nor what a pool holds; a
    menu narrows a knob, so it is read here once (`lever_schemas`), an unusable value refused at load."""
    pools = {initializer.name for initializer in selected.plan.initializers}
    for node in selected.manifest.nodes:
        member = selected.node_members.get(node)
        held = {} if member is None or node in pools else {**_knob_fields(member), **member.lever_schemas}
        if strays := [key for key in _lever_keys(selected.manifest, node) if key not in held]:
            raise ValueError(
                f"optimizer {selected.name!r} declares {strays} levers of row {node!r}, which holds {sorted(held)}."
            )
        if strays := sorted(_menus(selected.manifest, node).keys() - (_knob_fields(member) if member else {}).keys()):
            raise ValueError(f"optimizer {selected.name!r} lays a menu on {strays} of row {node!r}, no knob of it.")
        try:
            selected.lever_schemas(node)
        except (ValueError, ScoringFormulaError) as exc:
            raise ValueError(f"optimizer {selected.name!r} lays a menu on row {node!r} it cannot take: {exc}") from exc


def _refuse_layout_out_of_schema_order(selected: ManifestSelection) -> None:
    """A reply layout a prompt shows opens each object's keys in the order its schema sends them:
    the model writes the layout it reads, and an id list it opens first runs on to `max_tokens`."""
    for node, config in selected.node_configs.items():
        key = resolved_key(config.schema_family, config.schema_version)
        layout = running_prompt(node, config, selected.manifest).answer_format
        if key is None or not layout:
            continue
        sent = selected.resolved_schemas[key]["json_schema"]["schema"]
        for name, obj in {"": sent, **sent.get("$defs", {})}.items():
            shown = [k for k in obj.get("properties", {}) if f'"{k}"' in layout]
            at = [layout.index(f'"{k}"') for k in shown]
            if at != sorted(at):
                raise ValueError(
                    f"optimizer {selected.name!r}: {node}'s reply layout opens {name or 'its reply'}"
                    f"'s keys out of the order its schema sends them ({shown})."
                )


def _refuse_unnamed_arms(selected: ManifestSelection) -> None:
    # At load, so a setup surface never meets a proposer it cannot name.
    for proposer in selected.plan.proposers:
        selected.makes(proposer)
    proposers = {proposer.name for proposer in selected.plan.proposers}
    if strays := sorted(n for n, node in selected.manifest.nodes.items() if node.makes and n not in proposers):
        raise ValueError(
            f"optimizer {selected.name!r} declares `makes` on {strays}, which `default` walks as no proposer."
        )


def _refuse_unknown_slots(selected: ManifestSelection) -> None:
    # Refused by the config address holding it: dispatch would render the slot empty.
    for node, member in _llm_members(selected.node_members).items():
        if node not in selected.node_configs:
            continue
        template = running_prompt(node, selected.node_config(node), selected.manifest)
        if unknown := member.unknown_slots(template):
            at = [
                ".".join(node_config_path(node, field))
                for field, text in template.prompt_fields().items()
                if any("{{" + slot + "}}" in text for slot in unknown)
            ]
            raise ValueError(f"{unknown_slots_said(node, unknown)} at {at}")


def _refuse_couplings(selected: ManifestSelection) -> None:
    """A ``refused`` coupling is a pairing no run takes, never one it falls back from: asked of
    every selection, so a resume's or a steer's overlay meets it as the mint's does."""
    refused = [f"{', '.join(c.knobs)}: {c.consequence}" for c in refused_couplings(selected)]
    if refused:
        raise ValueError("; ".join(refused))


def _refuse_unheld_steers(selected: ManifestSelection) -> None:
    laid = {n.name: n.current_config.laid_keys() for n in selected.schema.declared_nodes}
    for target, keys in selected.steered_axes.items():
        held = set(laid.get(target, {})) | _steer_levers(selected.node_members, target, keys)
        if unheld := sorted(keys - held):
            raise ValueError(
                f"optimizer {selected.name!r} steers {unheld} on node {target!r}, whose config holds no such key."
            )


def _steer_levers(members: Mapping[str, NodeMember], node: str, keys: set[str]) -> set[str]:
    """The steered keys of *node* no call setting or knob holds: levers its render lays."""
    knobs = members[node].knobs.model_fields if node in members else {}
    return keys - set(NodeCall.model_fields) - set(knobs)


def _knobs(member: NodeMember, kind: NodeKind | None, config: Mapping[str, Any]) -> StrictModel:
    model = member.knobs
    if kind in MEMBER_KINDS:
        return model.model_validate(dict(config))
    return model.model_validate({k: v for k, v in config.items() if k in model.model_fields})


def _carrying_knobs(
    schema: PipelineSchema, declared: PipelineManifest, members: Mapping[str, NodeMember]
) -> PipelineSchema:
    nodes: list[PipelineNode] = []
    for node in schema.declared_nodes:
        member = members.get(node.name)
        if member is None or not member.knobs.model_fields:
            nodes.append(node)
            continue
        dumped = _knobs(member, node.kind, declared.nodes[node.name].config.laid_keys()).model_dump(mode="json")
        knob_schema = member.knobs.model_json_schema()
        knob_schema["properties"] = {
            key: {**prop, "default": dumped[key]} for key, prop in knob_schema["properties"].items()
        }
        nodes.append(node.model_copy(update={"knob_schema": knob_schema}))
    return schema.model_copy(update={"declared_nodes": nodes})


_OWN_OPTIMIZERS = Path("optimizers")


def _folders(root: Root) -> dict[str, Path]:
    """Each optimizer folder by its name, in reading order: a shipped name keeps its shipped folder,
    and an install's own folder (`<home>/optimizers/<name>/`) serves a name none ships."""
    tiers = (optimizers_root(), root.home / _OWN_OPTIMIZERS)
    found = [d for tier in tiers if tier.is_dir() for d in sorted(tier.iterdir()) if (d / "pipeline.yaml").is_file()]
    return {d.name: d for d in reversed(found)}


def optimizer_names(root: Root) -> list[str]:
    """Every optimizer *root* runs, by the name `optimization.optimizer` selects it by."""
    return sorted(_folders(root))


def optimizer_directory(root: Root, name: str) -> Path:
    if (directory := _folders(root).get(name)) is None:
        raise NotFoundError(f"No optimizer named {name!r}", code="optimizer_unknown")
    return directory


def manifest_file(root: Root, shipped: Path) -> Path:
    """The manifest *shipped* resolves from: *root*'s copy where its operator edits one."""
    return root.shadow(_OWN_OPTIMIZERS / shipped.name / "pipeline.yaml", shipped / "pipeline.yaml")


def _located(root: Root, name: str) -> tuple[Path, PipelineManifest | ManifestSwitch]:
    directory = optimizer_directory(root, name)
    path = manifest_file(root, directory)
    return directory, _read_manifest(path, file_sig(path))


def _directories(root: Root, name: str) -> tuple[Path, ...]:
    _, authored = _located(root, name)
    read = [name]
    if isinstance(authored, ManifestSwitch):
        read += [authored.extends, *(swap.of for swap in authored.swap.values())]
    return tuple(_located(root, n)[0] for n in read)


def _stamps(root: Root, name: str) -> tuple[tuple[Path, Signature | None], ...]:
    # Every file *name* resolves from, so an edit to what a switch extends re-resolves the switch.
    paths = [manifest_file(root, directory) for directory in _directories(root, name)]
    return tuple((path, file_sig(path)) for path in paths)


def _whole(root: Root, name: str) -> PipelineManifest:
    _, authored = _located(root, name)
    if isinstance(authored, ManifestSwitch):
        raise _walk_refused(name, "a switch extends and swaps from whole manifests, never a switch.")
    return authored


def _resolved(root: Root, name: str) -> PipelineManifest:
    """*name*'s manifest; a switch's swapped node brings its prompt, and its member its reply schema."""
    _, authored = _located(root, name)
    if not isinstance(authored, ManifestSwitch):
        return _whole(root, name)
    base = _whole(root, authored.extends)
    prompts = dict(base.resolved_prompts)
    swapped: dict[str, tuple[str, ManifestNode]] = {}
    for old, swap in authored.swap.items():
        source = _whole(root, swap.of)
        node = source.nodes.get(swap.node)
        if old not in base.nodes or node is None or swap.node in base.nodes:
            raise _walk_refused(
                name,
                f"swaps {old!r} of {authored.extends!r} for {swap.node!r} of {swap.of!r}: the "
                "first must be a node of the one, the second of the other alone.",
            )
        if node.type is not base.nodes[old].type:
            raise _walk_refused(name, f"swaps {node.type} {swap.node!r} into {old!r}'s role.")
        cfg = node.config
        if key := prompt_key(cfg):
            prompts[key] = source.resolved_prompts[key]
        swapped[old] = (swap.node, node)
    nodes = dict(swapped.get(n, (n, node)) for n, node in base.nodes.items())
    pipelines = {
        walk: [swapped[n][0] if n in swapped else n for n in walked] for walk, walked in base.pipelines.items()
    }
    manifest = base.model_copy(
        update={
            "name": authored.name,
            "version": authored.version,
            "paper": authored.paper,
            "nodes": nodes,
            "pipelines": pipelines,
            "main": authored.main,
            "resolved_prompts": prompts,
        }
    ).laid_over({swap.node: swap.config for swap in authored.swap.values()})
    return manifest


def _effort_floors(home: Path, schema: PipelineSchema) -> tuple[tuple[str, str], ...]:
    """Each llm node laying no ``reasoning_effort``, with the rung a pipeline node's floor is
    (`PipelineSchema.effort_floor`), where its model's catalogue row files a measured refusal: on
    any other model the floor is unknown, so the field stays omitted and the provider's rung runs."""
    measured = [
        n
        for n in schema.declared_llm_nodes
        if "reasoning_effort" not in n.current_config.laid_keys()
        and (row := model_row(home, str(n.current_config.model))) is not None
        and row.profile is not None
        and row.profile.refuses_efforts
    ]
    routes = ((n.provider, str(n.current_config.model)) for n in measured)
    answering = schema.model_copy(update={"model_capabilities": resolve_menu(home, routes)})
    return tuple((n.name, floor) for n in measured if (floor := answering.effort_floor(n)) is not None)


def _target_under(
    declared: PipelineManifest, target: CallTarget, overlay: Mapping[str, Mapping[str, Any]]
) -> dict[str, dict[str, str]]:
    """What *target* lays beneath each llm node. Its effort is its model's: a node *declared* or *overlay* gives
    another model keeps its own effort, else that model's floor (`_effort_floors`)."""
    under = {n: target.model_dump() for n, node in declared.nodes.items() if node.type is NodeKind.LLM}
    for n, laid in under.items():
        if (overlay.get(n, {}).get("model") or declared.nodes[n].config.model or target.model) != target.model:
            del laid["reasoning_effort"]
    return under


@functools.lru_cache(maxsize=32)
def _select(
    root: Root,
    name: str,
    _stamped: tuple[tuple[Path, int], ...],
    target: CallTarget,
    overlay_json: str,
    gate: ArmGateMode,
    floors: tuple[tuple[str, str], ...] = (),
) -> ManifestSelection:
    declared = _resolved(root, name)
    overlay: dict[str, dict[str, Any]] = json.loads(overlay_json)
    under = _target_under(declared, target, overlay)
    manifest = declared.laid_over({}, under)
    if unknown := sorted(set(overlay) - set(manifest.nodes)):
        raise ValueError(
            f"optimization.nodes names {unknown}, which optimizer {name!r} does not declare "
            f"(it has {sorted(manifest.nodes)})."
        )
    if CHECKIN_NODE in manifest.nodes:
        raise ValueError(f"optimizer {name!r} declares {CHECKIN_NODE!r}, which the bench's check-in owns.")
    overlaid = manifest.laid_over(overlay)
    members = row_members(name, manifest.nodes)
    # A row's reply schema is its member's model; a family no member models is refused by its row (`_registered`).
    schemas = {
        key: reply_schema(n, model)
        for n, member in _llm_members(members).items()
        if (model := member.response_model) is not None
        and (key := resolved_key(overlaid.nodes[n].config.schema_family, overlaid.nodes[n].config.schema_version))
    }
    parsed = parse_manifest(overlaid, schemas)
    if floors:
        laid = {node: {"reasoning_effort": floor} for node, floor in floors}
        parsed = parse_manifest(overlaid.laid_over(laid), schemas)
    schema = _carrying_knobs(parsed, manifest, members)
    # NOW, never mid-round: a bad overlay or an llm node naming no model stops the run before it spends.
    llm = schema.declared_llm_nodes
    stated, steered = _llm_members(members), _steered_axes(members, (n.name for n in llm))
    levers = {
        n.name: {*stated[n.name].lever_schemas, *_steer_levers(members, n.name, steered.get(n.name, set()))}
        for n in llm
        if n.name in stated
    }
    node_configs = {
        n.name: checked_call(
            f"optimizer {name!r}",
            n.name,
            n.current_config,
            knobs=[*members[n.name].knobs.model_fields, *levers.get(n.name, ())],
        )
        for n in llm
    }
    laid_by = {n.name: n.current_config.laid_keys().items() for n in llm}
    node_levers = {
        n: laid for n, keys in laid_by.items() if (laid := {k: v for k, v in keys if k in levers.get(n, ())})
    }
    # One rule with an unknown key's: a lever no render can apply is refused, never dropped.
    if refused := [f"{node}: {why}" for node, laid in node_levers.items() for why in stated[node].lever_refusals(laid)]:
        raise ValueError("; ".join(refused))
    node_knobs = {
        n.name: _knobs(members[n.name], n.kind, n.current_config.laid_keys())
        for n in schema.declared_nodes
        if n.name in members
    }
    selected = ManifestSelection(
        name=name,
        manifest=manifest,
        overlay=overlay,
        schema=schema,
        resolved_schemas=schemas,
        plan=_round_plan(name, schema, members, manifest.initial_population_walks, gate),
        member_nodes=tuple(_reach(schema, members, schema.pipelines)),
        node_members=members,
        node_configs=node_configs,
        node_knobs=node_knobs,
        node_levers=node_levers,
        called={
            n.name: keys
            for n in llm
            if (keys := tuple(k for k in under[n.name] if k not in declared.nodes[n.name].config.laid_keys()))
        },
        directories=_directories(root, name),
        root=root,
    )
    # At load, never mid-round: an edge no roster member closes would raise inside round 1.
    if open_ := _open_edges(selected):
        raise OperatorInputError(
            f"optimizer {name!r} names a roster whose edges do not close: " + "; ".join(open_),
            code="optimizer_roster_open",
        )
    _refuse_unknown_main(selected)
    _refuse_undeclarable_levers(selected)
    _refuse_stated_omittables(selected)
    _refuse_layout_out_of_schema_order(selected)
    _refuse_unnamed_arms(selected)
    _refuse_unheld_steers(selected)
    _refuse_unknown_slots(selected)
    _refuse_couplings(selected)
    if refused := selected.pool_refusals(mint=None):
        raise ValueError("; ".join(refused))
    return selected


_WALKS = (*PHASE_PIPELINES, DEFAULT_PIPELINE)


def _fires(member: NodeMember) -> frozenset[type[NodeMember]]:
    """The members a controller runs, whose reads and writes are its walk's; any other member fires none."""
    fires = cast("Controller", member).fires if member.kind is NodeKind.CONTROLLER else frozenset()
    return cast("frozenset[type[NodeMember]]", fires)


def _edges_of(member: NodeMember) -> frozenset[type]:
    """The members it reaches: those it consults or steers, and a controller's those it fires."""
    steers = member.steers.keys() if isinstance(member, LlmNode) else ()
    return member.consults | _fires(member) | frozenset(steers)


def _reach(
    schema: PipelineSchema, members: Mapping[str, NodeMember], walks: Mapping[str, Sequence[str]]
) -> dict[str, set[str]]:
    """Each member one of *walks* reaches, in declared order, by the walks reaching it: those listing it,
    and those of every member whose edges reach it."""
    declared = [n.name for n in schema.declared_nodes if n.name in members]
    reach: dict[str, set[str]] = {}
    for walk in _WALKS:
        for n in walks.get(walk, ()):
            if n in members:
                reach.setdefault(n, set()).add(walk)
    frontier = list(reach)
    while frontier:
        node = frontier.pop()
        for edge in _edges_of(members[node]):
            for n in declared:
                if isinstance(members[n], edge) and not reach.setdefault(n, set()) >= reach[node]:
                    reach[n] |= reach[node]
                    frontier.append(n)
    return {n: reach[n] for n in declared if n in reach}


def fired_on(selected: ManifestSelection) -> dict[str, list[str]]:
    """Each member no walk lists, by the walks whose members fire it: its `PipelineNode.fired_on`
    where this graph is declared as another's pipeline."""
    schema = selected.schema
    listed = {n for walk in _WALKS for n in schema.pipelines.get(walk, ())}
    reach = _reach(schema, selected.node_members, schema.pipelines)
    return {n: sorted(walks) for n, walks in reach.items() if n not in listed}


def _walk(selected: ManifestSelection) -> tuple[NodeMember, ...]:
    """Every member in the order the first rounds walk it, then those only a member walking there reaches."""
    plan = selected.plan
    walked = (*plan.initializers, *plan.first_walk)
    named = [m.name for m in walked]
    reach = _reach(selected.schema, selected.node_members, {DEFAULT_PIPELINE: named})
    return (*walked, *(selected.member(n) for n in reach if n not in named))


def _open_edges(selected: ManifestSelection) -> list[str]:
    members = {node: selected.member(node) for node in selected.member_nodes}
    open_ = [
        f"{n!r} is declared and neither walked nor reached by a walked member"
        for n in (d.name for d in selected.schema.declared_nodes)
        if n in selected.node_members and n not in members
    ]
    for kind in (*selected.slices, *selected.outputs):
        writers = sorted(n for n, m in members.items() if kind in m.writes)
        if not writers or (len(writers) > 1 and kind.writers == "one"):
            readers = sorted(n for n, m in members.items() if kind in m.reads)
            open_.append(f"{kind.kind!r} is written by {writers or 'no member'} (read by {readers})")
    for node, member in members.items():
        for edge in _edges_of(member):
            held = sorted(n for n, m in selected.node_members.items() if isinstance(m, edge))
            if len(held) != 1:
                open_.append(f"{node!r} addresses {edge.__name__} by class, which the roster holds as {held}")
    if open_:
        return open_
    # One closure: a part that holds no value until written is written earlier in the walk than
    # any member reading or drawing it, unless that member writes it itself.
    written: set[type[StatePart]] = set()
    gate = selected.plan.gate
    for member in _walk(selected):
        early = sorted(
            kind.kind
            for kind in {*member.reads, *selected.draws(member)}
            if kind.written_first() and kind not in written and kind not in member.writes
        )
        if early:
            open_.append(
                f"{member.name!r} reads {early} before any member writes it"
                + (f" under `arm_gate: {gate}`" if gate == "author" else "")
            )
        written |= member.writes
    for walk in selected.plan.round_walks.values():
        if not selected.walk_arms(walk):
            open_.append(f"{[p.name for p in walk]} add no arm: no member answers a round's arms")
        if editors := [p.name for p in walk if p.proposes == "edits" and p.arms(selected)]:
            open_.append(f"{editors} edit the arms they are handed and count arms of their own")
    return open_


def bench_choice(root: Root, optimizer: str) -> OptimizationConfig:
    """*optimizer* as a campaign editing none of it selects it, on `defaults.yaml`'s optimization block."""
    defaults = campaign_defaults(root)["optimization"]
    return OptimizationConfig.model_validate({**defaults, "optimizer": optimizer, "nodes": {}})


def select_optimizer(
    choice: OptimizationConfig, root: Root, *, author: InputAuthor = InputAuthor.OPERATOR
) -> ManifestSelection:
    """The ONE selection, off *root*'s manifests: the roster must close as ``arm_gate`` walks it,
    under ``author`` the seat the whole proposer side (`_openers_read`). It reads no budget. A refusal
    is *author*'s, who laid the overlay's last layer, and states the member's words."""
    try:
        return _chosen(choice, root)
    except ValueError as exc:
        why = validation_reason(exc, shown=3) if isinstance(exc, ValidationError) else str(exc)
        said = f"optimization.nodes refused by optimizer {choice.optimizer!r}: {why}"
        raise REFUSED_BY[author](said, code="optimizer_overlay", details={"refused": why}) from exc


def _chosen(choice: OptimizationConfig, root: Root) -> ManifestSelection:
    name = choice.optimizer
    overlay = json.dumps({n: dict(o.config) for n, o in choice.nodes.items()}, sort_keys=True)
    unfloored = _select(root, name, _stamps(root, name), choice.call_target, overlay, choice.arm_gate)
    # The catalogue is read here, outside the cache, and what it floors is handed in.
    floors = _effort_floors(root.home, unfloored.schema)
    selected = (
        _select(root, name, _stamps(root, name), choice.call_target, overlay, choice.arm_gate, floors)
        if floors
        else unfloored
    )
    clamp = choice.determinism
    _refuse_stated_range_breaches(root.home, selected.schema, None if clamp is None else clamp.temperature)
    return selected


def _refuse_stated_range_breaches(home: Path, schema: PipelineSchema, clamped_temperature: float | None) -> None:
    """Each llm node's sent call (`bench/llm_call.py::_merged_config` lays the clamp's temperature
    last) against the ranges its model's catalogue row states: a key the node laid out of range is
    its overlay's author's, the clamp's the operator's whichever selection finds it."""
    clamped = {} if clamped_temperature is None else {"temperature": clamped_temperature}
    laid_out: list[str] = []
    for node in schema.declared_llm_nodes:
        model, sent = str(node.current_config.model), node.current_config.laid_keys() | clamped
        for key, stated in stated_range_breaches(home, model, sent).items():
            why = (
                f"{node.name}: {key} {sent[key]} lies outside {stated.low}..{stated.high}, which model {model!r} states"
            )
            if key in clamped:
                raise OperatorInputError(
                    f"the determinism clamp's {why}", code="optimizer_overlay", details={"refused": why}
                )
            laid_out.append(why)
    if laid_out:
        raise ValueError("; ".join(laid_out))


def steered_selection(base: ManifestSelection, choice: OptimizationConfig, steer: Steer) -> ManifestSelection:
    """*base*, *choice*'s selection, *steer* laid last as each target bounds it: a round's, selected
    through the typed door as the optimizer's, so a steer its selection refuses stops the run
    `optimizer_output_refused`."""
    stated = _llm_members(base.node_members)
    bounded = {n: stated[n].bounded_steer(base.knobs(n), o.config) for n, o in steer.nodes.items()}
    laid = lay_nodes({n: o.config for n, o in choice.nodes.items()}, bounded)
    nodes = {n: ManifestNodeOverlay(config=config) for n, config in laid.items()}
    return select_optimizer(choice.model_copy(update={"nodes": nodes}), base.root, author=InputAuthor.OPTIMIZER)


def _files_hash(roots: Iterable[Path]) -> str:
    """Code less its prose (`normalized_module`), any other file as it stands; read live."""
    return stable_hash(
        {
            path.relative_to(root.parent).as_posix(): (normalized_module(text) if path.suffix == ".py" else text)
            for root in sorted(roots)
            for path in sorted(root.rglob("*"))
            if path.is_file() and path.suffix not in (".pyc", ".md") and (text := path.read_text(encoding="utf-8"))
        }
    )


def behaviour_key(name: str, members: Sequence[NodeMember], manifests: Sequence[Path]) -> str:
    """L4 identity (architecture §0.5): a built-in's fingerprint on the offline world, so
    renaming a top-level binding, a local or a module re-keys nothing; an edit to a line it never ran, or to a
    definition such a line reads, does. A manifest outside the package has no trace, so it keys by all
    it can run: its plugin members' top packages and its manifest directories as they stand, and the package code their
    imports and this module's reach (the run every optimizer takes), so an edit to code a plugin can reach re-keys it
    and an edit to a built-in it never imports never does. A built-in missing from `BEHAVIOUR_KEYS_FILE` raises: a stale
    key is a refused commit, never a second identity."""
    keys = BehaviourKeys.held()
    if not all(directory.is_relative_to(PACKAGE_ROOT) for directory in manifests):
        tops = {Path(str(sys.modules[type(m).__module__.split(".")[0]].__file__)).parent for m in members}
        roots = {*(top for top in tops if not top.is_relative_to(PACKAGE_ROOT)), *manifests}
        plugin_files = (p for r in roots if not r.is_relative_to(PACKAGE_ROOT) for p in r.rglob("*.py"))
        reached = {__name__, *(type(m).__module__ for m in members)}
        reached.update(n for path in plugin_files for n in package_imports(path))
        return stable_hash({"code": _files_hash(roots), "engine": import_closure(reached)})
    if name not in keys.fingerprints:
        raise LookupError(
            f"{BEHAVIOUR_KEYS_FILE.name} holds no {name!r}: give it any fingerprint there, and "
            "`scripts/offline_run.py` regenerates its own"
        )
    return stable_hash({"fingerprint": keys.fingerprints[name]})


@functools.lru_cache(maxsize=2)
def _checkin_at(path: Path, _sig: Signature | None) -> CheckinPipelineManifest:
    return CHECKIN_MANIFEST.validate_python(read_yaml(path))


def _checkin_file(root: Root) -> Path:
    return root.shadow(Path("checkin") / "pipeline.yaml", checkin_assets_root() / "pipeline.yaml")


def checkin_manifest(root: Root) -> CheckinPipelineManifest:
    path = _checkin_file(root)
    return _checkin_at(path, file_sig(path))


def checkin_template(root: Root) -> OptimizerPromptTemplate:
    """No panel is filled into the check-in, so any other ``{{slot}}`` reaches the model literally."""
    checkin = checkin_manifest(root)
    template = running_prompt(CHECKIN_NODE, checkin.config, checkin)
    if unknown := template.unknown_slots({"consultation_instruction"}):
        raise FileUnreadableError(
            FileKind.OPTIMIZER_PROMPT, path=str(_checkin_file(root)), reason=unknown_slots_said(CHECKIN_NODE, unknown)
        )
    return template


def resolved_overrides(
    inner: ManifestSelection, edits: Mapping[str, Mapping[str, Any]], *, author: InputAuthor
) -> dict[str, dict[str, Any]]:
    """The identity `inner_campaign_id` hashes, each node's edit as *inner* resolves it: a knob as laid, a key its
    member renders as that member resolves it, dropped at its floor, so declarations rendering ONE prompt hash
    alike. A member's raise, whatever its type, is *author*'s refusal."""
    nodes: dict[str, dict[str, Any]] = {}
    for node, raw in edits.items():
        member = inner.node_members.get(node)
        held = {} if member is None else member.lever_schemas
        try:
            levers = {} if member is None else member.resolved_levers(raw)
        except Exception as exc:
            refused = {"refused": f"{type(exc).__name__}: {exc}"}
            raise REFUSED_BY[author](
                f"{node}: {refused['refused']}", code="optimizer_overlay", details=refused
            ) from exc
        resolved = {k: v for k, v in raw.items() if k not in held} | levers
        if resolved:
            nodes[node] = resolved
    return nodes


def base_optimizer_template(inner: ManifestSelection, name: str) -> OptimizerPromptTemplate:
    """L4-override-free: the bench's check-in where it declares *name*, else *inner*'s under its overlay's edits."""
    if name == CHECKIN_NODE:
        checkin = checkin_manifest(inner.root)
        return running_prompt(name, checkin.config, checkin)
    return running_prompt(name, inner.node_config(name), inner.manifest)

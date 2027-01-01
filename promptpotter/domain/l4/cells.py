"""What an L4 cell runs, in the outer's terms: each cell's optimizer as its chain, its levers and its
measurement plan, never the application's selection of it."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from typing import Any

from pydantic import Field, JsonValue, ValidationError, model_validator

from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.l4.proxies import INNER_RESULT_KEY
from promptpotter.domain.optimizer_template import (
    INJECTED_FIELD,
    PROMPT_FIELDS,
    TEMPLATE_TOKEN_RE,
    OptimizerPromptTemplate,
)
from promptpotter.domain.pipeline_schema import DEFAULT_PIPELINE, NodeKind, NodeRole, PipelineNode
from promptpotter.domain.strict_model import FrozenModel, StrictModel, filed_dump
from promptpotter.shared.hashing import stable_hash


class Seat(FrozenModel):
    """One fresh inner campaign, declared off its panel. ``id`` labels it in its panel and keys
    nothing a row files; omitted overrides inherit the panel's benchmark and model."""

    id: str = Field(min_length=1)
    # Graded, never elected on: where the cell sits this campaign, not what it measures.
    held_out: bool = False
    run_seed: int = Field(default=0, ge=0)
    inner_dataset: str | None = None
    inner_model: str | None = None
    inner_provider: str | None = None
    # A model whose price is one host's cache is another instrument on the next host.
    inner_route_order: list[str] | None = None
    # The prompt its run begins at, field by prompt node, in place of its dataset's own `origin.yaml`.
    start: dict[str, dict[str, str]] | None = Field(default=None, min_length=1)
    # The run that wrote `start`, by its campaign's or its candidate's address, and the ids of the rows of the seat's
    # dataset its writers read, which the panel's resolve reads off it (`tasks.py::ResolvedInnerPanel.read`): a prompt
    # scores too high on them, so the seat asks none.
    came_from: str | None = None
    read: list[int] | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def _a_start_says_what_its_writers_read(self) -> Seat:
        if (self.start is None) is not (self.came_from is None and self.read is None):
            raise ValueError(
                f"seat {self.id!r}: a `start:` stands with `came_from:`, the run that wrote it, or `read:`, the ids of "
                "the questions its writers read, and neither stands without it"
            )
        return self

    def pin(self) -> dict[str, JsonValue]:
        """What the cell IS, never its seat or its label; its depth is the instrument's
        (`l4/cells.py::cell_key`): a default is one key spelled or not."""
        held = filed_dump(self, exclude_defaults=True, exclude={"id", "held_out", "came_from", "read"})
        return held if self.read is None else held | {"read": stable_hash(sorted(self.read))}


_INSTRUMENT = "instrument"


class PinnedCell(FrozenModel):
    """A declared cell with what measures it, digested where its panel resolves
    (`inner/spawn.py`): in the pin, so its key moves with its own instrument alone."""

    cell: Seat
    instrument: str = Field(min_length=1)

    def pin(self) -> dict[str, JsonValue]:
        return self.cell.pin() | {_INSTRUMENT: self.instrument}

    @classmethod
    def from_pin(cls, pin: Mapping[str, JsonValue], seats: Iterable[Seat]) -> PinnedCell:
        """The seat of *seats* the pin names by what it IS; RAISES where none is it."""
        declared = {k: v for k, v in pin.items() if k != _INSTRUMENT}
        instrument = pin.get(_INSTRUMENT)
        seat = next((s for s in seats if s.pin() == declared), None)
        if seat is None or not isinstance(instrument, str):
            raise ValueError(f"no seat of this panel is the cell {declared!r}")
        return cls(cell=seat, instrument=instrument)


def cell_key(root_cycle_id: str, rounds: int, treatment: str, parts: Mapping[str, str]) -> str:
    """The ONE cell key: the root cycle id its seat's origin mints under `Optimize` (its origin
    hash and measured address, so whatever its session loads), its depth (*rounds*, a budget the
    root id addresses not, yet a deeper cell is another measurand), the treatment digest it mints
    and each part its inner knob names by its closure id (*parts*, `compiler.py::knob_part_ids`: a
    cell's answer is its inner run's outcome, graded once and never re-graded at a read). What
    reads it keys the outer identity alone (`spawn.py::_identity_config`)."""
    return stable_hash([root_cycle_id, rounds, treatment, dict(sorted(parts.items()))])


_OUTER_KINDS = frozenset({NodeKind.LLM, NodeKind.GATEWAY})
# In a node's `CellOptimizer.levers`: each lever its row declares, at the value the cell runs.
DECLARED = "declared"


@dataclass(frozen=True)
class CellOptimizer:
    """A cell's optimizer as the outer reads it: its graph, each node's lever, its measurement
    plan and each llm node's base prompt (check-in first, overlay edits laid)."""

    name: str
    declared: tuple[PipelineNode, ...]
    pipelines: Mapping[str, Sequence[str]]
    # What an arm's edit to each node lands on, two cells' to agree on (`InnerCells.owners`): of its knobs, the declared.
    levers: Mapping[str, Mapping[str, Any]]
    # What each row declares the outer may write beyond its prompt, by wire schema (`ManifestSelection.lever_schemas`).
    lever_schemas: Mapping[str, Mapping[str, dict[str, Any]]]
    # Each member's knobs as the cell runs them.
    knobs: Mapping[str, StrictModel]
    # Each escalation the controller fires, by the walks it fires on.
    fired_on: Mapping[str, Sequence[str]]
    # The gateway its measurement plan nests the cell's dataset under.
    measurement: str
    templates: Mapping[str, OptimizerPromptTemplate]

    @cached_property
    def chain(self) -> list[str]:
        kinds = {node.name: node.kind for node in self.declared}
        return [n for n in self.pipelines[DEFAULT_PIPELINE] if kinds.get(n) in _OUTER_KINDS]

    def starts_at(self, node: str, key: str, value: object) -> bool:
        """Whether the cell runs *value* at *node*'s *key* unedited: a knob compared as its model validates it."""
        if node in self.templates and key in PROMPT_FIELDS:
            return bool(value == getattr(self.templates[node], key))
        if (knobs := self.knobs.get(node)) is not None and key in type(knobs).model_fields:
            try:
                return bool(type(knobs).model_validate(knobs.model_dump() | {key: value}) == knobs)
            except ValidationError:
                return False
        declared = self.levers[node][DECLARED]
        return bool(key in declared and value == declared[key])

    @property
    def terminal(self) -> str:
        """The chain's last llm node; only config-less measurement nodes follow, so only a FULL match replays a row."""
        kinds = {node.name: node.kind for node in self.declared}
        return [n for n in self.chain if kinds[n] is NodeKind.LLM][-1]


@dataclass(frozen=True)
class InnerCell:
    # The dataset's own block with the panel's `inner_campaign` laid over it.
    campaign: CampaignConfig
    optimizer: CellOptimizer


@dataclass(frozen=True)
class InnerCells:
    """Each cell runs its own optimizer; the outer graph is the union of their nodes, in panel order,
    so a cell added to the panel appends nodes and moves no banked cell's chain."""

    # As declared, in panel order.
    cells: tuple[Seat, ...]
    by_dataset: Mapping[str, InnerCell]
    # By seat id: the dataset its inner campaign measures.
    datasets: Mapping[str, str]
    # Read once per resolve, into the outer identity alone (`spawn.py::_identity_config`).
    estimator: str

    def dataset(self, cell: Seat) -> str:
        return self.datasets[cell.id]

    def held(self, cell: Seat) -> InnerCell:
        return self.by_dataset[self.dataset(cell)]

    @property
    def optimizers(self) -> list[CellOptimizer]:
        """One per manifest, in panel order: a manifest's graph is its name's."""
        seen: dict[str, CellOptimizer] = {}
        for cell in self.cells:
            inner = self.held(cell).optimizer
            seen.setdefault(inner.name, inner)
        return list(seen.values())

    @cached_property
    def owners(self) -> Mapping[str, CellOptimizer]:
        """The manifest each outer node is a lever of, over EVERY cell. RAISES where two cells run one
        node differently, overlay included: an arm's edit to it would mean a different prompt in each."""
        held: dict[str, CellOptimizer] = {}
        for cell in self.cells:
            inner = self.held(cell).optimizer
            for node in inner.declared:
                first = held.setdefault(node.name, inner)
                if inner.levers[node.name] != first.levers[node.name]:
                    raise ValueError(
                        f"cell {cell.id!r} runs node {node.name!r} of {inner.name!r} unlike an "
                        f"earlier cell's {first.name!r}: one outer node is one lever, so align "
                        "their campaign overlays or split the panel"
                    )
        return held

    def template(self, name: str) -> OptimizerPromptTemplate | None:
        """*name*'s base prompt in the manifest whose lever it is; ``None`` where no cell runs it."""
        owner = self.owners.get(name)
        return None if owner is None else owner.templates.get(name)

    @property
    def chain(self) -> list[str]:
        return list(dict.fromkeys(n for inner in self.optimizers for n in inner.chain))

    def terminal(self, cell: Seat) -> str:
        return self.held(cell).optimizer.terminal

    def own(self, cell: Seat, arm: Mapping[str, Any]) -> dict[str, Any]:
        """The arm's edit on the nodes this cell's optimizer runs (another manifest's node is not its
        lever), less each value the cell already runs: the origin's start is no edit."""
        inner = self.held(cell).optimizer
        nodes = {node.name for node in inner.declared}
        edits = {
            node: {key: value for key, value in config.items() if not inner.starts_at(node, key, value)}
            for node, config in arm.items()
            if node in nodes
        }
        return {node: config for node, config in edits.items() if config}

    def pipeline(self) -> dict[str, Any]:
        """RAISES where two manifests declare one node differently (``owners``)."""
        observed = [{"pipeline_key": INNER_RESULT_KEY}]
        terminals = {inner.terminal for inner in self.optimizers}
        owners = self.owners
        nests: dict[str, list[str]] = {}
        for name, cell in sorted(self.by_dataset.items()):
            nests.setdefault(cell.optimizer.measurement, []).append(name)
        nodes: dict[str, dict[str, Any]] = {}
        # Off every walk, where they move no outer row's address, and declared first, so the scored node stays an llm's.
        members: dict[str, dict[str, Any]] = {}
        walks: dict[str, list[str]] = {}
        fired: dict[str, list[str]] = {}
        for inner in self.optimizers:
            fired |= {n: list(on) for n, on in inner.fired_on.items() if owners[n] is inner}
            for node in inner.declared:
                if owners[node.name] is not inner:
                    continue
                levers = dict(inner.lever_schemas[node.name])
                if node.kind is NodeKind.GATEWAY:
                    declared: dict[str, Any] = {
                        "type": node.kind.value,
                        "config": {},
                        "nested_datasets": nests.get(node.name, []),
                    }
                elif node.kind is NodeKind.LLM:
                    terminal = node.name in terminals
                    # The inner node's own prompt fields, less the one carrying its injection slots.
                    fields = [f for f in node.prompt_fields if f != INJECTED_FIELD]
                    start = {f: text for f, text in inner.templates[node.name].prompt_fields().items() if f in fields}
                    declared = {
                        "type": node.kind.value,
                        "node_role": NodeRole.RANKER.value if terminal else "",
                        "config": {},
                        "prompt_info": {
                            "fields": fields,
                            "template_variables": sorted(
                                {v for text in start.values() for v in TEMPLATE_TOKEN_RE.findall(text)}
                            ),
                            "field_wise": True,
                            "start": start,
                        },
                        "optimizer": {
                            "param_keys": list(levers),
                            "param_schemas": levers,
                            "observation_name": node.name,
                            "observation_mappings": observed if terminal else [],
                        },
                    }
                else:
                    if levers:
                        optimizer = {"param_keys": list(levers), "param_schemas": levers}
                        members[node.name] = {"type": str(node.kind), "config": {}, "optimizer": optimizer}
                        fired.setdefault(node.name, [w for w, steps in inner.pipelines.items() if node.name in steps])
                    continue
                nodes[node.name] = declared
            for name, steps in inner.pipelines.items():
                walk = walks.setdefault(name, [])
                walk += [n for n in steps if n in nodes and n not in walk]
        kept = {k: v for k, v in walks.items() if v}
        served = members | nodes
        # An escalation no walk lists runs only as its controller fires it: the outer runs it so.
        for name, on in fired.items():
            if name in served and (on := [w for w in on if w in kept]):
                served[name]["fired_on"] = on
        return {"nodes": served, "pipelines": kept}

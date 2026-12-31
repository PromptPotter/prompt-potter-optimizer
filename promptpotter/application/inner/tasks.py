"""An outer dataset's ``panel``: its typed cells, and a cell's entry under its spawn."""

import itertools
import re
from collections.abc import Mapping, Sequence
from typing import Annotated, Any

from pydantic import Field, PrivateAttr, model_validator

from promptpotter.application.datasets.authored import RunnableDefinition, dataset_campaign_block, runnable_definition
from promptpotter.application.optimizer_contract import BehaviourKeys
from promptpotter.application.optimizer_manifest import (
    ManifestSelection,
    base_optimizer_template,
    fired_on,
    select_optimizer,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.l4.cells import DECLARED, CellOptimizer, InnerCell, InnerCells, PinnedCell, Seat
from promptpotter.domain.layer_fold import LaidAs, Layer
from promptpotter.domain.paired_reading import MeasuredPass
from promptpotter.domain.pipeline_params import CALL_CONFIG_KEYS
from promptpotter.domain.pipeline_schema import ManifestNodeOverlay, NodeKind, PipelineNode, closing
from promptpotter.domain.run_handles import Spawner
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.infrastructure.backend import CELL
from promptpotter.infrastructure.ledger import bound_ledger
from promptpotter.infrastructure.llm.spend_book import require_spend_book
from promptpotter.infrastructure.llm.telemetry import filed_kind
from promptpotter.infrastructure.run_scope import rescope, run_scope
from promptpotter.infrastructure.store.archive_queries import ArmOf, CampaignWalks
from promptpotter.infrastructure.store.campaign_store import CampaignStore
from promptpotter.infrastructure.store.dataset_access import resolve_dataset
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CellUnscoreableError, DatasetAccessError, OperatorInputError


def panel_cell(sample: Sample, seats: Sequence[Seat]) -> PinnedCell:
    """The seat of *seats* the row's pin IS, whatever it is labelled this campaign."""
    try:
        return PinnedCell.from_pin(sample.source_pin or {}, seats)
    except ValueError as exc:
        raise CellUnscoreableError(f"{sample.query!r} is no cell of an inner panel: {exc}", spent={}) from exc


def _level_slug(value: object) -> str:
    """A generated seat's id, byte-stable across runs."""
    return re.sub(r"[^A-Za-z0-9]+", "-", str(value)).strip("-") or "none"


class InnerTasks(FrozenModel):
    """A panel of seats, each a fresh inner campaign run as an inner hop of the arm's cell."""

    inner_benchmark: str = Field(min_length=1)
    # A `campaign:` partial laid over each seat dataset's own block: one geometry per panel. Nodes
    # are an optimizer's, so they ride `inner_nodes`, by the optimizer each seat runs.
    inner_campaign: Annotated[dict[str, Any], LaidAs(CampaignConfig)]
    inner_nodes: dict[str, dict[str, ManifestNodeOverlay]] = Field(default_factory=dict)
    tasks: list[Seat] = Field(min_length=1)

    @model_validator(mode="before")
    @classmethod
    def _expand_axes(cls, data: object) -> object:
        """Only a BALANCED factorial makes a marginal readable: two hand-listed axes can cut one partition."""
        if not isinstance(data, dict) or "axes" not in data:
            return data
        raw = dict(data)
        axes = raw.pop("axes")
        if raw.get("tasks"):
            raise ValueError("a panel declares `axes:` or `tasks:`, never both")
        if not isinstance(axes, dict) or not axes:
            raise ValueError("`axes:` must be a non-empty mapping of cell field → list of levels")
        # A route order belongs to ONE model, so it is declared on the cell and never crossed; a
        # held-out seat is a role in the panel, which a factorial has no level for.
        griddable = set(Seat.model_fields) - {"id", "inner_route_order", "held_out"}
        for key, levels in axes.items():
            if key not in griddable:
                raise ValueError(f"`axes.{key}` is no griddable cell field: one of {', '.join(sorted(griddable))}")
            if not isinstance(levels, list) or not levels:
                raise ValueError(f"`axes.{key}` must be a non-empty list of levels")
            if len({_level_slug(v) for v in levels}) != len(levels):
                raise ValueError(f"`axes.{key}` repeats a level: two spellings of one value are one cell")
        keys = list(axes)
        raw["tasks"] = [
            {"id": "__".join(_level_slug(v) for v in combo), **dict(zip(keys, combo, strict=True))}
            for combo in itertools.product(*(axes[k] for k in keys))
        ]
        return raw

    def dataset_for(self, cell: Seat) -> str:
        return cell.inner_dataset or self.inner_benchmark

    def query_of(self, cell: Seat) -> str:
        """The cell's row as the outer reads it, spelled off what it IS (the fields that tell two
        cells apart, `_cells_are_distinct`'s), so renaming its seat moves no `Sample.key`."""
        route = "+".join(cell.inner_route_order or ())
        parts = (cell.inner_model, cell.inner_provider, route)
        return "/".join([self.dataset_for(cell), f"seed-{cell.run_seed}", *(p for p in parts if p)])

    @property
    def datasets(self) -> frozenset[str]:
        return frozenset(self.dataset_for(cell) for cell in self.tasks)

    def resolve_cells(self, stores: Stores) -> tuple[InnerCells, dict[str, RunnableDefinition]]:
        """Each cell runs its own optimizer: the treatment is the cell's."""
        if named := sorted({"evaluator", "graded_parts", "keys"} & self.inner_campaign.keys()):
            raise OperatorInputError(
                f"the panel's `inner_campaign` names `{'`, `'.join(named)}`: a seat is graded by its own dataset's, "
                "declared in that dataset's `campaign:` block, and paid on this campaign's `keys`",
                code="pipeline_config_invalid",
            )
        by_dataset: dict[str, InnerCell] = {}
        definitions: dict[str, RunnableDefinition] = {}
        for name in sorted(self.datasets):
            try:
                resolved = resolve_dataset(stores.dataset_roots, name)
            except DatasetAccessError as missing:
                seats = ", ".join(cell.id for cell in self.tasks if self.dataset_for(cell) == name)
                raise OperatorInputError(
                    f"seat(s) {seats} measure {name!r}, which no tier this account reads holds",
                    code="pipeline_config_invalid",
                ) from missing
            dataset = definitions[name] = runnable_definition(resolved)
            if dataset.owner.self_optimization:
                # Its seat keys would be built at this panel's own init, and no inner run spawns one.
                raise OperatorInputError(
                    f"{name!r} is an outer dataset: name an inner_benchmark on another backend",
                    code="pipeline_config_invalid",
                )
            laid = self._laid(CampaignConfig.model_validate(dataset_campaign_block(dataset)), stores.root)
            selected = select_optimizer(laid.optimization, stores.root)
            if (refused := _unreadable_geometry(laid)) is not None:
                raise OperatorInputError(
                    f"the panel's `inner_campaign` over {name!r} {refused}", code="pipeline_config_invalid"
                )
            by_dataset[name] = InnerCell(laid, cell_optimizer(selected))
        datasets = {seat.id: self.dataset_for(seat) for seat in self.tasks}
        estimator = BehaviourKeys.held().estimator
        return InnerCells(tuple(self.tasks), by_dataset, datasets, estimator), definitions

    def _laid(self, own: CampaignConfig, root: Root) -> CampaignConfig:
        """*own*, its grader its dataset's, under the panel's one geometry, then its optimizer's `inner_nodes`
        over its nodes, the seat's controllers cleared: one ladder across a panel."""
        laid = own.overlaid(
            Layer("panel", self.inner_campaign),
            # Last: an instrument cannot ask a human anything, so its cycle selects under no gate.
            Layer("seat", {"optimization": {"arm_gate": "off"}}),
        )
        selected = select_optimizer(laid.optimization, root)
        declared = selected.schema.declared_nodes
        ladders = {node.name: None for node in declared if node.kind is NodeKind.CONTROLLER}
        own_nodes = self.inner_nodes.get(selected.name, {}).items()
        nodes = {n: o.model_dump(mode="json", exclude_unset=True) for n, o in own_nodes}
        return laid.overlaid(
            Layer("seat", {"optimization": {"nodes": ladders}}), Layer("panel", {"optimization": {"nodes": nodes}})
        )

    @model_validator(mode="after")
    def _nodes_ride_their_optimizer(self) -> InnerTasks:
        if "nodes" in self.inner_campaign.get("optimization", {}):
            raise ValueError("`inner_campaign.optimization.nodes` is one optimizer's: use `inner_nodes`")
        return self

    @model_validator(mode="after")
    def _cells_are_distinct(self) -> InnerTasks:
        """`inner_campaign_id` is content-addressed: a twin resumes the first's campaign or trips the one-producer guard."""
        seen_ids: set[str] = set()
        for cell in self.tasks:
            if cell.id in seen_ids:
                raise ValueError(f"duplicate task id {cell.id!r}")
            seen_ids.add(cell.id)
        seen_specs: dict[tuple[object, ...], str] = {}
        for task in self.tasks:
            key = (
                self.dataset_for(task),
                task.run_seed,
                task.inner_model,
                task.inner_provider,
                tuple(task.inner_route_order or ()),
            )
            if (twin := seen_specs.get(key)) is not None:
                raise ValueError(f"tasks {twin!r} and {task.id!r} are one inner campaign: give one another seed")
            seen_specs[key] = task.id
        return self


class ResolvedInnerPanel(FrozenModel):
    """The panel with its cells resolved (`read`); each cell's key is laid where the bank is built
    (`spawn.py::panel_rows`)."""

    inner_panel: InnerTasks
    _resolved: tuple[InnerCells, dict[str, RunnableDefinition]] | None = PrivateAttr(None)
    # By seat id, the rows its plan's search split holds, ``None`` where it sets some aside for its writer: such a run
    # ends before it would read a row again (`round.py::rounds_end`). Laid as the bank is built, before any arm is.
    _search_rows: dict[str, int | None] = PrivateAttr(default_factory=dict)
    # What its seats' plans send on (`PipelineRead.inner_places`), laid with them.
    _inner_places: dict[tuple[str, str], None] = PrivateAttr(default_factory=dict)

    @property
    def search_rows(self) -> dict[str, int | None]:
        return self._search_rows

    @property
    def inner_places(self) -> dict[tuple[str, str], None]:
        return self._inner_places

    @classmethod
    def read(cls, stores: Stores, panel: Mapping[str, Any]) -> ResolvedInnerPanel:
        parsed = InnerTasks.model_validate(panel)
        read = cls(inner_panel=parsed)
        read._resolved = parsed.resolve_cells(stores)
        return read

    def resolved(self, stores: Stores) -> tuple[InnerCells, dict[str, RunnableDefinition]]:
        """Resolved once per read; a standing roster read back (`Connector.pinned`, at a relaunch's
        compare) resolves on its first ask."""
        if self._resolved is None:
            self._resolved = self.inner_panel.resolve_cells(stores)
        return self._resolved

    def measured_values(self, stores: Stores) -> dict[str, Any]:
        """What this panel measures, each value resolved: each seat whole with the dataset it measures,
        and per seat dataset its laid campaign less its nodes, its optimizer's prompt hashes and what
        its treatment hashes (`ManifestSelection.manifest_values`). Two panels that differ only in a
        key stated at the value every seat resolves to answer alike, so neither is a moved panel."""
        cells, _ = self.resolved(stores)
        datasets: dict[str, Any] = {}
        for name, cell in cells.by_dataset.items():
            selected = select_optimizer(cell.campaign.optimization, stores.root)
            datasets[name] = [
                cell.campaign.model_dump(mode="json", exclude={"optimization": {"nodes"}}),
                selected.prompt_hashes(),
                selected.manifest_values(),
            ]
        seats = [[seat.model_dump(mode="json"), cells.dataset(seat)] for seat in cells.cells]
        return {"seats": seats, "datasets": datasets}

    def samples(self, keys: Mapping[str, str]) -> list[dict[str, Any]]:
        """*keys* by seat id (`cell_key`). ``held_out`` stays out of the pin: the seat is where the
        cell sits this campaign, not what it measures."""
        return [
            {
                "query": self.inner_panel.query_of(t),
                "ground_truth": None,
                "source_pin": PinnedCell(cell=t, instrument=keys[t.id]).pin(),
                "held_out": t.held_out or None,
                "measured_dataset": self.inner_panel.dataset_for(t),
            }
            for t in self.inner_panel.tasks
        ]


def _unreadable_geometry(laid: CampaignConfig) -> str | None:
    if not (rounds := laid.optimization.budget.rounds):
        return f"lays `optimization.budget.rounds: {rounds}`: a seat searches a bounded round or more"
    if not laid.dataset_split.bench:
        return "lays no `dataset_split.bench`: its lift is read on held-out rows alone"
    if laid.bench_trigger == "manual":
        return "lays `bench_trigger: manual`, which reads no held-out row"
    return None


def overrun_split(laid: CampaignConfig, selected: ManifestSelection, search: int | None) -> str | None:
    """A seat whose origin and rounds draw past its *search*-row split re-reads rows its line was selected
    on, which a draw reading unseen rows first promises it never does. Asked of the seat's plan, off the
    cut it made (`spawn.py::panel_rows`), and of each arm laid on it (`spawn.py::_seat_campaign`)."""
    rounds = laid.optimization.budget.rounds
    if not selected.sampler.reads_unseen or rounds is None or search is None:
        return None
    cells = selected.round_cells_asked(search)
    if (draws := laid.sp_budget_origin + rounds * cells) <= search:
        return None
    return (
        f"draws {laid.sp_budget_origin} + {rounds} x {cells} = {draws} rows past its {search}-row search split: "
        "a round would read rows its line was selected on"
    )


def cell_optimizer(inner: ManifestSelection) -> CellOptimizer:
    llm = [n.name for n in inner.schema.declared_llm_nodes]
    return CellOptimizer(
        name=inner.name,
        declared=tuple(inner.schema.declared_nodes),
        pipelines={name: list(steps) for name, steps in inner.schema.pipelines.items()},
        levers={node.name: _lever(inner, node) for node in inner.schema.declared_nodes},
        lever_schemas={node.name: inner.lever_schemas(node.name) for node in inner.schema.declared_nodes},
        knobs=inner.node_knobs,
        fired_on=fired_on(inner),
        measurement=inner.plan.measurement,
        templates={name: base_optimizer_template(inner, name) for name in llm},
    )


def _lever(inner: ManifestSelection, node: PipelineNode) -> dict[str, Any]:
    """*node*'s row as resolved, less what no run reads of it, with each lever it declares at its value, beside a
    controller's ladder, which two cells of one panel share (`InnerCells.owners`)."""
    row = inner.manifest.nodes[node.name].model_dump(mode="json", exclude={"config", *inner.ROW_UNRUN})
    lever = {
        **row,
        "config": node.current_config.model_dump(include=set(CALL_CONFIG_KEYS)),
        DECLARED: inner.declared_levers(node.name),
    }
    if node.kind is NodeKind.CONTROLLER:
        lever["ladder"] = inner.knobs(node.name).model_dump(mode="json")
    return lever


def seat_layer(cell: Seat, solver: Sequence[PipelineNode]) -> Layer[str]:
    """*cell*'s instrument over its dataset's laid campaign (`InnerTasks._laid`): its seed and its
    solver's pin. Caps are LIFTED: one tripping on measured tokens truncates nondeterministically;
    the outer book admits every send."""
    if not solver:
        raise ValueError("the inner pipeline declares no prompt node: no solver to pin")
    call: dict[str, Any] = {"seed": cell.run_seed}
    if cell.inner_model:
        call["model"] = cell.inner_model
        if cell.inner_provider:
            call["provider"] = cell.inner_provider
    if cell.inner_route_order:
        call["route_order"] = list(cell.inner_route_order)
    return Layer(
        "seat",
        {
            "run_seed": cell.run_seed,
            "optimization": {
                "budget": {"usd": None, "tokens": None, "wall_clock_s": None},
                # Each gate's await is unbounded (`InnerTasks._laid` lays the arm gate's).
                "origin_gate": "off",
            },
            "pipeline_overlay": {node.name: call for node in solver},
            # The solver's SPEND AXES — model, effort, output cap, temperature — are the instrument, so the
            # inner generator writes prompt text alone: a lift bought with tokens is not optimizer learning.
            "optimizer_narrowing": {
                node.name: {key: lock.model_dump(exclude_unset=True) for key, lock in closing(node.param_keys).items()}
                for node in solver
            },
        },
    )


def enter_inner_cell(
    campaigns: CampaignStore, campaign_id: str, host: MeasuredPass, task: str
) -> tuple[ArmOf, Spawner]:
    """The archive stays the cell's CACHE, and MEMORY only for its campaign's walks, its ruler for that campaign's
    lines; *host* is the outer pass whose cell it is, which only the outer task knows, and *task* the panel cell it
    measures."""
    # INSIDE the cell's own task, or the cleared bucket leaks to the spawner.
    spawner = Spawner(
        require_spend_book("an inner cell"),
        filed_kind(CELL.kind),
        run_scope().round,
        host,
        bound_ledger("an inner cell").path,
        task,
    )
    rescope(filed_as=None)
    return ArmOf(CampaignWalks(campaigns, campaign_id), ruler_version=0), spawner

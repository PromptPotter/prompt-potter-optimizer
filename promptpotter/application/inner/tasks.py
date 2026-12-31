"""An outer dataset's ``panel``: its typed cells, and a cell's entry under its spawn."""

import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Annotated, Any

from pydantic import Field, PrivateAttr, model_validator

from promptpotter.application.datasets.authored import RunnableDefinition, dataset_campaign_block, runnable_definition
from promptpotter.application.datasets.loaders import own_bank
from promptpotter.application.optimizer_contract import BehaviourKeys
from promptpotter.application.optimizer_manifest import (
    ManifestSelection,
    base_optimizer_template,
    fired_on,
    select_optimizer,
)
from promptpotter.application.session import read_before
from promptpotter.config.settings import EnvBlock
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import BankPartition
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
from promptpotter.infrastructure.store.io import read_yaml
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import CellUnscoreableError, DatasetAccessError, OperatorInputError
from promptpotter.shared.hashing import stable_hash


def panel_cell(sample: Sample, seats: Sequence[Seat]) -> PinnedCell:
    """The seat of *seats* the row's pin IS, whatever it is labelled this campaign."""
    try:
        return PinnedCell.from_pin(sample.source_pin or {}, seats)
    except ValueError as exc:
        raise CellUnscoreableError(f"{sample.query!r} is no cell of an inner panel: {exc}", spent={}) from exc


class InnerTasks(FrozenModel):
    """A panel of seats, each a fresh inner campaign run as an inner hop of the arm's cell."""

    inner_benchmark: str = Field(min_length=1)
    # A `campaign:` partial laid over each seat dataset's own block: one geometry per panel. Nodes
    # are an optimizer's, so they ride `inner_nodes`, by the optimizer each seat runs.
    inner_campaign: Annotated[dict[str, Any], LaidAs(CampaignConfig)]
    inner_nodes: dict[str, dict[str, ManifestNodeOverlay]] = Field(default_factory=dict)
    tasks: list[Seat] = Field(min_length=1)

    def dataset_for(self, cell: Seat) -> str:
        return cell.inner_dataset or self.inner_benchmark

    def query_of(self, cell: Seat) -> str:
        """The cell's row as the outer reads it, spelled off what it IS, so two cells never share one
        (`_cells_are_distinct`) and renaming a seat moves no `Sample.key`."""
        route = "+".join(cell.inner_route_order or ())
        start = f"start-{stable_hash(cell.start, length=8)}" if cell.start else None
        parts = (cell.inner_model, cell.inner_provider, route, start)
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
        seen: dict[str, str] = {}
        for task in self.tasks:
            if task.id in seen.values():
                raise ValueError(f"duplicate task id {task.id!r}")
            if (twin := seen.setdefault(self.query_of(task), task.id)) != task.id:
                raise ValueError(f"tasks {twin!r} and {task.id!r} are one inner campaign: give one another seed")
        return self


class SelfEnv(EnvBlock, env_prefix="PROMPTPOTTER_SELF_"):
    # The file listing the seats a panel is drawn from (`SeatPool`); unset, a panel runs the `tasks` it ships.
    SEATS: str = ""


env_block = SelfEnv()


class SeatPool(FrozenModel):
    """A person's own list of seats, a file outside the repo: each a dataset and the model answering it, from the
    dataset's own prompt or from the one an earlier run ended on (`Seat.start`)."""

    # Another number draws other seats.
    draw: int = 0
    # How many it draws of each role, half of each begun at a prompt of their own.
    searched: int = Field(ge=1)
    held_out: int = Field(ge=1)
    seats: list[Seat] = Field(min_length=1)

    @classmethod
    def named(cls) -> SeatPool | None:
        if not (path := env_block.SEATS):
            return None
        try:
            return cls.model_validate(read_yaml(Path(path)))
        except (OSError, ValueError) as fault:
            raise OperatorInputError(
                f"PROMPTPOTTER_SELF_SEATS names {path}, which reads as no list of seats: {fault}",
                code="pipeline_config_invalid",
            ) from fault

    def drawn(self) -> list[Seat]:
        """By each seat's content, so a seat added to the file moves few others."""
        out: list[Seat] = []
        for held_out, wanted in ((False, self.searched), (True, self.held_out)):
            for stuck, n in ((False, wanted - wanted // 2), (True, wanted // 2)):
                of = [s for s in self.seats if s.held_out is held_out and (s.start is not None) is stuck]
                if len(of) < n:
                    raise OperatorInputError(
                        f"the seats file lists {len(of)} seats with `held_out: {str(held_out).lower()}` and "
                        f"{'a' if stuck else 'no'} `start:`, and this panel draws {n}: add {n - len(of)} under `seats:`",
                        code="pipeline_config_invalid",
                    )
                out += sorted(of, key=lambda seat: stable_hash([self.draw, seat.pin()]))[:n]
        return out


def _with_rows_read(stores: Stores, seat: Seat, dataset: RunnableDefinition) -> Seat:
    """*seat* with the rows the run its start came from read (`Seat.read`), kept from here on: that run may go."""
    if seat.came_from is None:
        return seat
    keys = read_before(stores, seat.came_from)
    if not (rows := {s.id for s in own_bank(stores, dataset).samples if s.question_key in keys}):
        raise OperatorInputError(
            f"seat {seat.id!r}: the run it came from, {seat.came_from}, read no row of {dataset.name!r}: name the dataset "
            "that run searched, or the ids its writers read, as `read:`",
            code="pipeline_config_invalid",
        )
    return seat.model_copy(update={"read": sorted(rows | {*(seat.read or ())})})


class ResolvedInnerPanel(FrozenModel):
    """The panel with its cells resolved (`read`); each cell's key is laid where the bank is built
    (`spawn.py::panel_rows`)."""

    inner_panel: InnerTasks
    _resolved: tuple[InnerCells, dict[str, RunnableDefinition]] | None = PrivateAttr(None)
    # By seat id, its plan's cut of its bank. Laid as the outer's bank is built, before any arm is.
    _cuts: dict[str, BankPartition] = PrivateAttr(default_factory=dict)
    # What its seats' plans send on (`PipelineRead.inner_places`), laid with them.
    _inner_places: dict[tuple[str, str], None] = PrivateAttr(default_factory=dict)

    @property
    def cuts(self) -> dict[str, BankPartition]:
        return self._cuts

    @property
    def inner_places(self) -> dict[tuple[str, str], None]:
        return self._inner_places

    @classmethod
    def read(cls, stores: Stores, panel: Mapping[str, Any]) -> ResolvedInnerPanel:
        parsed = InnerTasks.model_validate(panel)
        if (pool := SeatPool.named()) is not None:
            parsed = InnerTasks.model_validate({**panel, "tasks": pool.drawn()})
        cells, definitions = parsed.resolve_cells(stores)
        seats = tuple(_with_rows_read(stores, seat, definitions[parsed.dataset_for(seat)]) for seat in parsed.tasks)
        read = cls(inner_panel=parsed.model_copy(update={"tasks": list(seats)}))
        read._resolved = replace(cells, cells=seats), definitions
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


def short_of_rows(laid: CampaignConfig, selected: ManifestSelection, cut: BankPartition) -> str | None:
    """A seat whose *cut* holds fewer rows than its run asks: its test's, those its writer reads, each once however few
    the bank would leave it (`Proposer.questions_shown`), or its start's where it reads none, and every round's own.
    Asked of the seat's plan (`spawn.py::panel_rows`) and of each arm laid on it (`spawn.py::_seat_campaign`)."""
    rounds = laid.optimization.budget.rounds
    if not selected.sampler.reads_unseen or rounds is None:
        return None
    test, race = len(cut.bench), selected.round_cells_asked(len(cut.training))
    read = (selected.questions_shown(sys.maxsize) if cut.answered else 0) or laid.sp_budget_origin
    asks, held = test + read + rounds * race, test + len(cut.training)
    if asks <= held:
        return None
    return f"asks {test} test + {read} read + {rounds} x {race} raced = {asks} rows, and it holds {held} its start never read"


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

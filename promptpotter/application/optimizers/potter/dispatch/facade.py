import functools
import inspect
from collections.abc import Callable, Mapping, Sequence
from types import MappingProxyType
from typing import Any, NamedTuple, cast

from promptpotter.application.optimizer_contract import (
    Bounds,
    CycleRead,
    Dropped,
    Lineage,
    NodeContext,
    Parent,
    Ruler,
    Steer,
    Target,
)
from promptpotter.application.optimizers.potter.dispatch import injections as _injections_pkg
from promptpotter.application.optimizers.potter.dispatch.bundle import (
    BLOCK_POOL_CHARS,
    Item,
    PoolParent,
    RecombinationOffer,
    StandOn,
    l1_target_schema,
    reelection_roster,
)
from promptpotter.application.optimizers.potter.dispatch.compose import SECTION_SEP, joined
from promptpotter.application.optimizers.potter.dispatch.library import PANELS, Shown, shows
from promptpotter.application.optimizers.potter.knobs import EscalationKnobs, L1GenerateKnobs, PanelKnobs
from promptpotter.application.optimizers.potter.records import (
    ExplorationBudget,
    L1Readout,
    L2Memory,
    L3Memory,
    Ladder,
    exploration_budget,
)
from promptpotter.application.optimizers.variation.members import Cross, crossable
from promptpotter.application.scoring.round_analysis import compute_round_diagnostics
from promptpotter.domain.opt_search_point import Locus
from promptpotter.domain.optimizer_state import Critique, CritiqueReadout, StatePart
from promptpotter.domain.optimizer_template import FilledPrompt
from promptpotter.domain.pipeline_schema import PipelineNode, PipelineSchema
from promptpotter.domain.pool import BlockPool, DemoPool, PoolEntry
from promptpotter.domain.results_health import evidence_starved_node
from promptpotter.domain.round import Round, walked_labels
from promptpotter.domain.round_diagnostics import RoundDiagnostics
from promptpotter.domain.ruler import AbilityReading, UnreadAbility
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.scoring import CellSheet
from promptpotter.shared.errors import PromptCompositionError
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.named_rows import walked


@functools.cache
def renderers() -> Mapping[str, Renderer]:
    """Each panel's own `_r_<name>`, found by walking `injections/`; RAISES where these and `PANELS` name different ones."""
    found = {
        name.removeprefix("_r_"): fn
        for module in walked(_injections_pkg)
        for name, fn in inspect.getmembers(module, inspect.isfunction)
        if name.startswith("_r_")
    }
    if odd := sorted(found.keys() ^ PANELS.keys()):
        raise RuntimeError(f"panels {odd} have a renderer or a library row, never both")
    return MappingProxyType(found)


class InjectionRenderError(PromptCompositionError):
    def __init__(self, name: str, cause: BaseException) -> None:
        self.cause = cause
        super().__init__(f"injection {name!r} renderer raised {type(cause).__name__}: {cause}")


def _rendered(name: str, view: PotterView) -> list[Item]:
    try:
        return [i for i in renderers()[name](view) if i.text]
    except Exception as exc:
        raise InjectionRenderError(name, exc) from exc


class DispatchHub:
    @staticmethod
    def fill(view: PotterView, **slots: str) -> FilledPrompt:
        """The panels are the view's node's own set, so no caller hands a node another's; *slots* its template's."""
        rendered = joined({name: _rendered(name, view) for name in view.panels})
        said = [(PANELS[name].behind or view.behind, text) for name, text in rendered.items() if text]
        placed = {at: SECTION_SEP.join(text for of, text in said if of == at) for at, _ in said}
        return FilledPrompt(slots, placed, rendered)


def _sample_keys(round_result: Round) -> frozenset[str]:
    return frozenset(cell.key for cell in round_result.results)


# What `PotterView` reads, sees and draws, so every node rendering through one declares each.
VIEW_READS: frozenset[type[StatePart]] = frozenset({L2Memory, Steer, L3Memory, Ladder, L1Readout, Critique, BlockPool})
VIEW_SEES: frozenset[type[CycleRead]] = frozenset({Lineage, Dropped, Parent, Ruler, Bounds, Target})


def l1_overrides(steer: Steer, generate: str) -> dict[str, Any]:
    """L2's call settings on ``l1_generate``'s row *generate* (the rest of its `Steer`), its ``panels`` apart."""
    held = steer.nodes.get(generate)
    return {} if held is None else {k: v for k, v in held.config.items() if k != "panels"}


class _Recombination(NamedTuple):
    pool: tuple[PoolParent, ...]
    loci: tuple[Locus, ...]


def _recombination(lineage: Lineage, schema: PipelineSchema, generate: L1GenerateKnobs) -> _Recombination:
    """The population's highest individuals on the paired-lift ladder (`Lineage.lift_levels`) as mains and the
    campaign's other highest measured ones, each to `pool_window`, an unread level below every read
    one, and the loci a main can take from another entry; none where no pair can trade."""
    if not generate.recombine:
        return _Recombination((), ())
    levels, labels = lineage.lift_levels, walked_labels(lineage.rounds)
    ranked = sorted(
        ((i, levels.get(i.id)) for i in lineage.measured),
        key=lambda it: (it[1] is not None, it[1] or 0.0),
        reverse=True,
    )
    population = {i.id for i in lineage.population}
    window = generate.pool_window
    mains = [i.id for i, _ in ranked if i.id in population][:window]
    kept = {*mains, *[i.id for i, _ in ranked if i.id not in population][:window]}
    pool = tuple(PoolParent(i, labels[i.id], t, main=i.id in population) for i, t in ranked if i.id in kept)
    loci = dict.fromkeys(
        locus
        for main in pool
        if main.main
        for donor in pool
        if donor is not main
        for locus in crossable(Cross(main.individual, donor.individual), schema)
    )
    return _Recombination(pool, tuple(loci)) if loci else _Recombination((), ())


class PotterView:
    """What every potter prompt renders from: its node's own reads (`NodeContext`), each taken where
    a renderer first asks, so no snapshot stands between the run's state and the prompt. The round
    under render is the cycle's last on every node: the bench folds a round in before any node reads it."""

    def __init__(self, ctx: NodeContext, ladder: Ladder, generate_row: str) -> None:
        self.ctx = ctx
        # Its node's own set, as this round lays it.
        knobs = ctx.knobs(PanelKnobs)
        self.panels, self.behind = knobs.panels, knobs.behind
        # The controller's ladder as this fire reads it (`escalation.py::as_read_by`).
        self.ladder = ladder
        # The row of `l1_generate`, the member L2 steers, as the roster holds it (`NodeContext.row`).
        self.generate_row = generate_row
        self._facts: dict[Callable[[PotterView], Any], Any] = {}

    def fact[T](self, derive: Callable[[PotterView], T]) -> T:
        """What *derive* reads off this view, derived once (`view_fact`)."""
        if derive not in self._facts:
            self._facts[derive] = derive(self)
        return cast(T, self._facts[derive])

    # -- the cycle reads, one each, so a run every panel quotes is read once
    @functools.cached_property
    def target(self) -> Target:
        return self.ctx.read(Target)

    @functools.cached_property
    def lineage(self) -> Lineage:
        """Its `rounds` hold the round under render LAST."""
        return self.ctx.read(Lineage)

    @functools.cached_property
    def dropped(self) -> Sequence[Round]:
        return self.ctx.read(Dropped).rounds()

    @functools.cached_property
    def closed_set(self) -> bool:
        """The scored reply commits one label of its bank's closed set (`ReplyForm.one_of`), so a truth names a class."""
        scored = self.pipeline_schema.scored_node
        return scored is not None and scored.reply_form is not None and bool(scored.reply_form.one_of)

    @functools.cached_property
    def ruler(self) -> Ruler:
        return self.ctx.read(Ruler)

    @functools.cached_property
    def bounds(self) -> Bounds:
        return self.ctx.read(Bounds)

    @functools.cached_property
    def generate(self) -> L1GenerateKnobs:
        return self.ctx.knobs(L1GenerateKnobs)

    # -- the round under render
    @property
    def latest(self) -> Round:
        return self.lineage.rounds[-1]

    @functools.cached_property
    def round_num(self) -> int:
        return self.latest.round + 1

    @functools.cached_property
    def l1_stall_depth(self) -> int:
        """Closed rounds since the last advance, which no fire resets — never the ladder's pacing count."""
        return rounds_without_advance(self.lineage.rounds)

    @functools.cached_property
    def exploration_budget(self) -> str:
        patience = self.ctx.knobs(EscalationKnobs).l1_patience
        return exploration_budget(self.l1_stall_depth, patience).value

    @functools.cached_property
    def diagnostics(self) -> RoundDiagnostics | None:
        """Folded off the ended-on arm's rows at render: the round envelope keeps no report."""
        latest = self.latest
        # An origin that took no cell reports nothing; a later round's empty walk says so.
        if latest.head.role is MeasurementRole.ORIGIN and not latest.results:
            return None
        return compute_round_diagnostics(latest)

    @functools.cached_property
    def critique(self) -> CritiqueReadout | None:
        return self.ctx.recall(Critique, self.ctx.round_num).readout

    @functools.cached_property
    def l1_readout(self) -> L1Readout:
        return self.ctx.recall(L1Readout, self.latest.round)

    @functools.cached_property
    def latest_sample_keys(self) -> frozenset[str]:
        return _sample_keys(self.latest)

    @functools.cached_property
    def prev_sample_keys(self) -> frozenset[str]:
        prior = self.lineage.rounds[:-1]
        return _sample_keys(prior[-1]) if prior else frozenset()

    # -- the parent
    @functools.cached_property
    def parent_rows(self) -> CellSheet:
        """The rows an edit of the parent must win back: its own cells, never another's (folded per read)."""
        return self.lineage.own_rows(self.lineage.parent.id)

    @functools.cached_property
    def parent_ability(self) -> AbilityReading | UnreadAbility | None:
        """The parent's ability on its own rows: the side of every contrast an edit is judged against; the absence
        where the scale carries none of them."""
        return self.ruler.frontier(self.parent_rows)

    @functools.cached_property
    def pipeline_schema(self) -> PipelineSchema:
        """`l1_target_schema`'s: what any potter node may say L1 can write."""
        target = self.target
        return l1_target_schema(target.schema, target.nodes_ran)

    def written(self, node: PipelineNode) -> tuple[str, ...]:
        """The fields of prompt node *node* that `l1_generate`'s reply lands in: none, and the node is never its round's."""
        rewrites = self.generate.rewrites
        opened = node.open_prompt_fields
        return tuple(opened) if rewrites == "prompt" else tuple(f for f in opened if f == rewrites)

    @functools.cached_property
    def written_node(self) -> PipelineNode | None:
        """The one prompt node this round writes, each in its turn; ``None`` where the writer moves settings alone."""
        nodes = [node for node in self.pipeline_schema.prompt_nodes() if self.written(node)]
        return nodes[(self.round_num - 1) % len(nodes)] if nodes else None

    # -- the offers
    @functools.cached_property
    def recombination(self) -> _Recombination:
        return _recombination(self.lineage, self.pipeline_schema, self.generate)

    @property
    def recombination_offer(self) -> RecombinationOffer | None:
        """What the view's own call may cross; ``None`` withdraws the pool's panel and the field."""
        pool = self.recombination.pool
        if not pool or not shows(self.panels, Shown.POOL):
            return None
        return RecombinationOffer(
            self.generate.recombine,
            tuple(p.label for p in pool if p.main),
            tuple(p.label for p in pool),
            tuple(locus.name for locus in self.recombination.loci),
        )

    @property
    def rebase_offered(self) -> bool:
        """Whether the fork directive renders: a TIGHT budget builds on the parent, never forks."""
        return shows(self.panels, Shown.FORK) and self.exploration_budget != ExplorationBudget.TIGHT

    @functools.cached_property
    def reelect_offer(self) -> dict[str, StandOn]:
        """What `fork_proposal.stand_on` may name, by label; empty withdraws the panel and the field."""
        if not self.rebase_offered:
            return {}
        return {
            label: StandOn(at, self.lineage.stood_on_reading(at))
            for label, at in reelection_roster(self.lineage.rounds).items()
        }

    @property
    def terminate_offer(self) -> str | None:
        """The evidence-starved node a stop must name; ``None`` withdraws the directive and the field."""
        if not shows(self.panels, Shown.STOP):
            return None
        return evidence_starved_node(self.latest.health.node_failure_rates)

    @property
    def offers_shots(self) -> bool:
        """0 `k_max` silences the shot menu as an empty demo pool does."""
        prompt_nodes = self.pipeline_schema.prompt_nodes()
        return bool(self.ctx.drawn(DemoPool) and prompt_nodes) and self.generate.k_max > 0

    def block_window(self) -> dict[str, list[PoolEntry]]:
        """By field the writer writes, the blocks the panel shows, as many as `BLOCK_POOL_CHARS` holds."""
        opened = {n for node in self.pipeline_schema.prompt_nodes() for n in self.written(node)}
        by_field: dict[str, list[PoolEntry]] = {}
        left = BLOCK_POOL_CHARS
        for entry in self.ctx.slice(BlockPool).entries:
            if (field := entry.field) in opened:
                if (left := left - len(entry.text)) < 0:
                    break
                by_field.setdefault(field, []).append(entry)
        return by_field


type Renderer = Callable[[PotterView], list[Item]]


def view_fact[T](derive: Callable[[PotterView], T]) -> Callable[[PotterView], T]:
    """A row fact several panels read off one view, derived once per view."""

    @functools.wraps(derive)
    def once(view: PotterView) -> T:
        return view.fact(derive)

    return once

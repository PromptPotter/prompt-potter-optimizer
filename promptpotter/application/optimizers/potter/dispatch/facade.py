import enum
import functools
import inspect
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, NamedTuple, cast

from promptpotter.application.optimizer_contract import (
    Bounds,
    Calls,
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
    Item,
    PoolParent,
    RecombinationOffer,
    StandOn,
    l1_target_schema,
    reelection_roster,
    rotated_by_round,
)
from promptpotter.application.optimizers.potter.dispatch.compose import SECTION_SEP, select
from promptpotter.application.optimizers.potter.dispatch.layout import (
    L1_GENERATE_LAYOUT,
    L1_LAYOUT_REGIONS,
    NodeLayoutSpec,
    resolve_node_layout,
)
from promptpotter.application.optimizers.potter.knobs import EscalationKnobs, L1GenerateKnobs, PanelShareKnobs
from promptpotter.application.optimizers.potter.records import (
    ExplorationBudget,
    L1Layout,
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
from promptpotter.domain.optimizer_template import FilledPrompt, InjectionBreakdown, OptimizerPromptTemplate
from promptpotter.domain.pipeline_schema import PipelineSchema
from promptpotter.domain.pool import EARNED_SOURCE, BlockPool, DemoPool, PoolEntry
from promptpotter.domain.records.rounds import RoundWarningRecord
from promptpotter.domain.results_health import evidence_starved_node
from promptpotter.domain.round import Round, walked_labels
from promptpotter.domain.round_diagnostics import RoundDiagnostics
from promptpotter.domain.ruler import AbilityReading, UnreadAbility
from promptpotter.domain.run_standing import rounds_without_advance
from promptpotter.domain.scoring import CellSheet
from promptpotter.shared.errors import PromptCompositionError
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.named_rows import walked

# Selection still runs under no ceiling, so the preview path is the ONE composition path.
_NO_CEILING = 1 << 30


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
    """``citable`` is False for value-space menus and the prompt under edit: citing those grounds a mutation in itself.
    ``char_cap`` is a runaway backstop, carried only by the panels the composition places WHOLE."""

    name: str
    kind: InjectionKind
    render: Renderer
    char_cap: int | None
    citable: bool


_REGISTRY: dict[str, _Injection] = {}


def signal(name: str, *, kind: InjectionKind, char_cap: int | None, citable: bool) -> Callable[[Renderer], Renderer]:
    def deco(fn: Renderer) -> Renderer:
        if name in _REGISTRY:
            raise ValueError(f"duplicate injection signal {name!r}")
        _REGISTRY[name] = _Injection(name, kind, fn, char_cap, citable)
        return fn

    return deco


def injection_registry() -> dict[str, _Injection]:
    """Complete only after every renderer module is imported, which `injection_table` does."""
    return dict(_REGISTRY)


@functools.cache
def injection_table() -> Mapping[str, _Injection]:
    # Walked, never listed: a hand-kept tuple silently drops a module from registration.
    modules = walked(_injections_pkg, skip="registry")
    table = injection_registry()
    for key, inj in table.items():
        if inj.name != key:
            raise RuntimeError(f"injection {key!r} has mismatched name {inj.name!r}.")
    # A `_r_*` renderer missing its `@signal` renders nothing yet looks live.
    wired = {inj.render for inj in table.values()}
    orphans = [
        f"{mod.__name__}.{name}"
        for mod in modules
        for name, fn in inspect.getmembers(mod, inspect.isfunction)
        if name.startswith("_r_") and fn.__module__ == mod.__name__ and fn not in wired
    ]
    if orphans:
        raise RuntimeError(
            "Orphaned injection renderers — defined but never registered "
            f"(missing an @signal decorator?): {sorted(orphans)}"
        )
    # L2/L4 may excise anything outside `mandatory`, so the citation contract must hold on the rail ALONE.
    if not any(table[n].citable for n in L1_GENERATE_LAYOUT.mandatory):
        raise RuntimeError(
            "l1_generate's mandatory placeholders render no citable panel — the "
            "evidence_grounding contract would be unsatisfiable under a legal layout edit."
        )
    return MappingProxyType(table)


def _cap_runaway(
    name: str, items: list[Item], cap: int, round_num: int
) -> tuple[list[Item], RoundWarningRecord | None]:
    """An indivisible panel is placed whole or dropped whole, so a runaway would vanish silently:
    its cut is the warning the prompt it reaches files."""
    total = sum(len(i.text) for i in items) + len(SECTION_SEP) * (len(items) - 1)
    if total <= cap:
        return items, None
    kept: list[Item] = []
    used = 0
    for item in items:
        step = len(item.text) + (len(SECTION_SEP) if kept else 0)
        if used + step > cap:
            break
        kept.append(item)
        used += step
    if not kept:
        head = items[0].text
        kept = [Item(type(head)(head[:cap] + "…"))]
    return kept, RoundWarningRecord(
        kind="injection_budget_overrun",
        message=(
            f"Optimizer prompt section {name!r} ran {total - cap} chars over its {cap}-char "
            f"runaway backstop — {len(items) - len(kept)} item(s) did not reach the LLM. This "
            "is a state panel, so the budget could not thin it; the size itself is the anomaly."
        ),
        round=round_num,
        detail={"injection": name, "rendered_chars": total, "cap": cap, "items_dropped": len(items) - len(kept)},
    )


class InjectionRenderError(PromptCompositionError):
    def __init__(self, name: str, cause: BaseException) -> None:
        self.cause = cause
        super().__init__(f"injection {name!r} renderer raised {type(cause).__name__}: {cause}")


class MandatoryPanelStarvedError(PromptCompositionError):
    """Halts rather than ships: a node handed no subject still answers, confidently, and nothing downstream can tell."""

    def __init__(self, node: str, panels: list[str]) -> None:
        self.node = node
        self.panels = panels
        super().__init__(
            f"{node}: mandatory panel(s) {panels} rendered but were not placed. A mandatory panel "
            f"is admitted whatever it costs, so reaching here means the allocator was bypassed."
        )


def _rendered(name: str, view: PotterView) -> tuple[list[Item], RoundWarningRecord | None]:
    sig = injection_table().get(name)
    if sig is None:
        raise KeyError(f"Unknown signal: {name}")
    try:
        items = [i for i in sig.render(view) if i.text]
    except Exception as exc:
        raise InjectionRenderError(name, exc) from exc
    if items and sig.char_cap is not None and not sig.kind.divisible:
        return _cap_runaway(name, items, sig.char_cap, view.round_num)
    return items, None


def _joined(name: str, items: list[Item]) -> str:
    """Routed through selection, never joined here, so fencing and blank-line boundaries have one implementation."""
    text, _, _ = select({name: items}, [name], _NO_CEILING)
    return text[name]


class DispatchHub:
    @staticmethod
    def fill(template: OptimizerPromptTemplate, view: PotterView) -> FilledPrompt:
        """The layout and its share are the view's node's, RESOLVED here, so no caller can hand a node another node's panel set."""
        table = injection_table()
        node = view.ctx.node
        layout = view.layout
        order = layout.all_placeholders()
        placed = {name: view.rendered(name) for name in order}
        view.ctx.record(*(cut for _, cut in placed.values() if cut is not None))
        items = {name: shown for name, (shown, _) in placed.items()}
        budget = view.ctx.knobs(PanelShareKnobs).discretionary_chars
        whole = frozenset(n for n in order if (sig := table.get(n)) and not sig.kind.divisible)
        mandatory = view.layout_spec.mandatory
        rendered, coverage, rows = select(items, order, budget, exempt=whole, mandatory=mandatory)
        # The other half of `l1_layout_missing_mandatory`: that one guards against L2 EXCISING them.
        if starved := sorted(n for n in mandatory if coverage[n].produced and not coverage[n].placed):
            raise MandatoryPanelStarvedError(node, starved)

        panels = {
            region: "\n\n".join(non_empty)
            for region in L1_LAYOUT_REGIONS
            if (non_empty := [text for p in layout.region(region) if (text := rendered[p])])
        }
        tokens = {name: view.rendered(name) for name in template.slots() if name in table}
        view.ctx.record(*(cut for _, cut in tokens.values() if cut is not None))
        injection_vars = {name: _joined(name, items) for name, (items, _) in tokens.items()}
        shown = {**rendered, **injection_vars}
        injections = InjectionBreakdown(
            chars={name: len(text) for name, text in shown.items() if text},
            dropped={name: c.dropped for name, c in coverage.items() if c.dropped > 0},
        )
        return FilledPrompt(panels, injection_vars, rendered, injections, rows)


def _sample_keys(round_result: Round) -> frozenset[str]:
    return frozenset(cell.key for cell in round_result.results)


# What `PotterView` reads, sees and draws, so every node rendering through one declares each.
VIEW_READS: frozenset[type[StatePart]] = frozenset({L2Memory, Steer, L3Memory, Ladder, L1Readout, Critique})
VIEW_SEES: frozenset[type[CycleRead]] = frozenset({Lineage, Dropped, Parent, Ruler, Bounds, Target})


def l1_overrides(steer: Steer, generate: str) -> dict[str, Any]:
    """L2's call settings on ``l1_generate``'s row *generate* (the rest of its `Steer`), its ``layout`` apart."""
    held = steer.nodes.get(generate)
    return {} if held is None else {k: v for k, v in held.config.items() if k != "layout"}


def _by_field(entries: tuple[PoolEntry, ...]) -> dict[str, tuple[PoolEntry, ...]]:
    out: dict[str, list[PoolEntry]] = {}
    for entry in entries:
        out.setdefault(BlockPool.part(entry), []).append(entry)
    return {field: tuple(held) for field, held in out.items()}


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

    def __init__(self, ctx: NodeContext, ladder: Ladder, generate_row: str, layout_spec: NodeLayoutSpec) -> None:
        self.ctx = ctx
        # Its node's, handed by the member that builds the view (`LayoutNode.layout_spec`).
        self.layout_spec = layout_spec
        # The controller's ladder as this fire reads it (`escalation.py::as_read_by`).
        self.ladder = ladder
        # The row of `l1_generate`, the member L2 steers, as the roster holds it (`NodeContext.row`).
        self.generate_row = generate_row
        self._renders: dict[str, tuple[list[Item], RoundWarningRecord | None]] = {}
        self._facts: dict[Callable[[PotterView], Any], Any] = {}

    def rendered(self, name: str) -> tuple[list[Item], RoundWarningRecord | None]:
        """Panel *name* as this view renders it, rendered once: the fill and the layout menu read one
        render, and only ``fill`` files a runaway's cut."""
        if name not in self._renders:
            self._renders[name] = _rendered(name, self)
        return self._renders[name]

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
        return compute_round_diagnostics(latest, self.pipeline_schema)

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
    def layout(self) -> L1Layout:
        """The layout its node renders this round, as its own row's levers lay it."""
        return resolve_node_layout(self.layout_spec, self.ctx.read(Calls).levers())

    @functools.cached_property
    def generate_layout(self) -> L1Layout:
        """The layout `generate_row` renders this round, the one L2 steers."""
        return resolve_node_layout(L1_GENERATE_LAYOUT, self.ctx.read(Calls).levers(self.generate_row))

    @functools.cached_property
    def pipeline_schema(self) -> PipelineSchema:
        """`l1_target_schema`'s: what any potter node may say L1 can write."""
        target = self.target
        return l1_target_schema(target.schema, target.nodes_ran)

    # -- the offers
    @functools.cached_property
    def recombination(self) -> _Recombination:
        return _recombination(self.lineage, self.pipeline_schema, self.generate)

    @property
    def recombine(self) -> int:
        """The children a host call may name; 0 where no pair can trade."""
        return self.generate.recombine if self.recombination.pool else 0

    def recombines(self, host: str) -> bool:
        """Whether *host*'s call is shown the pool and offered the field."""
        return bool(self.recombination.pool) and self.generate.recombination_host == host

    def recombination_offer(self, host: str) -> RecombinationOffer | None:
        """``None`` withdraws the field."""
        if not self.recombines(host):
            return None
        pool = self.recombination.pool
        return RecombinationOffer(
            self.recombine,
            tuple(p.label for p in pool if p.main),
            tuple(p.label for p in pool),
            tuple(locus.name for locus in self.recombination.loci),
        )

    @property
    def rebase_offered(self) -> bool:
        """Whether the fork directive renders: a TIGHT budget builds on the parent, never forks."""
        return self.ctx.knobs(EscalationKnobs).rebase_capability and self.exploration_budget != ExplorationBudget.TIGHT

    @functools.cached_property
    def reelect_offer(self) -> dict[str, StandOn]:
        """What `fork_proposal.stand_on` may name, by label; empty withdraws the panel and the field."""
        if not (self.rebase_offered and self.ctx.knobs(EscalationKnobs).reelect_capability):
            return {}
        return {
            label: StandOn(at, self.lineage.stood_on_reading(at))
            for label, at in reelection_roster(self.lineage.rounds).items()
        }

    @property
    def terminate_offer(self) -> str | None:
        """The evidence-starved node a stop must name; ``None`` withdraws the directive and the field."""
        if not self.ctx.knobs(EscalationKnobs).terminate_capability:
            return None
        return evidence_starved_node(self.latest.health.node_failure_rates)

    @property
    def offers_shots(self) -> bool:
        """0 `k_max` silences the shot menu as an empty demo pool does, withdrawing the `shots` field."""
        prompt_nodes = self.pipeline_schema.prompt_nodes()
        return bool(self.ctx.drawn(DemoPool) and prompt_nodes) and self.generate.k_max > 0

    def block_window(self) -> dict[str, tuple[PoolEntry, ...]]:
        """By field a prompt node opens, what the panel shows: under ``closed`` the active subset whole, its wire's enum; under ``open`` earned blocks, then a window rotating by round."""
        opened = {n for node in self.pipeline_schema.prompt_nodes() for n in node.open_prompt_fields}
        blocks = _by_field(self.ctx.drawn(BlockPool))
        if self.ctx.access(BlockPool) == "closed":
            return {name: held for name, held in blocks.items() if name in opened}
        out: dict[str, tuple[PoolEntry, ...]] = {}
        for name, held in blocks.items():
            earned = [b for b in held if b.group[1] == EARNED_SOURCE]
            rest = [b for b in held if b.group[1] != EARNED_SOURCE]
            k = min(max(self.generate.pool_window - len(earned), 0), len(rest))
            if name in opened and (window := (*earned, *rotated_by_round(rest, self.round_num, k)[:k])):
                out[name] = window
        return out

    @functools.cached_property
    def silent_l1_panels(self) -> frozenset[str]:
        """L1 panels rendering nothing here: L2's layout menu and wire enum leave them out."""
        return frozenset(name for name in L1_GENERATE_LAYOUT.possible if not self.rendered(name)[0])


type Renderer = Callable[[PotterView], list[Item]]


def view_fact[T](derive: Callable[[PotterView], T]) -> Callable[[PotterView], T]:
    """A row fact several panels read off one view, derived once per view."""

    @functools.wraps(derive)
    def once(view: PotterView) -> T:
        return view.fact(derive)

    return once

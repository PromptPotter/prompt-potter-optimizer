"""The measurement log and one cell opened; a cell is read from ONE place, the archive, and graded per read."""

from collections import Counter
from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from functools import partial
from typing import Any, NamedTuple

from promptpotter.application.bench.difficulty import judging_ruler, restamped
from promptpotter.application.datasets.authored import RunnableDefinition, runnable_definition
from promptpotter.application.datasets.loaders import held_bank
from promptpotter.application.hierarchy_listing import FoldedLogs, definition_logs, store_logs
from promptpotter.application.intelligence.hard_sample_sorter import build_hard_samples, rank_hard_samples
from promptpotter.application.intelligence.rasch import Observation, build_observations
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, resolved
from promptpotter.application.scoring.closed_rounds import closed_rounds, cycle_bank, walked_rows, walks_sheet
from promptpotter.application.scoring.sample_measurement import interpolate_prompt
from promptpotter.application.session import drawn_bank
from promptpotter.domain.archive_row import ArchiveEntry, FiledAnswer
from promptpotter.domain.arms import Measuring, Proposed, arm_name
from promptpotter.domain.bank import Bank
from promptpotter.domain.campaign import CAMPAIGN_UNREAD
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cell_rows import (
    HIT_SPREAD_LABELS,
    Cell,
    CellCandidate,
    CellRow,
    CellSpan,
    CellsResponse,
    DatasetItem,
    HardSampleOrder,
    HardSamples,
    HeatmapScope,
    SpreadCount,
    hit_spread,
)
from promptpotter.domain.cycle_paths import CycleHop, Subject, decode_cycle_path, encode_cycle_path
from promptpotter.domain.cycle_state import BOUGHT_ANSWERS, OWN_ROUNDS, STANDING_ROUNDS, StandingRounds
from promptpotter.domain.dashboard_rows import sample_status
from promptpotter.domain.evaluator import Evaluator, role_ids
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.paired_reading import level_text
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import DeltaRuler, RulerLack, RulerReach, RulerScope
from promptpotter.domain.scoring import (
    NO_CELLS,
    CellSheet,
    EvaluatorFacts,
    GradedCell,
    PipelineData,
    RoleWord,
    SampleStatus,
    ground_truth_text,
    is_verifier_graded,
)
from promptpotter.domain.search_point import split_rendered_prompt
from promptpotter.infrastructure.run_scope import scoped
from promptpotter.infrastructure.store.archive_queries import OpenAt, buying_cycle, list_populations, load_population
from promptpotter.infrastructure.store.dataset_access import resolve_dataset
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.read_model import Moment, derived, line_walks, read_line
from promptpotter.infrastructure.store.stores import Stores, inner_tree, resolve_cycle_path
from promptpotter.shared.errors import BadRequestError, ConflictError, NotFoundError, OperatorInputError, PotterError
from promptpotter.shared.measurement_context import RoleScope

_SPAN_KEYS = frozenset({"step_tokens", "step_timings", "terminal_node", "total_time"})

_PREDICTED_CHARS = 120

# Each row beside the graded cell it shows, so a level folds the cell, never the row.
ScopeCell = tuple[CellRow, GradedCell]


def _trim(text: object) -> str:
    t = str(text or "").replace("\n", " ").strip()
    return t if len(t) <= _PREDICTED_CHARS else t[: _PREDICTED_CHARS - 1] + "…"


def _fitness(cell: GradedCell, evaluator: EvaluatorFacts) -> float | None:
    part = evaluator.graded_parts.fitness
    return cell.value(part) if cell.scored(part) else None


def _row_cell(cell: GradedCell, evaluator: EvaluatorFacts | None, *, key: str, position: int) -> CellRow:
    facts = cell.facts
    fitness = None if evaluator is None else _fitness(cell, evaluator)
    if facts.answer is None:
        raise KeyError(f"the cell of sample {facts.sample_key} names no archive answer")
    return CellRow(
        position=position,
        answer=facts.answer,
        candidate=key,
        status="UNSC" if evaluator is None else sample_status(cell, evaluator.graded_parts),
        fitness=fitness,
        fitness_text=None
        if fitness is None or evaluator is None
        else level_text(fitness, evaluator.role("fitness").unit),
        cached=facts.cached,
        predicted=_trim(facts.predicted),
    )


def _scope_cells(
    sheet: CellSheet, evaluator: EvaluatorFacts | None, key: str, wanted: Mapping[str, int]
) -> list[ScopeCell]:
    """*sheet*'s rows as *evaluator* grades them, ungraded where it is unread."""
    held = (cell for cell in sheet if cell.key in wanted)
    return [(_row_cell(cell, evaluator, key=key, position=wanted[cell.key]), cell) for cell in held]


def _span(
    node: str,
    call: NodeCall,
    pd: PipelineData,
    recorded: Mapping[str, object],
    variables: dict[str, Any],
    output_keys: list[str],
) -> CellSpan:
    usage = pd.step_tokens.get(node)
    counted = usage.counted if usage else None
    prompt, config = split_rendered_prompt(call.laid_keys())
    return CellSpan(
        node=node,
        model=(usage.model if usage else None) or call.model,
        provider=(usage.provider if usage else None) or call.provider,
        input=interpolate_prompt(prompt, variables) if isinstance(prompt, str) else None,
        config=config,
        outputs={k: recorded[k] for k in output_keys if k in recorded},
        seconds=pd.step_timings.get(node),
        input_tokens=counted.input if counted else None,
        output_tokens=counted.output if counted else None,
        cache_read_tokens=counted.cache_read if counted else None,
        cost_usd=usage.cost_usd if usage else None,
        rate_priced_usd=usage.rate_priced_usd if usage and counted else None,
        estimated=usage.estimated if usage else False,
    )


def _assemble(
    described: ArchiveEntry, filed: FiledAnswer, sid: int, graded: tuple[GradedCell, EvaluatorFacts] | str
) -> Cell:
    """Spans are READ-TIME assembly: outputs attribute through the outputs filed with the answer. *graded* is the
    cell under its buyer's evaluator, or why none reads it."""
    facts = filed.cell
    cell, under = (None, None) if isinstance(graded, str) else graded
    fitness = None if cell is None or under is None else _fitness(cell, under)
    pd = facts.pipeline
    recorded = pd.wire()
    variables = {"id": sid, "query": facts.query, "ground_truth": facts.ground_truth or None, "question": pd.question}
    spans = [
        _span(node, call, pd, recorded, variables, list(filed.output_keys.get(node, ())))
        for node, call in described.node_configs
    ]
    attributed = {k for s in spans for k in s.outputs} | _SPAN_KEYS
    return Cell(
        answer=filed.answer,
        position=sid,
        dataset_hash=filed.dataset_hash,
        role=filed.role,
        created_at=filed.created_at,
        prompt_fields_id=described.prompt_fields_id,
        query=facts.query,
        ground_truth=None if is_verifier_graded(facts.ground_truth) else facts.ground_truth,
        ground_truth_text=ground_truth_text(facts.ground_truth),
        predicted=facts.predicted,
        status="UNSC" if cell is None or under is None else sample_status(cell, under.graded_parts),
        ungraded=graded if isinstance(graded, str) else None,
        fitness=fitness,
        fitness_text=None if fitness is None or under is None else level_text(fitness, under.role("fitness").unit),
        error=facts.error,
        terminal_node=pd.terminal_node,
        seconds=facts.cost_s,
        cached=facts.cached,
        spans=spans,
        other_outputs={k: v for k, v in recorded.items() if k not in attributed},
    )


def open_cell(stores: Stores, answer: str, *, graded_at: str | None = None) -> Cell:
    """Its position is its own bank's, so no dataset label (which a re-cut may have moved) is resolved; its grade the
    evaluator of the cycle at *graded_at*, the address its row's log names. Opened with none, the cycle of the account's
    own campaigns whose walk bought it (`buying_cycle`); where none did, or its evaluator is unread, it reads ungraded, with the reason."""
    filed = stores.archive.answer(answer)
    if filed is None:
        raise NotFoundError(f"Answer '{answer}' not found")
    described = stores.archive.entry(filed.config_key, filed.dataset_hash)
    if described is None:
        raise NotFoundError(f"Answer '{answer}' is filed under a configuration no index describes")
    bank = stores.tenant_datasets.bank(filed.dataset_hash)
    if bank is None:
        raise NotFoundError(f"Answer '{answer}' is filed under a bank no longer held")
    position = bank.position_of[filed.cell.sample_key]
    filed = stores.archive.whole(filed)
    if graded_at is not None:
        leaf, hop = resolve_cycle_path(stores, decode_cycle_path(graded_at))
    elif (buyer := buying_cycle(stores, walk := stores.campaigns.walk_campaigns(lifecycle="all"), answer)) is not None:
        leaf, hop = stores, buyer
    else:
        why = "it was opened with no run named, and no campaign of this account's own list bought it"
        if walk.unreadable:
            why += f", {', '.join(walk.unreadable)} aside, which could not be read"
        return _assemble(described, filed, position, why)
    at = leaf.campaigns.campaign_cycle(hop)
    try:
        evaluator = resolved(leaf, at).evaluator
    except CAMPAIGN_UNREAD as unread:
        return _assemble(described, filed, position, f"the evaluator of {hop.campaign_id} is unread: {unread}")
    return _assemble(described, filed, position, (evaluator.grade(filed.cell), evaluator.facts))


def _dataset_bank(stores: Stores, dataset: RunnableDefinition) -> Bank:
    """What the label holds now, never fetched by a read: a bank-less dataset holds no rows."""
    try:
        held = held_bank(stores, dataset)
    except (ValueError, OSError, ImportError) as exc:
        raise OperatorInputError(
            f"Dataset {dataset.name!r} declares rows that could not be read: {exc}",
            code="dataset_panel_invalid",
            details={"dataset_name": dataset.name},
        ) from exc
    return Bank.of(()) if held is None else held


@dataclass(frozen=True)
class CellsScope:
    """One log's scope, resolved: ``art_store`` is the leaf's, an inner tree's at depth."""

    stores: Stores
    art_store: Stores
    name: str
    scope: HeatmapScope
    hop: CycleHop | None
    at: int | None

    @property
    def folds(self) -> FoldedLogs:
        """The leaf's store (a fork's chain is its), its scoped campaign's alone, and the authored definition."""
        filed = store_logs(self.art_store, None if self.hop is None else [self.hop.campaign_id])
        return FoldedLogs.of((filed, definition_logs(self.stores, [self.name])))


def cells_scope(stores: Stores, name: str, *, scope: HeatmapScope, address: str | None, at: int | None) -> CellsScope:
    if at is not None and scope != "cycle":
        raise BadRequestError("at replays one cycle's ledger: it needs scope=cycle and its address")
    subject = None if address is None else Subject.parse_address(address)
    art_store = stores if subject is None else inner_tree(stores, subject.inside)
    hop = None
    if scope == "cycle":
        if subject is None or subject.address != encode_cycle_path(subject.path):
            raise BadRequestError("scope=cycle requires a cycle's address")
        hop = subject.path[-1]
    elif scope == "campaign":
        if subject is None or subject.cycle_id:
            raise BadRequestError("scope=campaign requires a campaign's own address; a cycle's reads as scope=cycle")
        # The line's holder: a ruler is a cycle's, so a sibling's cell lies on no scale this read holds.
        hop = art_store.campaigns.live_cycle(art_store.campaigns.campaign(subject.campaign_id).root_hop)
    return CellsScope(stores, art_store, name, scope, hop, at)


def cycle_hard_samples(stores: Stores, hop: CycleHop, rounds: list[Round], config: CampaignConfig) -> HardSamples:
    """A cycle's scale, folded off its ledger: its closed rounds read on the scale its last close's level series was
    read on, re-fit. It resolves nothing: the caller hands the closed rounds and config it already holds."""
    if not cycle_dir_for(stores.base_dir, hop).exists():
        raise NotFoundError(f"Cycle '{hop.campaign_id}/{hop.cycle_id}' not found")
    knobs = config.optimization
    bank = cycle_bank(stores, hop) if rounds else Bank.of(())
    series = stores.campaigns.standing_rounds(hop, moment=None).level_series
    stamp = None if series is None else series.stamp
    judging = None if stamp is None or stamp.cold else restamped(stores.ruler, stamp, n_min=knobs.elimination_n_min)
    cells = NO_CELLS
    for rr in rounds:
        cells = cells.merged(rr.results)
    return build_hard_samples(
        build_observations(rounds),
        (judging and judging.ruler) or "not_fitted",
        frontier=None if judging is None else judging.frontier(cells),
        slots=bank.position_of,
        cycle_id=hop.cycle_id,
    )


class _Grader(NamedTuple):
    """One evaluator of a scope and a cycle it is read off."""

    evaluator: Evaluator
    at: CycleHop
    address: str
    # Why that cycle's own reads nothing: its cells are laid by the line's *evaluator* and read ungraded.
    fault: PotterError | None = None

    @property
    def facts(self) -> EvaluatorFacts | None:
        return None if self.fault else self.evaluator.facts

    @property
    def reads(self) -> _RowParts:
        """The parts a row reads: two graders reading the same ones are one."""
        return _row_parts(role_ids(self.evaluator.facts))


type _RowParts = tuple[str, str]


def _row_parts(ids: Mapping[RoleWord, str]) -> _RowParts:
    return ids["fitness"], ids["hit"]


def _line_graders(
    stores: Stores, own: _Grader, standing: StandingRounds, rounds: Iterable[int], moment: Moment | None
) -> dict[int, _Grader]:
    """Who grades each of *rounds*, newest first, one for the parts a row reads that rounds closed on
    (`StandingRounds.graded_under`): *own*, the line's own cycle's, where they are its, else the newest cycle's that
    ran one, so rounds whose evaluator no longer compiles stay one too."""
    campaigns = stores.campaigns

    def ran(rnd: int) -> CycleHop:
        at, read_at = own.at, moment
        while rnd < (campaigns.read(at, OWN_ROUNDS, moment=read_at).entered or 0):
            if (index := campaigns.load(at, moment=None)) is None or index.parent_cycle_id is None:
                break
            at, read_at = CycleHop(campaign_id=at.campaign_id, cycle_id=index.parent_cycle_id), None
        return at

    def read(at: CycleHop) -> _Grader:
        address = campaigns.subject(at).address
        try:
            return _Grader(resolved(stores, campaigns.campaign_cycle(at)).evaluator, at, address)
        except CAMPAIGN_UNREAD as unread:
            return _Grader(own.evaluator, at, address, unread)

    graders: dict[int, _Grader] = {}
    # A round that has filed no parts yet is keyed by its number.
    by_parts: dict[_RowParts | int, _Grader] = {own.reads: own}
    by_cycle = {own.at: own}
    for rnd in sorted(rounds, reverse=True):
        filed = standing.graded_under.get(rnd)
        parts = rnd if filed is None else _row_parts(filed)
        if parts not in by_parts:
            if (at := ran(rnd)) not in by_cycle:
                by_cycle[at] = read(at)
            made = by_cycle[at]
            by_parts[parts] = made if made.fault else by_parts.setdefault(made.reads, made)
        graders[rnd] = by_parts[parts]
    return graders


class _Makers(NamedTuple):
    """A dataset scope's grading: it holds no criterion of its own, so each measurement reads under its maker's,
    the cycle whose own walk bought it (`BOUGHT_ANSWERS`, its ledger's; the archive names no filer)."""

    # The one grader of those cycles, read off one of them; ``None`` where none bought an answer.
    grader: _Grader | None
    # The answers a campaign under it bought: every other one reads ungraded, never under the definition's.
    graded: frozenset[str]
    # Each scale a cycle of those campaigns that bought answers judges on, its composite part and
    # `elimination_n_min`, sorted: a row reads neither.
    scales: list[tuple[str, int]]
    # Each campaign whose records could not be read, to its refusal code: what it bought is graded by no one.
    unreadable: dict[str, str]


def _campaign_made(
    stores: Stores, campaign_id: str, answers: Collection[str]
) -> tuple[dict[_RowParts, _Grader], set[str], set[tuple[str, int]]]:
    """What one campaign made of *answers*: the answers its cycles bought, and each buying cycle's grader, by what a
    row reads of it, and scale (a fork's start may override its root's)."""
    campaigns = stores.campaigns
    hops = campaigns.campaign_cycle_hops(campaign_id)
    buying = {hop: held for hop in hops if (held := campaigns.read(hop, BOUGHT_ANSWERS).intersection(answers))}
    graders, scales = {}, set()
    for at in map(campaigns.campaign_cycle, buying):
        made = _Grader(resolved(stores, at).evaluator, at.hop, campaigns.subject(at.hop).address)
        graders[made.reads] = made
        n_min = cycle_config(stores, at).config.optimization.elimination_n_min
        scales.add((made.evaluator.role("composite").id, n_min))
    return graders, set().union(*buying.values()), scales


def _dataset_makers(stores: Stores, name: str, answers: Collection[str]) -> _Makers:
    """Cycles whose rows are graded apart refuse, one campaign's among them: no rule picks one, and a campaign
    scope reads each. A campaign whose records are unreadable refuses nothing: it is named, and what it bought stays ungraded."""
    graders: dict[_RowParts, _Grader] = {}
    named: dict[_RowParts, list[str]] = {}
    graded: set[str] = set()
    scales: set[tuple[str, int]] = set()
    walk = stores.campaigns.walk_campaigns(lifecycle="all")
    for campaign_id in (campaign.campaign_id for campaign in walk.foldable):
        if (read := walk.read(campaign_id, partial(_campaign_made, stores, campaign_id, answers))) is None:
            continue
        made, bought, judged_on = read
        graders |= made
        for reads in made:
            named.setdefault(reads, []).append(campaign_id)
        graded |= bought
        scales |= judged_on
    if len(named) > 1:
        under = {graders[reads].evaluator.id: ids for reads, ids in named.items()}
        said = "; ".join(f"{evaluator_id} graded {', '.join(ids)}" for evaluator_id, ids in under.items())
        raise ConflictError(
            f"Dataset {name!r} holds measurements of campaigns graded under {len(under)} evaluators, which no one "
            f"log reads: {said}. Read one campaign's log (scope=campaign).",
            code="log_criteria_differ",
            details={"dataset_name": name, "campaigns_by_evaluator": under},
        )
    return _Makers(
        next(iter(graders.values()), None),
        frozenset(graded),
        sorted(scales),
        {cid: fault.code for cid, fault in walk.unreadable.items()},
    )


def _dataset_view(stores: Stores, name: str, bank: Bank, scales: list[tuple[str, int]]) -> HardSamples:
    """The scale of the campaigns' one composite part, fitted only where they share its threshold too."""
    composites, thresholds = {part for part, _ in scales}, tuple(n_min for _, n_min in scales)
    if len(composites) != 1:
        lack: RulerLack = "composites_differ" if composites else "not_fitted"
        return build_hard_samples((), lack, frontier=None, slots=bank.position_of, cycle_id=None)
    scope = RulerScope(part=composites.pop(), dataset=name)
    reach = RulerReach(version=stores.ruler.version(), own=None)

    def build() -> HardSamples:
        observations = [
            Observation(address, key, y)
            for address, key, y in stores.ruler.rows(scope, reach)
            if key in bank.position_of
        ]
        ruler: DeltaRuler | RulerLack = "thresholds_differ"
        if len(thresholds) == 1:
            # No election reads this scale, so it judges no one.
            ruler = judging_ruler(stores.ruler, scope, reach, (), n_min=thresholds[0]).ruler or "not_fitted"
        return build_hard_samples(observations, ruler, frontier=None, slots=bank.position_of, cycle_id=None)

    key = ("dataset_hard_samples", stores.ruler.path, scope, bank.dataset_hash, thresholds)
    return derived(key, of=[stores.ruler.path], sig=reach.version, compute=build)


@dataclass(frozen=True)
class _ScopeRead:
    """All a scope holds, before a filter or a page: *measured* is a sample with a GRADED cell in it, never a δ entry,
    which forks inherit."""

    bank: Bank
    positions: Mapping[str, int]
    view: HardSamples
    # Each column by its key, in order.
    columns: dict[str, CellCandidate]
    cells: list[ScopeCell]
    measured: set[str]
    order: HardSampleOrder
    # Each evaluator the cells were graded under, by its `CellCandidate.graded_at`, newest first.
    graders: dict[str, _Grader]
    # A dataset's cells no maker grades, which no row shows, and the campaigns it could not read.
    unclaimed: int
    unreadable: dict[str, str]

    def individual(self, row: CellRow) -> str:
        """Who was asked, whichever of its columns *row* stands in."""
        column = self.columns[row.candidate]
        return column.candidate_id or column.key


def _scope_read(cells: CellsScope, *, order: HardSampleOrder | None, round: int | None) -> _ScopeRead:
    """A cycle reads off its records, each round's graded as it closed (`_line_graders`); a dataset, which no campaign
    scopes, under its measurements' makers."""
    art_store, hop = cells.art_store, cells.hop
    if hop is None:
        bank = _dataset_bank(cells.stores, runnable_definition(resolve_dataset(cells.stores.dataset_roots, cells.name)))
        with scoped(memory=OpenAt()):
            populations = [
                (entry, load_population(art_store, entry, bank)) for entry in list_populations(art_store, bank)
            ]
        makers = _dataset_makers(art_store, cells.name, {a.answer for _, answers in populations for a in answers})
        positions = bank.position_of
        graders = {} if makers.grader is None else {makers.grader.address: makers.grader}
        view = _dataset_view(art_store, cells.name, bank, makers.scales)
        unreadable = makers.unreadable
        columns, held, unclaimed = _dataset_cells(art_store, populations, makers, positions)
        rows = held if round is None else []
        # A scope with no stamped ability is ranked by difficulty, whatever any campaign's display config says.
        order = order or "difficulty"
    else:
        moment = (
            None if cells.at is None else Moment(CycleLayout(cycle_dir_for(art_store.base_dir, hop)).ledger, cells.at)
        )
        at = art_store.campaigns.campaign_cycle(hop)
        reader = _Grader(resolved(art_store, at).evaluator, hop, art_store.campaigns.subject(hop).address)
        config = cycle_config(art_store, at).config
        drawn = drawn_partition(art_store.campaigns, hop)
        bank = drawn_bank(cells.stores, drawn)
        positions = {bank.samples[slot].key: slot for slot in drawn.bank_ids}
        view = cycle_hard_samples(art_store, hop, closed_rounds(art_store, hop, reader.evaluator, moment=None), config)
        graders, columns, held, rows = _cycle_cells(art_store, reader, positions, moment, round)
        unclaimed, unreadable = 0, {}
        order = order or config.hard_sample_order
    return _ScopeRead(
        bank=bank,
        positions=positions,
        view=view,
        columns=columns,
        cells=rows,
        measured={cell.key for c, cell in held if c.fitness is not None},
        order=order,
        graders=graders,
        unclaimed=unclaimed,
        unreadable=unreadable,
    )


def _cycle_cells(
    stores: Stores, reader: _Grader, wanted: Mapping[str, int], moment: Moment | None, round: int | None
) -> tuple[dict[str, _Grader], dict[str, CellCandidate], list[ScopeCell], list[ScopeCell]]:
    """The line's graders (`_line_graders`, *reader* its own cycle's), then its columns: an INDIVIDUAL under one of
    them, named by the arm it first was, so one a later round carried is served once per evaluator its cells were
    graded on; its cells over the line, then those *round* (else the line) filed."""
    cycle_dir = cycle_dir_for(stores.base_dir, reader.at)
    walks = line_walks(cycle_dir, moment=moment)
    standing = read_line(cycle_dir, STANDING_ROUNDS, moment=moment)
    rounds = {rnd for rnd, _ in standing.arms} | {walk.round for held in walks.values() for walk in held}
    graded = _line_graders(stores, reader, standing, rounds, moment)
    graders = {g.address: g for g in (reader, *graded.values())}
    columns: dict[str, CellCandidate] = {}
    cells: list[ScopeCell] = []
    own: list[ScopeCell] = []
    for (round_no, arm_key), arm in standing.arms.items():
        state = arm.state
        if state.invalid:
            continue
        name, individual_id, walked = arm_name(arm_key, state, round_no), state.individual.id, graded[round_no]
        if round_no == round:
            closed = standing.rounds.get(round_no)
            filed = arm.rows.addresses() if closed is None else closed.cells.get(arm_key, [])
            unanswered = () if closed is None else closed.unanswered.get(arm_key, ())
            sheet = walked_rows(stores, filed, walked.evaluator, unanswered).standing()
            own += _scope_cells(sheet, walked.facts, f"{walked.at.cycle_id}/{individual_id}", wanted)
        live = isinstance(state, Proposed | Measuring)
        for grader in sorted(graders.values(), key=lambda g: g is not walked):
            key = f"{grader.at.cycle_id}/{individual_id}"
            if (column := columns.get(key)) is not None:
                columns[key] = column.model_copy(update={"live": column.live or live})
                continue
            held = [walk for walk in walks.get(individual_id, ()) if graded[walk.round] is grader]
            if not held and grader is not walked:
                continue
            again = [rnd for rnd, g in graded.items() if g is grader and not g.fault and rnd > name.round]
            late = again and graded.get(name.round, grader) is not grader
            columns[key] = CellCandidate(
                key=key,
                label=f"{name.label} · graded from round {min(again)}" if late else str(name.label),
                candidate_id=individual_id,
                round=round_no,
                cycle_id=reader.at.cycle_id,
                live=live,
                graded_at=grader.address,
            )
            sheet = walks_sheet(stores, held, grader.evaluator, RoleScope.REPORT)
            cells += _scope_cells(sheet, grader.facts, key, wanted)
    return graders, columns, cells, cells if round is None else own


def _dataset_cells(
    stores: Stores,
    populations: list[tuple[ArchiveEntry, list[FiledAnswer]]],
    makers: _Makers,
    wanted: Mapping[str, int],
) -> tuple[dict[str, CellCandidate], list[ScopeCell], int]:
    """A column is a CONFIGURATION's population: the archive names no individual or walk, so no ``RoleScope``.
    Beside the columns, how many filed cells no criterion grades. A population's sheet is graded once
    per criterion and set of its makers' answers (an answer's cell never moves under its address)."""
    columns: dict[str, CellCandidate] = {}
    cells: list[ScopeCell] = []
    ungraded = 0
    for entry, answers in populations:
        key = entry.config_key
        ungraded += sum(a.cell.sample_key in wanted and a.answer not in makers.graded for a in answers)
        made = [a for a in answers if a.answer in makers.graded]
        if (grader := makers.grader) is None or not made:
            continue
        evaluator = grader.evaluator
        sheet = derived(
            ("dataset_sheet", stores.base_dir, key, evaluator.id),
            of=stores.archive.cell_paths(a.answer for a in made),
            sig=frozenset(a.answer for a in made),
            # Rejoined where a part reads what a compaction moved (`Evaluator.reads_cold`): only such a grade pays.
            compute=partial(
                evaluator.sheet, ((stores.archive.whole(a) if evaluator.reads_cold else a).cell for a in made)
            ),
            awaits=CellSheet.awaits,
            replies=stores.evaluator_reuse.signature,
        )
        if not sheet:
            continue
        columns[key] = CellCandidate(
            key=key, label=f"{entry.name} {key[:8]}", created_at=entry.created_at, graded_at=grader.address
        )
        cells += _scope_cells(sheet, evaluator.facts, key, wanted)
    return columns, cells, ungraded


def _sorted_by(
    role: RoleWord, reader: Evaluator | None, graded: list[ScopeCell], scope: _ScopeRead
) -> tuple[dict[str, list[ScopeCell]], list[ScopeCell]]:
    """*graded* sorted once for *role*, which no level joins two parts of: by sample, the cells its part in *reader*
    graded, an individual's one its newest grader's; and those an earlier part did."""
    part = None if reader is None else reader.role(role).id
    by_grader: dict[str, list[ScopeCell]] = {at: [] for at in scope.graders}
    for c in graded:
        by_grader[scope.columns[c[0].candidate].graded_at].append(c)
    page: dict[str, dict[str, ScopeCell]] = {}
    earlier: list[ScopeCell] = []
    for at, held in by_grader.items():
        if scope.graders[at].evaluator.role(role).id != part:
            earlier += held
            continue
        for c in held:
            page.setdefault(c[1].key, {}).setdefault(scope.individual(c[0]), c)
    return {key: [*cells.values()] for key, cells in page.items()}, earlier


def _level(cells: list[ScopeCell], reader: Evaluator | None) -> float | None:
    """The fitness level of *cells*, each graded on *reader*'s part, pooled by column."""
    if reader is None:
        return None
    columns: dict[str, list[GradedCell]] = {}
    for row, cell in cells:
        columns.setdefault(row.candidate, []).append(cell)
    held = role_level("fitness", *map(reader.graded, columns.values()), banded=False)
    return None if held is None or not held.n else held.value


def measurement_log(
    cells: CellsScope,
    *,
    limit: int,
    max_unmeasured: int | None,
    order: HardSampleOrder | None,
    candidate_id: str | None,
    round: int | None,
    status: SampleStatus | None,
) -> CellsResponse:
    """A cycle scope's ``at`` replays its ledger to that line, under the ranking as it stands NOW. Counts and means are
    of all that was asked for, whatever samples the page holds, every level under ONE evaluator: the newest that graded
    any of it."""
    scope = _scope_read(cells, order=order, round=round)
    slot = {key: i for i, key in enumerate(scope.columns)}
    kept = [
        (c, cell)
        for c, cell in scope.cells
        if (candidate_id is None or scope.columns[c.candidate].candidate_id == candidate_id)
        and (status is None or c.status == status)
    ]
    # Stable, so the walk order inside a candidate survives.
    kept.sort(key=lambda c: slot[c[0].candidate])
    ranked_by, ranking = rank_hard_samples(scope.view, scope.positions, measured=scope.measured, order=scope.order)
    # The position in the UNFILTERED ranking.
    rank_of = {key: i for i, key in enumerate(ranking, 1)}
    asked, candidates = ranking, [*scope.columns.values()]
    if candidate_id is not None or round is not None or status is not None:
        held, keys = {c.candidate for c, _ in kept}, {cell.key for _, cell in kept}
        asked, candidates = [key for key in ranking if key in keys], [c for c in candidates if c.key in held]

    graded = [c for c in kept if c[0].fitness is not None]
    graded_at = {scope.columns[c.candidate].graded_at for c, _ in graded}
    reader = next((g.evaluator for at, g in scope.graders.items() if at in graded_at or not graded_at), None)
    unit = None if reader is None else reader.role("fitness").unit
    levelled, parted = _sorted_by("fitness", reader, graded, scope)
    hits, earlier = _sorted_by("hit", reader, graded, scope)
    marked_earlier = {cell.key for _, cell in earlier}
    # One an individual, as the sort above counts: the grades of two evaluators are two rows of one ask.
    asked_of = Counter(key for key, _ in {(cell.key, scope.individual(c)) for c, cell in kept})
    # A cell its campaign's gone evaluator left ungraded is a row.
    faults = [
        (g.at.campaign_id, g.fault) for c, _ in kept if (g := scope.graders[scope.columns[c.candidate].graded_at]).fault
    ]

    def _item(key: str) -> DatasetItem:
        value = _level(levelled.get(key, []), reader)
        hit = "" if reader is None else reader.part("hit")
        spread = [
            (c.fitness, cell.value(hit)) for c, cell in hits.get(key, []) if c.fitness is not None and cell.scored(hit)
        ]
        sample = scope.bank.samples[scope.positions[key]]
        on_ruler = scope.view.difficulty(key)
        return DatasetItem(
            position=scope.positions[key],
            sample_key=key,
            query=sample.query,
            ground_truth=sample.ground_truth,
            hard_sample_rank=rank_of[key],
            delta_label=on_ruler.label,
            delta=on_ruler.delta,
            delta_se=on_ruler.delta_se,
            pick_score=on_ruler.pick_score,
            n_measured=len(levelled.get(key, [])),
            n_asked=asked_of[key],
            mean_fitness=value,
            mean_fitness_text=None if value is None or unit is None else level_text(value, unit),
            hit_spread="parted" if not spread and key in marked_earlier else hit_spread(spread),
        )

    items = [_item(key) for key in asked]
    spreads = Counter(item.hit_spread for item in items)
    # The ranking trails every unmeasured sample.
    capped = None if max_unmeasured is None else sum(key in scope.measured for key in asked) + max_unmeasured
    samples = items[:capped][:limit]
    shown = {item.position for item in samples}
    pooled = [c for held in levelled.values() for c in held]
    return CellsResponse(
        name=cells.name,
        scope=cells.scope,
        order=ranked_by,
        ruler=scope.view.ruler,
        unit=unit,
        samples=samples,
        hit_spreads=[
            SpreadCount(spread=s, n=spreads[s]) for s in HIT_SPREAD_LABELS if s != "unmeasured" and spreads[s]
        ],
        measured_samples=len(items) - spreads["unmeasured"],
        unmeasured_samples=spreads["unmeasured"],
        candidates=candidates,
        cells=[c for c, _ in kept if c.position in shown],
        total_measurements=len(graded),
        parted_measurements=len(parted),
        ungraded_measurements=scope.unclaimed + len(faults),
        unreadable_campaigns=scope.unreadable | {campaign_id: fault.code for campaign_id, fault in faults},
        mean_fitness=_level(pooled, reader),
    )

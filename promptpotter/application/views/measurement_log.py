"""The measurement log and one cell opened; a cell is read from ONE place, the archive, and graded per read."""

from collections import Counter
from collections.abc import Collection, Mapping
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
from promptpotter.domain.archive_row import ArchiveEntry, FiledAnswer
from promptpotter.domain.arms import Measuring, Proposed, arm_name
from promptpotter.domain.bank import Bank, Sample
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cell_rows import (
    Cell,
    CellCandidate,
    CellRow,
    CellSpan,
    CellsResponse,
    DatasetItem,
    HardSampleOrder,
    HardSamples,
    HeatmapScope,
    hit_spread,
)
from promptpotter.domain.cycle_paths import CycleHop, Subject, decode_cycle_path, encode_cycle_path
from promptpotter.domain.cycle_state import BOUGHT_ANSWERS, OWN_ROUNDS, STANDING_ROUNDS
from promptpotter.domain.dashboard_rows import sample_status
from promptpotter.domain.evaluator import Evaluator, role_ids
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.paired_reading import level_text
from promptpotter.domain.pipeline_params import NodeCall
from promptpotter.domain.records.partition import PartitionRecord
from promptpotter.domain.round import Round
from promptpotter.domain.ruler import RulerReach, RulerScope
from promptpotter.domain.scoring import (
    NO_CELLS,
    CellSheet,
    EvaluatorFacts,
    GradedCell,
    PipelineData,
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
from promptpotter.shared.errors import BadRequestError, ConflictError, NotFoundError, OperatorInputError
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


def _row_cell(cell: GradedCell, evaluator: EvaluatorFacts, *, key: str, position: int) -> CellRow:
    facts = cell.facts
    fitness = _fitness(cell, evaluator)
    if facts.answer is None:
        raise KeyError(f"the cell of sample {facts.sample_key} names no archive answer")
    return CellRow(
        position=position,
        answer=facts.answer,
        candidate=key,
        status=sample_status(cell, evaluator.graded_parts),
        fitness=fitness,
        fitness_text=None if fitness is None else level_text(fitness, evaluator.role("fitness").unit),
        cached=facts.cached,
        predicted=_trim(facts.predicted),
    )


def _scope_cells(sheet: CellSheet, key: str, wanted: Mapping[str, int]) -> list[ScopeCell]:
    held = (cell for cell in sheet if cell.key in wanted)
    return [(_row_cell(cell, sheet.evaluator, key=key, position=wanted[cell.key]), cell) for cell in held]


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
    own campaigns whose walk bought it (`buying_cycle`); where none did, it reads ungraded, with the reason."""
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
    elif (buyer := buying_cycle(stores, answer)) is not None:
        leaf, hop = stores, buyer
    else:
        why = "it was opened with no run named, and no campaign of this account's own list bought it"
        return _assemble(described, filed, position, why)
    evaluator = resolved(leaf, leaf.campaigns.campaign_cycle(hop)).evaluator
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


def _drawn_rows(cells: CellsScope, drawn: PartitionRecord, slots: list[int]) -> dict[int, Sample]:
    """A cycle reads the bank it DREW, by hash, and only the rows a page shows."""
    rows = cells.stores.tenant_datasets.rows(drawn.dataset_hash, slots)
    if rows is None:
        raise ConflictError(
            f"This campaign drew its samples from a bank no longer held ({drawn.dataset_hash}).",
            code="campaign_roster_unreadable",
            details={"dataset_name": cells.name, "dataset_hash": drawn.dataset_hash},
        )
    return rows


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
        None if judging is None else judging.ruler,
        frontier=None if judging is None else judging.frontier(cells),
        slots=bank.position_of,
        cycle_id=hop.cycle_id,
    )


class _Grader(NamedTuple):
    """One evaluator of a scope, the cycle it is read off and the first round it graded."""

    evaluator: Evaluator
    at: CycleHop
    start: int


def _line_graders(stores: Stores, hop: CycleHop, moment: Moment | None) -> list[_Grader]:
    """Who graded *hop*'s rounds, oldest first: a round closed on the evaluator of the cycle that ran it, so one a fork
    kept reads under its parent's wherever a role's part is another there."""

    def grader(at: CycleHop, moment: Moment | None) -> _Grader:
        entered = stores.campaigns.read(at, OWN_ROUNDS, moment=moment).entered
        return _Grader(resolved(stores, stores.campaigns.campaign_cycle(at)).evaluator, at, entered or 0)

    graders = [below := grader(hop, moment)]
    while below.start and (index := stores.campaigns.load(below.at, moment=None)) and (up := index.parent_cycle_id):
        below = grader(CycleHop(campaign_id=hop.campaign_id, cycle_id=up), None)
        oldest = graders[0]
        if role_ids(below.evaluator.facts) == role_ids(oldest.evaluator.facts):
            graders[0] = oldest._replace(start=min(oldest.start, below.start))
        else:
            graders.insert(0, below)
    return graders


class _Makers(NamedTuple):
    """A dataset scope's grading: it holds no criterion of its own, so each measurement reads under its maker's,
    the cycle whose own walk bought it (`BOUGHT_ANSWERS`, its ledger's; the archive names no filer)."""

    # The one evaluator those cycles grade under, read off one of them; ``None`` where none bought an answer.
    grader: _Grader | None
    # The answers a campaign under it bought: every other one reads ungraded, never under the definition's.
    graded: frozenset[str]
    # Each `elimination_n_min` a cycle of those campaigns that bought answers runs on, sorted.
    scale_thresholds: tuple[int, ...]
    # Each campaign whose records could not be read, to its refusal code: what it bought is graded by no one.
    unreadable: dict[str, str]


def _campaign_made(
    stores: Stores, campaign_id: str, answers: Collection[str]
) -> tuple[dict[str, tuple[CycleHop, Evaluator]], set[str], set[int]]:
    """What one campaign made of *answers*: the answers its cycles bought, and each buying cycle's own evaluator, by
    its id beside a cycle it grades, and `elimination_n_min` (a fork's start may override its root's)."""
    campaigns = stores.campaigns
    hops = campaigns.campaign_cycle_hops(campaign_id)
    buying = {hop: held for hop in hops if (held := campaigns.read(hop, BOUGHT_ANSWERS).intersection(answers))}
    cycles = [campaigns.campaign_cycle(hop) for hop in buying]
    evaluators = {(evaluator := resolved(stores, at).evaluator).id: (at.hop, evaluator) for at in cycles}
    thresholds = {cycle_config(stores, at).config.optimization.elimination_n_min for at in cycles}
    return evaluators, set().union(*buying.values()), thresholds


def _dataset_makers(stores: Stores, name: str, answers: Collection[str]) -> _Makers:
    """Cycles graded under different evaluators refuse, one campaign's among them: no rule picks one, and a campaign
    scope reads each. A campaign whose records are unreadable refuses nothing: it is named, and what it bought stays ungraded."""
    evaluators: dict[str, tuple[CycleHop, Evaluator]] = {}
    under: dict[str, list[str]] = {}
    graded: set[str] = set()
    thresholds: set[int] = set()
    walk = stores.campaigns.walk_campaigns(lifecycle="all")
    for campaign_id in (campaign.campaign_id for campaign in walk.foldable):
        if (read := walk.read(campaign_id, partial(_campaign_made, stores, campaign_id, answers))) is None:
            continue
        made, bought, n_mins = read
        evaluators |= made
        for evaluator_id in made:
            under.setdefault(evaluator_id, []).append(campaign_id)
        graded |= bought
        thresholds |= n_mins
    if len(under) > 1:
        said = "; ".join(f"{evaluator_id} graded {', '.join(ids)}" for evaluator_id, ids in under.items())
        raise ConflictError(
            f"Dataset {name!r} holds measurements of campaigns graded under {len(under)} evaluators, which no one "
            f"log reads: {said}. Read one campaign's log (scope=campaign).",
            code="log_criteria_differ",
            details={"dataset_name": name, "campaigns_by_evaluator": under},
        )
    grader = next((_Grader(evaluator, at, 0) for at, evaluator in evaluators.values()), None)
    return _Makers(
        grader,
        frozenset(graded),
        tuple(sorted(thresholds)),
        {cid: fault.code for cid, fault in walk.unreadable.items()},
    )


def _dataset_view(stores: Stores, name: str, bank: Bank, makers: _Makers) -> HardSamples:
    """The scale of the campaigns' one evaluator, fitted only where they share its threshold too."""
    thresholds = makers.scale_thresholds
    if makers.grader is None:
        return build_hard_samples((), None, frontier=None, slots=bank.position_of, cycle_id=None)
    scope = RulerScope(part=makers.grader.evaluator.role("composite").id, dataset=name)
    reach = RulerReach(version=stores.ruler.version(), own=None)

    def build() -> HardSamples:
        observations = [
            Observation(address, key, y)
            for address, key, y in stores.ruler.rows(scope, reach)
            if key in bank.position_of
        ]
        ruler = None
        if len(thresholds) == 1:
            # No election reads this scale, so it judges no one.
            ruler = judging_ruler(stores.ruler, scope, reach, (), n_min=thresholds[0]).ruler
        return build_hard_samples(observations, ruler, frontier=None, slots=bank.position_of, cycle_id=None)

    key = ("dataset_hard_samples", stores.ruler.path, scope, bank.dataset_hash, thresholds)
    return derived(key, of=[stores.ruler.path], sig=reach.version, compute=build)


def _trim_unmeasured(order: list[int], measured: set[int], cap: int | None) -> list[int]:
    if cap is None:
        return list(order)
    kept_unmeasured = 0
    out: list[int] = []
    for sid in order:
        if sid in measured:
            out.append(sid)
        elif kept_unmeasured < cap:
            out.append(sid)
            kept_unmeasured += 1
    return out


@dataclass(frozen=True)
class _LeaderboardPage:
    shown: dict[int, Sample]
    view: HardSamples
    candidates: list[CellCandidate]
    cells: list[ScopeCell]
    order: HardSampleOrder
    ranked: list[int]
    """Page positions in served order; index + 1 IS each row's ``hard_sample_rank``."""
    # Each evaluator the cells were graded under, oldest first, and the one each column names.
    graders: list[_Grader]
    graded_by: dict[str, _Grader]
    ungraded: int
    scale_thresholds: tuple[int, ...]
    unreadable: dict[str, str]


def _selected(view: HardSamples, members: Collection[int], max_unmeasured: int | None, limit: int) -> list[int]:
    in_view = [view.positions[k] for k in view.ranked_keys if view.positions[k] in members]
    selection = in_view + sorted(set(members).difference(in_view))
    return _trim_unmeasured(selection, set(in_view), max_unmeasured)[:limit]


def _leaderboard_page(
    cells: CellsScope, *, limit: int, max_unmeasured: int | None, order: HardSampleOrder | None, round: int | None
) -> _LeaderboardPage:
    """*Measured* is a GRADED cell in this scope, never a δ entry, which forks inherit. A cycle reads off its
    records, each round's graded as it closed (`_line_graders`); a dataset, which no campaign scopes, under its measurements' makers."""
    art_store, hop = cells.art_store, cells.hop
    if hop is None:
        bank = _dataset_bank(cells.stores, runnable_definition(resolve_dataset(cells.stores.dataset_roots, cells.name)))
        with scoped(memory=OpenAt()):
            populations = [
                (entry, load_population(art_store, entry, bank)) for entry in list_populations(art_store, bank)
            ]
        makers = _dataset_makers(art_store, cells.name, {a.answer for _, answers in populations for a in answers})
        thresholds, unreadable = makers.scale_thresholds, makers.unreadable
        graders = [] if makers.grader is None else [makers.grader]
        view = _dataset_view(art_store, cells.name, bank, makers)
        selected = _selected(view, range(len(bank.samples)), max_unmeasured, limit)
        shown = {sid: bank.samples[sid] for sid in selected}
        wanted = {shown[sid].key: sid for sid in selected}
        candidates, ranked_on, ungraded = _dataset_cells(art_store, populations, makers, wanted)
        graded_by = {c.key: grader for c in candidates for grader in graders}
        rows = ranked_on if round is None else []
        # A scope with no stamped ability is ranked by difficulty, whatever any campaign's display config says.
        order = order or "difficulty"
    else:
        moment = (
            None if cells.at is None else Moment(CycleLayout(cycle_dir_for(art_store.base_dir, hop)).ledger, cells.at)
        )
        graders = _line_graders(art_store, hop, moment)
        config = cycle_config(art_store, art_store.campaigns.campaign_cycle(hop)).config
        drawn = drawn_partition(art_store.campaigns, hop)
        rounds = closed_rounds(art_store, hop, graders[-1].evaluator, moment=None)
        view = cycle_hard_samples(art_store, hop, rounds, config)
        selected = _selected(view, drawn.bank_ids, max_unmeasured, limit)
        shown = _drawn_rows(cells, drawn, selected)
        wanted = {shown[sid].key: sid for sid in selected}
        columns, ranked_on, rows = _cycle_cells(art_store, hop, graders, wanted, moment, round)
        candidates, graded_by = [c for c, _ in columns], {c.key: grader for c, grader in columns}
        ungraded, thresholds, unreadable = 0, (config.optimization.elimination_n_min,), {}
        order = order or config.hard_sample_order

    sorted_by, ranked = rank_hard_samples(
        view, wanted, measured={shown[c.position].key for c, _ in ranked_on if c.fitness is not None}, order=order
    )
    return _LeaderboardPage(
        shown=shown,
        view=view,
        candidates=candidates,
        cells=rows,
        order=sorted_by,
        ranked=[wanted[key] for key in ranked],
        graders=graders,
        graded_by=graded_by,
        ungraded=ungraded,
        scale_thresholds=thresholds,
        unreadable=unreadable,
    )


def _cycle_cells(
    stores: Stores,
    hop: CycleHop,
    graders: list[_Grader],
    wanted: Mapping[str, int],
    moment: Moment | None,
    round: int | None,
) -> tuple[list[tuple[CellCandidate, _Grader]], list[ScopeCell], list[ScopeCell]]:
    """A column is an INDIVIDUAL under one of *graders*, named by the arm it first was, so one a later round carried is
    served once per evaluator its cells were graded on; its cells over the line, then those *round* filed as it read them
    (the line's where none is asked)."""
    cycle_dir = cycle_dir_for(stores.base_dir, hop)

    def grader_of(rnd: int) -> _Grader:
        return next(g for g in reversed(graders) if g.start <= rnd or g is graders[0])

    walks = line_walks(cycle_dir, moment=moment)
    standing = read_line(cycle_dir, STANDING_ROUNDS, moment=moment)
    columns: dict[str, tuple[CellCandidate, _Grader]] = {}
    cells: list[ScopeCell] = []
    own: list[ScopeCell] = []
    for (round_no, arm_key), arm in standing.arms.items():
        state = arm.state
        if state.invalid:
            continue
        name, individual_id, walked = arm_name(arm_key, state, round_no), state.individual.id, grader_of(round_no)
        if round_no == round:
            closed = standing.rounds.get(round_no)
            filed = arm.rows.addresses() if closed is None else closed.cells.get(arm_key, [])
            unanswered = () if closed is None else closed.unanswered.get(arm_key, ())
            sheet = walked_rows(stores, filed, walked.evaluator, unanswered).standing()
            own += _scope_cells(sheet, f"{walked.at.cycle_id}/{individual_id}", wanted)
        live = isinstance(state, Proposed | Measuring)
        for grader in graders:
            key = f"{grader.at.cycle_id}/{individual_id}"
            if key in columns:
                column = columns[key][0]
                columns[key] = column.model_copy(update={"live": column.live or live}), grader
                continue
            held = [walk for walk in walks.get(individual_id, ()) if grader_of(walk.round) is grader]
            if not held and grader is not walked:
                continue
            parted = (
                "" if grader is graders[0] or name.round >= grader.start else f" · graded from round {grader.start}"
            )
            column = CellCandidate(
                key=key,
                label=f"{name.label}{parted}",
                candidate_id=individual_id,
                round=round_no,
                cycle_id=hop.cycle_id,
                live=live,
                graded_at=encode_cycle_path((*stores.campaigns.inside, grader.at)),
            )
            columns[key] = column, grader
            cells += _scope_cells(walks_sheet(stores, held, grader.evaluator, RoleScope.REPORT), key, wanted)
    return list(columns.values()), cells, cells if round is None else own


def _dataset_cells(
    stores: Stores,
    populations: list[tuple[ArchiveEntry, list[FiledAnswer]]],
    makers: _Makers,
    wanted: Mapping[str, int],
) -> tuple[list[CellCandidate], list[ScopeCell], int]:
    """A column is a CONFIGURATION's population: the archive names no individual or walk, so no ``RoleScope``.
    Beside the columns, how many filed cells of the page no criterion grades. A population's sheet is graded once
    per criterion and set of its makers' answers (an answer's cell never moves under its address)."""
    candidates: list[CellCandidate] = []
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
        candidates.append(
            CellCandidate(
                key=key,
                label=f"{entry.name} {key[:8]}",
                created_at=entry.created_at,
                graded_at=encode_cycle_path((*stores.campaigns.inside, grader.at)),
            )
        )
        cells += _scope_cells(sheet, key, wanted)
    return candidates, cells, ungraded


class _Level(NamedTuple):
    """THE fold over a scope's cells: ``value`` pools each column's standing cells the newest evaluator that graded any
    did, its ``rows``; ``n`` counts every graded cell, ``parted`` those an earlier evaluator graded, in no level here."""

    value: float | None
    n: int
    parted: int
    rows: list[ScopeCell]
    evaluator: Evaluator | None


def _level(cells: list[ScopeCell], page: _LeaderboardPage) -> _Level:
    level = _Level(None, 0, 0, [], None)
    for grader in page.graders:
        rows = [c for c in cells if page.graded_by[c[0].candidate] is grader]
        columns: dict[str, list[GradedCell]] = {}
        for row, cell in rows:
            columns.setdefault(row.candidate, []).append(cell)
        held = role_level("fitness", *map(grader.evaluator.graded, columns.values()), banded=False)
        if held is not None and held.n:
            level = _Level(held.value, level.n + held.n, level.n, rows, grader.evaluator)
    return level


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
    """A cycle scope's ``at`` replays its ledger to that line, under the ranking as it stands NOW."""
    page = _leaderboard_page(cells, limit=limit, max_unmeasured=max_unmeasured, order=order, round=round)
    shown = page.shown

    individual_of = {c.key: c.candidate_id for c in page.candidates}
    kept = [
        (c, cell)
        for c, cell in page.cells
        if (candidate_id is None or individual_of.get(c.candidate) == candidate_id)
        and (status is None or c.status == status)
    ]
    rank_of = {sid: i for i, sid in enumerate(page.ranked)}
    cand_pos = {c.key: i for i, c in enumerate(page.candidates)}
    # Stable, so the walk order inside a candidate survives.
    kept.sort(key=lambda c: cand_pos[c[0].candidate])
    by_sample: dict[int, list[ScopeCell]] = {}
    for c in kept:
        by_sample.setdefault(c[0].position, []).append(c)

    filtered = candidate_id is not None or round is not None or status is not None
    ranked = [sid for sid in page.ranked if sid in by_sample] if filtered else page.ranked
    held = {c.candidate for c, _ in kept}
    candidates = [c for c in page.candidates if c.key in held] if filtered else page.candidates

    def _item(sid: int) -> DatasetItem:
        level = _level(by_sample.get(sid, []), page)
        hit = None if level.evaluator is None else level.evaluator.part("hit")
        graded = [
            (c.fitness, cell.value(hit))
            for c, cell in level.rows
            if c.fitness is not None and hit is not None and cell.scored(hit)
        ]
        sample = shown[sid]
        on_ruler = page.view.difficulty(sample.key)
        return DatasetItem(
            position=sid,
            sample_key=sample.key,
            query=sample.query,
            ground_truth=sample.ground_truth,
            # The position in the UNFILTERED ranking.
            hard_sample_rank=rank_of[sid] + 1,
            delta_label=on_ruler.label,
            delta=on_ruler.delta,
            delta_se=on_ruler.delta_se,
            pick_score=on_ruler.pick_score,
            n_measured=level.n,
            mean_fitness=level.value,
            mean_fitness_text=None
            if level.value is None or level.evaluator is None
            else level_text(level.value, level.evaluator.role("fitness").unit),
            hit_spread=hit_spread(graded),
        )

    level = _level(kept, page)
    reads = level.evaluator or (page.graders[-1].evaluator if page.graders else None)
    samples = [_item(sid) for sid in ranked]
    spreads = Counter(item.hit_spread for item in samples)
    return CellsResponse(
        name=cells.name,
        scope=cells.scope,
        order=page.order,
        ruler=page.view.ruler,
        unit=None if reads is None else reads.role("fitness").unit,
        samples=samples,
        never_hit=spreads["never"],
        partly_hit=spreads["partly"],
        always_hit=spreads["always"],
        measured_samples=len(samples) - spreads["unmeasured"],
        unmeasured_samples=spreads["unmeasured"],
        candidates=candidates,
        cells=[c for c, _ in kept],
        total_measurements=level.n,
        parted_measurements=level.parted,
        ungraded_measurements=page.ungraded,
        unreadable_campaigns=page.unreadable,
        scale_thresholds=list(page.scale_thresholds),
        mean_fitness=level.value,
    )

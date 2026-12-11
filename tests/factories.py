"""The builders both tiers use, and the session's: real models a fact bends by a parameter (an arm, a round, a cell
sheet, a cycle's result), the fact's own home (`workspace`, `fact_root`). A builder only edges share is
`edges/factories.py`'s; one a single file calls lives there."""

import shutil
import uuid
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from statistics import fmean
from typing import Any, NoReturn, cast

from offline_world import FakeBackend
from pydantic import Field

from promptpotter.application.datasets.authored import ConfigLayers
from promptpotter.application.inner.tasks import cell_optimizer
from promptpotter.application.optimizer_manifest import bench_choice, select_optimizer
from promptpotter.application.optimizers.potter.records import L1Readout, L2Memory, L3Memory, Ladder
from promptpotter.application.optimizers.race import PoBBKnobs
from promptpotter.application.scoring.formula.compiler import compile_scorer
from promptpotter.application.scoring.paired import grade_measurands, mean_lift
from promptpotter.config.paths import enter_home, install_datasets_root, optimizers_root
from promptpotter.config.settings import EnvBlock
from promptpotter.connectors.protocol import Connector, Endpoint, cell_envelope_of
from promptpotter.connectors.termnorm import termnorm_wire_adapter
from promptpotter.domain.archive_row import ArchiveEntry, Grading
from promptpotter.domain.arms import (
    ArmPosition,
    ArmState,
    Broken,
    Cut,
    CutKind,
    Eliminated,
    Elimination,
    Measured,
    Refused,
    Skipped,
    arm_end,
    degradation_reading,
)
from promptpotter.domain.bank import Sample
from promptpotter.domain.bench import (
    BENCH_HEADLINE,
    BenchCurve,
    BenchScore,
    LiftCost,
    LiveCycleRun,
    OwnLevel,
    bench_status,
)
from promptpotter.domain.campaign_config import CampaignConfig
from promptpotter.domain.cell_fold import ScoreSummary
from promptpotter.domain.cycle_result import CycleFinal, WallClock
from promptpotter.domain.failures import NurseOwner, RuntimeFailure, ValidationFailure, ValidationReason
from promptpotter.domain.l4.cells import InnerCell, InnerCells, Seat
from promptpotter.domain.opt_search_point import IndividualLineage, NodePrompt, OptSearchPoint, Variation, VariationMode
from promptpotter.domain.optimizer_state import Critique, OptimizerState
from promptpotter.domain.optimizer_template import PROMPT_FIELDS
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ArmKey, Estimate, ReadingState, RoundArm, UnreadPair
from promptpotter.domain.phases import StopReason
from promptpotter.domain.pipeline_params import NodeCall, NodeChain, PipelineParams
from promptpotter.domain.pipeline_schema import (
    NodeKind,
    NodePromptInfo,
    NodeRole,
    ObservationMapping,
    PipelineNode,
    PipelineSchema,
    config_key,
)
from promptpotter.domain.pool import BlockPool, DemoPool
from promptpotter.domain.records import CycleRecord
from promptpotter.domain.records.money import Bill, CallPrice, PriceRead, ReplayPart, TokenUsageRecord
from promptpotter.domain.round import Election, Round, RoundRows
from promptpotter.domain.round_ending import RoundEnding
from promptpotter.domain.round_health import DegradationHealth
from promptpotter.domain.ruler import AbilityReading, LevelSeries, RulerScope, RulerStamp, ThetaCaveat, flat_ruler_id
from promptpotter.domain.run_standing import LiftLevels, RoundClocks
from promptpotter.domain.scoring import CellSheet, GradedCell, MeasuredCell, Scorer, WalkedCell
from promptpotter.domain.spend import TokenUsageKind
from promptpotter.domain.spend_rollup import SpendBucket, SpendRollup
from promptpotter.domain.stop import CycleResult, RunEnd
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.store.file_kinds import ledger_line
from promptpotter.infrastructure.store.measurement_archive import MeasurementArchive
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.identity import IdentityContext, default_identity
from promptpotter.shared.measurement_context import MeasurementRole

# The call target a campaign editing no optimizer runs on, for a choice laying an overlay.
BENCH_TARGET = bench_choice("potter").call_target


def ledger_records(ledger: CycleEventLog | Path) -> list[CycleRecord]:
    """A ledger file's own records, in line order; a fork's prefix is `read_model.py::fork_chain`'s."""
    path = ledger.path if isinstance(ledger, CycleEventLog) else ledger
    lines = path.read_bytes().splitlines() if path.exists() else []
    return [ledger_line(line) for line in lines if line.strip()]


# Two labels on purpose: with as many truths as rows, no constant answerer is detectable.
_TRUTH = ["TRUE", "FALSE", "TRUE", "FALSE"]


def prompted(node: str = "solve", **fields: str) -> OptSearchPoint:
    """An individual setting *fields* on one prompt node and nothing else."""
    return OptSearchPoint(prompts={node: NodePrompt(fields=fields)})


def refused_by(writer: VariationMode) -> NoReturn:
    """Raises the refusal of an individual *writer* wrote, setting a field its node takes from no one,
    as its render refuses it (`OptSearchPoint.fields_of`)."""
    node = PipelineNode(
        name="rank",
        kind=NodeKind.LLM,
        role=NodeRole.RANKER,
        observation_mappings=[ObservationMapping(pipeline_key="ranking")],
        current_config=NodeCall(model="m"),
        tunes_llm=False,
    )
    wrote = Variation(node="operator" if writer == "operator" else "potter:l1_generate", mode=writer)
    point = prompted("rank", stray="text").model_copy(update={"lineage": IndividualLineage(variations=[wrote])})
    point.fields_of(node)
    raise AssertionError(f"guard: {writer}'s individual rendered")


def pipeline_schema(nodes: Sequence[PipelineNode], **fields: Any) -> PipelineSchema:
    return PipelineSchema(declared_nodes=list(nodes), pipelines={"default": [n.name for n in nodes]}, **fields)


def measurement(
    sample_id: int, fitness: float | None = 1.0, *, objective: float | None = None, **wire: Any
) -> GradedCell:
    """``wire`` bends any key of the cell's record; an ungraded cell is ``fitness=None``. Its
    ``sample_key`` is the slot spelled as a string unless *wire* names one."""
    grade = (
        {}
        if fitness is None
        else {"fitness": fitness, "objective": round(fitness * 0.6, 6) if objective is None else objective}
    )
    return GradedCell.from_wire({"sample_key": str(sample_id), **grade, **wire})


def measurements(grades: Sequence[float], sample_ids: Sequence[int] | None = None, **wire: Any) -> list[GradedCell]:
    ids = range(len(grades)) if sample_ids is None else sample_ids
    return [measurement(sid, g, **wire) for sid, g in zip(ids, grades, strict=True)]


def sheet(cells: Iterable[GradedCell], scorer_id: str = "test") -> CellSheet:
    """Each cell under the grade it already carries, by a scorer known by its id alone, which
    declares what every scorer does (`hit`) on a score; a fact holding its scorer reads
    `scorer.graded`."""
    return CellSheet(scorer_id, frozenset({"hit"}), "score", tuple(cells))


def score_summary(
    *, fitness: float = 0.5, composite_fitness: float | None = None, total: int = 4, walked: int | None = None
) -> ScoreSummary:
    return ScoreSummary(
        total=total,
        fitness=fitness,
        composite_fitness=fitness if composite_fitness is None else composite_fitness,
        fitness_unit="rate",
        fitness_terms=[],
        deprecated=0,
        degraded=0,
        recall_at={},
        field_accuracy={},
        walked=total if walked is None else walked,
        cached=0,
        evaluators={},
        fitness_band=Estimate(value=fitness, ci_lo=None, ci_hi=None, n=total, se=None, unit="rate", form="level"),
        tokens=None,
    )


def arm_state(
    name: str = "c0",
    *,
    position: ArmPosition | None = None,
    total: int = 4,
    cut: CutKind | None = None,
    invalid_reason: ValidationReason | None = None,
    locked_in: bool = False,
    elimination: dict[str, Any] | None = None,
    filed: ArchiveEntry | None = None,
    **overrides: Any,
) -> Cut | Measured:
    """A concluded arm whose individual is named by *name*; ``position=None`` is a reference arm, a
    round-0 position the origin. *filed* is the entry its cells are filed under, else *name* ids it."""
    failures = [ValidationFailure(axis="prompt_fields", value="", reason=invalid_reason)] if invalid_reason else []
    role = (
        MeasurementRole.ADOPTED
        if position is None
        else MeasurementRole.ORIGIN
        if position.round == 0
        else MeasurementRole.PANEL
    )
    fields: dict[str, Any] = {
        "role": role,
        "position": position,
        "individual": prompted(instruction=name),
        "validation_failures": failures,
        "sp_hash": name if filed is None else filed.prompt_fields_id,
        "config_key": name if filed is None else filed.config_key,
        "resolved_params": {},
        "expected_samples": total,
        "walk": 0,
    } | overrides
    settled = Elimination(reason="pobb", context=elimination or {})
    if invalid_reason:
        return Cut(reason=None, **fields)
    match cut:
        case None:
            return Measured(locked_in=settled if locked_in else None, **fields)
        case "eliminated":
            return Cut(reason=Eliminated(elimination=settled), **fields)
        case "skipped":
            return Cut(reason=Skipped(depth=total), **fields)
        case "broken":
            failure = RuntimeFailure(
                source="degradation_check",
                dominant_warning="solve:empty",
                node="solve",
                degraded_rate=1.0,
                degraded_count=total,
                total_scored=total,
                observed=PipelineParams(),
                first_seen_round=0 if position is None else position.round,
                changes_description="",
                owner=NurseOwner.L1,
            )
            degradation = degradation_reading(
                source=failure.source,
                degraded_count=total,
                total_scored=total,
                warning_types={failure.dominant_warning: total},
                dominant_warning=failure.dominant_warning,
            )
            return Cut(reason=Broken(failure=failure, degradation=degradation), **fields)
        case "refused":
            return Cut(reason=Refused(parameter="reasoning_effort"), **fields)
        case "invalid":
            raise ValueError("an invalid arm is built by its `invalid_reason`")


class FakeEnv(EnvBlock, env_prefix="FAKE_"):
    ENDPOINTS: dict[str, str] = Field(default_factory=lambda: {"fake": f"http://{FakeBackend.AT}"})


_FAKE_ENV = FakeEnv()


def fake_connector(name: str = "fake", **declared: Any) -> Connector:
    """A `/matches` connector at the offline world's backend, host-paid and priced as TermNorm's."""
    return Connector(
        name,
        termnorm_wire_adapter,
        **{
            "endpoint": Endpoint(_FAKE_ENV),
            "cell_envelope_s": cell_envelope_of(600.0),
            "sent_spend_bound": None,
            "cells_priced": True,
            **declared,
        },
    )


def folder_of_rewrites(root: Root, changes: str = "{was}, reworded") -> Path:
    """`<home>/optimizers/mine/`, rows and no code: capo's, its two rewrites renamed `merge` and `reword`, each a
    `rewrite` row made of its own data (*changes* `reword`'s) and its own template."""
    shipped = (optimizers_root() / "capo" / "pipeline.yaml").read_text(encoding="utf-8")
    renamed = shipped.replace("capo_crossover", "merge").replace("capo_mutate", "reword")
    authored = renamed.replace("'{was}, rephrased'", repr(changes)).replace("Please rephrase the prompt", "Reword it")
    (folder := root.home / "optimizers" / "mine").mkdir(parents=True, exist_ok=True)
    (folder / "pipeline.yaml").write_text(authored, encoding="utf-8")
    return folder


def fact_root() -> Root:
    """This fact's data root, the suite's one door to it: the home `conftest.py::own_home` set,
    entered as a process's entry enters its own (`landing.py::entry_root`)."""
    enter_home((root := Root.from_env()).home)
    return root


def workspace(identity: IdentityContext | None = None) -> Stores:
    """The workspace at this fact's data root (`fact_root`); its install tier beside it, as a wheel's
    sits outside the data root."""
    root = fact_root()
    return build_stores(
        default_identity() if identity is None else identity,
        root=root,
        install_datasets_root=root.home.parent / "datasets",
    )


def scorer_of(
    per_sample: str = "label_match(predicted, ground_truth)",
    per_cell: str | None = None,
    *,
    verifier_graded: bool = False,
    two_valued_terms: frozenset[str] = frozenset(),
) -> Scorer:
    return compile_scorer(per_sample, per_cell, verifier_graded=verifier_graded, two_valued_terms=two_valued_terms)


LLM_ONLY: NodeChain = [("llm_only", NodeCall(model="X"))]


def filed_under(
    configs: NodeChain = LLM_ONLY, dataset_hash: str = "ds", *, prompt_fields_id: str = "pf"
) -> ArchiveEntry:
    return ArchiveEntry(
        config_key=config_key(configs),
        prompt_fields_id=prompt_fields_id,
        node_configs=configs,
        pipeline_params=PipelineParams(),
        dataset_hash=dataset_hash,
    )


LABEL_MATCH = Grading(scoring="label_match(predicted, ground_truth)", judges={})


def filed(
    archive: MeasurementArchive,
    cells: Iterable[MeasuredCell],
    under: ArchiveEntry | None = None,
    *,
    grade: str = "A",
    role: MeasurementRole = MeasurementRole.PANEL,
    created_at: str = "",
    output_keys: Mapping[str, tuple[str, ...]] | None = None,
    grading: Grading = LABEL_MATCH,
) -> list[WalkedCell]:
    """Each cell filed as a fresh answer under *under*, as a walk files what it bought."""
    held = list(cells)
    refs = archive.file_answers(
        filed_under() if under is None else under,
        [(cell, grade) for cell in held],
        role=role,
        created_at=created_at,
        output_keys={} if output_keys is None else output_keys,
        grading=grading,
    )
    return [(cell.sample_key, ref, False) for cell, ref in zip(held, refs, strict=True)]


def priced(
    cost_usd: float | None = None,
    *,
    kind: TokenUsageKind = "optimizer",
    model: str | None = None,
    provider: str | None = None,
    rate_priced_usd: float | None = None,
) -> CallPrice:
    """Billed *cost_usd*, else priced at *rate_priced_usd* by its pair, else unread."""
    read: PriceRead = "reported" if cost_usd is not None else "rate_priced"
    if cost_usd is None and rate_priced_usd is None:
        read = "unread"
    return CallPrice(
        kind=kind,
        model=model,
        provider=provider,
        read=read,
        usd=rate_priced_usd if cost_usd is None else cost_usd,
        priced_by=f"{provider}/{model}" if read == "rate_priced" else None,
    )


def bill_of(hold_id: str, cost_usd: float | None = None, *, part: int = 0, tokens: int = 1, **price: Any) -> Bill:
    """*hold_id*'s call's *part*, billed as `priced` prices it, on the host's key."""
    return Bill(hold_id=hold_id, part=part, key_source="host", price=priced(cost_usd, **price), tokens=tokens)


def replayed_call(*, kind: TokenUsageKind = "optimizer", **fields: Any) -> TokenUsageRecord:
    """A replay's ledger line, whose price only its book's meter files; *fields* bend it."""
    record: dict[str, Any] = {"node": "l1_generate", "input_tokens": 1, "output_tokens": 0, "arm": None} | fields
    return TokenUsageRecord(money=ReplayPart(replay_id=uuid.uuid4().hex, kind=kind), **record)


PROMPT_INFO = NodePromptInfo(fields=PROMPT_FIELDS, rewrite_field="instruction")


def samples(n: int, truth: str | None = "a", *, query: str = "q") -> list[Sample]:
    """Ids ``0..n-1``, each asking *query* spelled with its id."""
    return [Sample(id=i, query=f"{query}{i}", ground_truth=truth) for i in range(n)]


LAUNCHED_DATASET = "justlogic/d234"


def installed_family(stores: Stores) -> Path:
    """`LAUNCHED_DATASET`'s family at the install tier *stores* read, as a wheel ships it, once a
    data root: every world and every door on it reads that one copy."""
    family = LAUNCHED_DATASET.split("/")[0]
    if not (installed := stores.install_datasets_root / family).is_dir():
        shutil.copytree(install_datasets_root() / family, installed)
    return installed


def defaulted_config(layer: Mapping[str, Any] | None = None) -> CampaignConfig:
    """A config as every door builds one: *layer* laid over `defaults.yaml`."""
    return CampaignConfig.model_validate(ConfigLayers.over_defaults(dict(layer or {})).folded().document)


def inner_cells(*optimizers: str, dataset: str | None = None, campaign: CampaignConfig | None = None) -> InnerCells:
    """One seat per named manifest, on a dataset of its own, so each cell runs its own optimizer;
    a lone seat runs on *dataset* where one is named, each cell's dataset laid as *campaign*."""
    assert dataset is None or len(optimizers) == 1, "two seats never share a dataset"
    on = {name: dataset or f"{name}ds" for name in optimizers}
    laid = campaign or defaulted_config({})
    by_dataset = {
        on[name]: InnerCell(laid, cell_optimizer(select_optimizer(bench_choice(name), fact_root()), laid.scoring))
        for name in optimizers
    }
    cells = tuple(Seat(kind="seat", id=name, inner_dataset=on[name]) for name in optimizers)
    return InnerCells(cells=cells, by_dataset=by_dataset, datasets=on, estimator="e")


def pobb_knobs(**bend: Any) -> PoBBKnobs:
    shipped = cast("PoBBKnobs", select_optimizer(bench_choice("potter"), fact_root()).knobs("pobb"))
    return shipped.model_copy(update=bend)


def degradation_health(*, samples: int = 24, degraded_rate: float = 0.0, no_result: int = 0) -> DegradationHealth:
    return DegradationHealth(
        grade="healthy" if degraded_rate == 0.0 and not no_result else "degraded",
        samples=samples,
        structural_count=0,
        hole_count=0,
        no_result_count=no_result,
        not_attempted=0,
        unscored=0,
        degraded_rate=degraded_rate,
        consecutive_degraded_rounds=0,
        prior_clean_rounds=0,
    )


def optimizer_state(*, parse_failure: ValidationReason | None = None) -> OptimizerState:
    held = (
        L2Memory(),
        L3Memory(),
        Ladder(),
        BlockPool(entries=()),
        DemoPool(keys=()),
        L1Readout(l1_parse_failure=parse_failure),
        Critique(),
    )
    return OptimizerState(manifest="potter", prompt_hashes={}, slices={}, outputs={}).holding(*held)


def arm_key(name: str) -> ArmKey:
    """The key a round files `arm_state(name)` under: its individual's id."""
    return ArmKey(prompted(instruction=name).id)


#: The reference arm every built round carries: a held round ends on it.
PARENT = arm_key("parent")


def election(
    selected: str | None = None,
    *,
    moved_to: str | None = None,
    adopted: str = PARENT,
    adopted_round: int = 0,
    **overrides: Any,
) -> Election:
    """*selected* crowns, its pairing unheld unless *overrides* reads one (so it advances unpaired), else the line
    moves to *moved_to* uncrowned, else it holds on *adopted*, walked in *adopted_round*; its stall is the advance's,
    a crown not separated counting."""
    pick = None if selected is None else ArmKey(selected)
    moved = None if moved_to is None else ArmKey(moved_to)
    fields: dict[str, Any] = {
        "leading": pick or moved,
        "ending": RoundEnding.CROWNED
        if pick is not None
        else RoundEnding.MOVED
        if moved is not None
        else RoundEnding.HELD,
        "adopted": RoundArm(round=adopted_round, arm=ArmKey(adopted)),
        "electable": [] if pick is None else [pick],
        "elects_on": "fitness",
        "crowned_on": None,
        "vs_reference": {} if pick is None else {pick: UnreadPair(state=ReadingState.NOT_HELD)},
    } | overrides
    return Election.closed(**{"not_separated": "counts"} | fields)


def round_result(
    rnd: int,
    *,
    improved: bool = True,
    degraded_rate: float = 0.0,
    no_result: int = 0,
    samples: int = 24,
    candidates_scored: int = 2,
    parse_failure: ValidationReason | None = None,
    no_op: int = 0,
    dup: int = 0,
    collapsed: int = 0,
    cut: int = 0,
    selected: str | None = None,
    arms: Sequence[ArmState] | None = None,
    voted: dict[str, Any] | None = None,
    cells: Mapping[Any, CellSheet] | None = None,
    **overrides: Any,
) -> Round:
    """Each arm keyed by its individual, as `Lineage.own_rows` reads it; *improved* selects the first
    measured arm unless *selected* names the pick; *voted* bends the election's other fields."""
    if parse_failure:
        candidates_scored = 0
    panel = candidates_scored + no_op + dup
    reasons = [
        r
        for r, n in ((ValidationReason.NO_OP_VARIANT, no_op), (ValidationReason.DUPLICATE_VARIANT, dup))
        for _ in range(n)
    ]
    scored = [
        arm_state(f"c{i}", position=ArmPosition(round=rnd, idx=i, total=panel), total=2 if i < cut else len(_TRUTH))
        for i in range(candidates_scored)
    ]
    rejected = [
        arm_state(
            f"x{i}", position=ArmPosition(round=rnd, idx=candidates_scored + i, total=panel), invalid_reason=reason
        )
        for i, reason in enumerate(reasons)
    ]
    keyed = {ArmKey(a.individual.id): a for a in ([*scored, *rejected, arm_state("parent")] if arms is None else arms)}
    if selected is None and improved:
        measured = (k for k, a in keyed.items() if isinstance(a, Measured) and a.position is not None)
        selected = next(measured, None)
    read: dict[str, Any] = {"electable": [ArmKey(a.individual.id) for a in scored], "adopted_round": max(rnd - 1, 0)}
    vote = election(selected, **read | (voted or {}))
    if not rnd and vote.ending is RoundEnding.CROWNED:
        # Round 0 adopts its origin, which no arm was elected against.
        vote = Election.closed(
            leading=vote.leading,
            ending=RoundEnding.ADOPTED,
            adopted=None,
            electable=[],
            vs_reference=vote.vs_reference,
            elects_on=vote.elects_on,
            crowned_on=None,
            not_separated=None,
        )
    # Merged rather than splatted after the literals, so ``overrides`` reaches EVERY field.
    base: dict[str, Any] = {
        "round": rnd,
        "arms": keyed,
        "folds": {
            key: score_summary(total=arm.expected_samples)
            for key, arm in keyed.items()
            if isinstance(arm, Cut | Measured) and arm_end(arm) != "invalid"
        },
        "election": vote,
        "origin_panel": OverlapReading.unpaired(ReadingState.NOT_HELD if rnd else ReadingState.SAME_INDIVIDUAL),
        "sheets": RoundRows(
            cells={
                ArmKey(arm.individual.id): sheet(
                    measurement(sid, None, predicted="Uncertain" if i < collapsed or i < cut else t, ground_truth=t)
                    for sid, t in enumerate(_TRUTH[:2] if i < cut else _TRUTH)
                )
                for i, arm in enumerate(scored)
            }
            if cells is None
            else dict(cells)
        ),
        "health": degradation_health(samples=samples, degraded_rate=degraded_rate, no_result=no_result),
        "start": None,
        "optimizer_state": optimizer_state(parse_failure=parse_failure),
        "caught": {},
    }
    return Round(**(base | overrides))


def level_series(
    origin: float | None,
    levels: Sequence[float | None],
    *,
    origin_se: float = 0.2,
    ses: Sequence[float] | None = None,
    cold: bool = False,
    caveat: ThetaCaveat | None = None,
) -> LevelSeries:
    """Round 0 the origin, then one round per level; ``None`` is a round with no level on the scale.

    ``cold`` and ``caveat`` (every level's) are set apart: `theta_caveat` ranks other states above
    a cold scale."""
    stamp = RulerStamp(
        id=flat_ruler_id("acc") if cold else "warm",
        version=1,
        own=None,
        scope=RulerScope(scorer="acc", dataset="ds"),
        excluded=(),
    )

    def read(theta: float | None, se: float) -> AbilityReading | None:
        if theta is None:
            return None
        return AbilityReading(
            theta=theta,
            se=se,
            ruler=stamp,
            cells=1,
            ruler_span=None,
            round_span=None,
            calibration_model=None if cold else "1PL",
            caveat=caveat,
            unlinked=0,
            pinned_share=None,
        )

    per_round = [origin_se] * len(levels) if ses is None else ses
    return LevelSeries(
        stamp=stamp,
        levels={0: read(origin, origin_se)}
        | {rnd: read(theta, se) for rnd, (theta, se) in enumerate(zip(levels, per_round, strict=True), start=1)},
    )


def bench_curve(origin: float | None, levels: list[float | None]) -> BenchCurve:
    """Two bench rows reading *levels* alike, so the area is their mean less *origin*; an unread
    level reads `PAST_TOLERANCE`, a line that spent no round `NO_SELECTION`."""
    if origin is None or None in levels or not levels:
        state = ReadingState.NO_SELECTION if not levels else ReadingState.PAST_TOLERANCE
        return BenchCurve(state=state, origin=origin, levels=levels, area=None, rows={})
    read = [level for level in levels if level is not None]
    # Its rows carry LEVELS (each a mean over a pass's cells), never a cell's 0/1.
    area = mean_lift(grade_measurands(scorer_of())[0], [origin] * 2, [fmean(read)] * 2, pooled=True)
    rows = {key: [origin, *levels] for key in ("a", "b")}
    return BenchCurve(state=ReadingState.READ, origin=origin, levels=levels, area=area, rows=rows)


def cycle_result(
    levels: list[float | None],
    origin: float | None,
    rounds: list[Round],
    *,
    cost: float = 0.03,
    stop_reason: StopReason = StopReason.ROUNDS_BUDGET,
    unpriced_tokens: int = 0,
    billed: float | None = None,
    bench_origin: float | None = 0.5,
    bench_levels: list[float | None] | None = None,
    origin_se: float = 0.2,
    ses: list[float] | None = None,
    cold: bool = False,
    caveat: ThetaCaveat | None = None,
    round_budget: int | None = None,
    picks: dict[int, float | None] | None = None,
) -> CycleResult:
    """L1 rounds only in `rounds`/`levels`; `cost` is INCURRED, `billed` diverges under replay;
    `picks` each round's level on the paired-lift ladder (none: no ladder read).

    The held-out curve defaults FLAT at the bench origin, one entry per level, so a test bending
    only the θ side still scores; `bench_origin=None` is an origin pass that read nothing.
    """
    if bench_levels is None:
        bench_levels = [bench_origin if bench_origin is not None else 0.5] * len(levels)
    curve = bench_curve(bench_origin, bench_levels)
    unheld = UnreadPair(state=ReadingState.NOT_HELD)
    bench = BenchScore(
        bench_size=0,
        scorer_id="",
        headline=BENCH_HEADLINE,
        status=bench_status(
            trigger="at_end",
            bench_size=0,
            on_live_cycle=True,
            inner=False,
            refused=None,
            held_by=None,
            origin=None,
            selected=None,
            run=LiveCycleRun(
                selecting=False,
                passing=False,
                pass_open=False,
                ending=stop_reason,
                selection=None,
                rounds_closed=0,
                reelection=None,
            ),
            files=True,
        ),
        origin=None,
        selected=None,
        vs_origin=unheld,
        cost=LiftCost.of(unheld, None),
    )
    return CycleResult(
        end=RunEnd(stop_reason),
        final=CycleFinal(
            result_fitness=0.5,
            fitness_unit="rate",
            result_round=len(rounds),
            origin=None
            if origin is None
            else OwnLevel(
                fitness=Estimate(value=origin, ci_lo=None, ci_hi=None, n=1, se=None, unit="rate", form="level"),
                composite=None,
                n=1,
            ),
            curve=curve,
            round_budget=len(levels) if round_budget is None else round_budget,
            result_prompt_fields={},
            wall_clock=WallClock(elapsed_s=None),
            prompt_hashes={},
            scorer_id="",
        ),
        n_rounds_after_origin=len(rounds),
        clocks=RoundClocks(rounds_to_separable=None, rounds_to_improved=None),
        bench=bench,
        level_series=level_series(origin, levels, origin_se=origin_se, ses=ses, cold=cold, caveat=caveat),
        lift_levels=None if picks is None else LiftLevels({}, picks),
        spend=SpendRollup(
            total_used_usd=cost if billed is None else billed,
            total_incurred_usd=cost,
            by_kind={"optimizer": SpendBucket(incurred_unpriced_tokens=unpriced_tokens)},
        ),
    )

"""What is known of each subject a person lays side by side, whatever state its run is in and whoever grades it."""

from collections.abc import Collection, Iterator, Mapping, Sequence
from dataclasses import replace
from operator import itemgetter
from typing import NamedTuple

from pydantic import Field

from promptpotter.application.bench.line import line_passes, own_level
from promptpotter.application.datasets.prompts import starting_point
from promptpotter.application.datasets.startability import campaign_dataset
from promptpotter.application.evidence.metric_catalogue import cell_channels
from promptpotter.application.evidence.read import (
    ChainPoint,
    Located,
    Locations,
    campaign_address,
    head_at,
    read_subject,
)
from promptpotter.application.pipeline_resolve import Resolution, drawn_partition, resolved
from promptpotter.application.served_dashboard import arms_at
from promptpotter.domain.arms import ARM_END_INFO, ArmState, Proposed
from promptpotter.domain.bench import OwnLevel
from promptpotter.domain.cycle_paths import CycleHop, Subject
from promptpotter.domain.cycle_state import LEDGER_SPEND, CycleState
from promptpotter.domain.failures import failure_text, fatal_validation_failures
from promptpotter.domain.opt_search_point import Locus, OptSearchPoint, loci_text
from promptpotter.domain.pipeline_params import PipelineParams
from promptpotter.domain.run_standing import closed_after_origin
from promptpotter.domain.search_point import strip_rendered_prompt
from promptpotter.domain.spend import LineKey, Spend
from promptpotter.domain.spend_rows import SpendRow
from promptpotter.domain.strict_model import StrictModel
from promptpotter.domain.units import MeasurandUnit, level_text, numbered
from promptpotter.infrastructure.store.campaign_store import CampaignWalk
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import PotterError
from promptpotter.shared.hashing import stable_hash


class StepElements(StrictModel):
    """One step's prompt, by what it is made of."""

    step: str
    digest: str = Field(description="Its texts' content: two prompts of one digest hold the same elements.")


class SubjectFact(StrictModel):
    """One thing a subject is or took, worded once: two subjects differ in it where their texts do."""

    key: str = Field(description="What code pairs two subjects' facts on.")
    label: str
    text: str
    mark: str = Field(default="", description="How far its text holds, said small beside it; empty where it is whole.")
    value: float | None = Field(default=None, description="The number of a fact less of which is better; else null.")
    hint: str = Field(default="", description="What it means, the same for every subject of a read.")
    open: bool | None = Field(default=None, description="Whether its optimizer may change it; null on no setting.")
    elements: StepElements | None = Field(default=None, description="The prompt its text counts; null on any other.")


class SubjectFacts(StrictModel):
    """One subject, by what is known of it."""

    key: str = Field(description="The subject as it was asked.")
    label: str
    address: str = Field(description="The hierarchy address of the point it resolved to, or its cycle's before one.")
    cycle: str | None = Field(description="The address of the cycle it was read in; null where it could not be.")
    facts: list[SubjectFact] = Field(
        description="Its pipeline, its figures, its run, its settings, then its elements, as shown; an unknown one is "
        "absent, never 0."
    )
    unread: str | None = Field(default=None, description="Why a figure of it is not read, in a sentence; else null.")


class SubjectTable(StrictModel):
    """Every subject asked, in the order it was asked."""

    subjects: list[SubjectFacts]


class _SideChannel(NamedTuple):
    label: str
    # `None` reads in characters, a unit no measurand takes.
    unit: MeasurandUnit | None
    per: int
    hint: str


# In display order, each read as its mean over the training questions it answered, which every candidate has.
_SIDE_CHANNELS: dict[str, _SideChannel] = {
    "cost": _SideChannel("Price of 1,000", "usd", 1000, "What 1,000 answers cost."),
    "latency": _SideChannel("Time", "seconds", 1, "What an answer took, as measured when it was first asked."),
    "tokens": _SideChannel("Tokens", "tokens", 1, "What an answer took, read and written."),
    "target_prompt_chars": _SideChannel(
        "Prompt length", None, 1, "Characters of the prompt as sent, its question too."
    ),
}
# A prompt, a description and a nested value are no setting one line can print.
_ONE_LINE = frozenset({"model", "enum", "number", "bool", "string"})
_TEST, _TRAINING = "test", "training"
_LEVELS = frozenset({_TEST, f"{_TEST}_band", _TRAINING, f"{_TRAINING}_band"})


def subject_table(specs: Sequence[Subject], held: Locations) -> SubjectTable:
    """*specs* as *held* located them. A share right is read beside the first one's alone, where one evaluator grades
    both; everything else known of a subject stands whoever grades it."""
    walk, rows = CampaignWalk([], {}), list[SubjectFacts]()
    first: Located | None = None
    for spec in specs:
        at = held[spec.key]
        if not isinstance(at, Located) or (read := read_subject(walk, at, spec, _told, itemgetter(1))) is None:
            fault = at if isinstance(at, PotterError) else walk.unreadable.get(campaign_address(spec))
            why = f"{spec.campaign_id}: {fault or 'nothing stands at its address'}"
            row = SubjectFacts(
                key=spec.key, label=spec.campaign_id, address=spec.address, cycle=None, facts=[], unread=why
            )
            rows.append(row)
            continue
        told, first = read[0], first or at
        if at.root.grading_id != first.root.grading_id:
            why = f"{at.name} is graded another way than {first.name}, so its share right is not read beside it."
            kept = [fact for fact in told.facts if fact.key not in _LEVELS]
            told = told.model_copy(update={"facts": kept, "unread": why})
        # Every campaign has a C1.1.
        if at.root is not first.root and spec.kind == "candidate":
            told = told.model_copy(update={"label": f"{at.name} · {told.label}"})
        rows.append(told)
    return SubjectTable(subjects=rows)


def _told(at: Located, spec: Subject) -> tuple[SubjectFacts, Collection[str]]:
    """The subject, and each grader's reply a figure of it awaits."""
    stores, hop, head = at.root.stores, at.at.hop, head_at(at, spec)
    cycle = stores.campaigns.subject(hop).address
    if head is None:
        return SubjectFacts(key=spec.key, label=at.name, address=cycle, cycle=cycle, facts=list(_facts(at, None))), ()
    point, unread = head.point, None
    if refused := fatal_validation_failures(point.arm.state.validation_failures):
        unread = f"{point.name.label}: {ARM_END_INFO['invalid'].sentence} {'; '.join(map(failure_text, refused))}."
    told = SubjectFacts(
        key=spec.key,
        # A branch is read at the best it stands on, which its campaign's name says alone.
        label=point.name.label if spec.kind == "candidate" else at.name,
        address=arms_at(stores, hop)(point.name).address,
        cycle=cycle,
        facts=list(_facts(at, point)),
        unread=unread,
    )
    return told, {*point.sheet.awaits(), *point.bench.awaits()}


def _facts(at: Located, point: ChainPoint | None) -> Iterator[SubjectFact]:
    stores, hop = at.root.stores, at.at.hop
    res, arm = resolved(stores, at.at), None if point is None else point.arm.state
    config = res.cycle.config
    yield SubjectFact(key="pipeline", label="Pipeline", text=" → ".join(node.name for node in res.schema.nodes))
    if point is not None:
        # Two datasets' levels never average, here as in the run's own result.
        passes = line_passes(stores, at.root.campaign)
        level = passes is None or len(passes.origin.by_dataset()) < 2
        yield from _figures(point, len(drawn_partition(stores.campaigns, hop).bench_ids) if level else 0)
    yield SubjectFact(key="dataset", label="Dataset", text=at.root.campaign.dataset_name)
    yield SubjectFact(key="goal", label="Goal", text=config.goal.said)
    optimizer = " · ".join(filter(None, (config.optimization.optimizer, res.optimizer.model())))
    yield SubjectFact(
        key="optimizer", label="Optimizer", text=optimizer, hint="What writes its prompts, and the model."
    )
    closed = closed_after_origin(list(stores.campaigns.standing_rounds(hop, moment=None).rounds))
    yield SubjectFact(key="rounds", label="Rounds", text=str(closed), hint="The rounds its run has closed.")
    by_round = stores.campaigns.spend(hop, LEDGER_SPEND).by_round
    if (spent := _spend_to_round(stores, hop, by_round, 0 if point is None else point.name.round)) is not None:
        bill = SpendRow.of(spent).billed_usd_text
        yield SubjectFact(key="spent", label="Spent", text=bill, hint="Its run's bill through its round.")
    if arm is not None:
        individual = arm.individual
    else:  # Its first candidate is not filed yet; its run has stated what that one will read.
        dataset = campaign_dataset(stores, at.root.campaign)
        individual = starting_point(dataset, res.schema.prompt_nodes(), res.cycle)
    yield from _settings(res, arm, individual)
    yield from _elements(res, individual)


def _figures(point: ChainPoint, test_size: int) -> Iterator[SubjectFact]:
    """What its own cells read, whatever stands beside it; a figure no cell carries is left out."""
    if 0 < test_size <= len(point.bench):
        hint = "On the test set, which no round of the search ever read, so no candidate was chosen on it."
        yield from _level(_TEST, "Test set", own_level(point.bench), "", hint)
    mark = "estimate" if point.concluded else "so far"
    hint = "On every training question it answered, never the final result."
    yield from _level(_TRAINING, "Training questions", own_level(point.sheet), mark, hint)
    channels = cell_channels(point.sheet).values()
    for key, side in _SIDE_CHANNELS.items():
        if carried := [cell[key] for cell in channels if key in cell]:
            mean = side.per * sum(carried) / len(carried)
            text = f"{round(mean):,}" if side.unit is None else level_text(mean, side.unit)
            yield SubjectFact(key=key, label=side.label, text=text, value=mean, hint=side.hint)
    if asked := [f"{len(sheet)} {of}" for sheet, of in ((point.sheet, "training"), (point.bench, "test")) if sheet]:
        hint = "Each question it was asked, counted once however often it answered."
        yield SubjectFact(key="questions", label="Questions", text=", ".join(asked), hint=hint)


def _level(key: str, label: str, own: OwnLevel, mark: str, hint: str) -> Iterator[SubjectFact]:
    if (level := own.fitness) is None:
        return
    yield SubjectFact(key=key, label=label, text=level.point, mark=mark, hint=hint)
    if level.band is not None:
        yield SubjectFact(key=f"{key}_band", label="Range", text=level.band, hint="Its 95% interval.")


def _settings(res: Resolution, arm: ArmState | None, individual: OptSearchPoint) -> Iterator[SubjectFact]:
    """Each setting it runs on, as its run's config rows name and lock it."""
    if arm is None or isinstance(arm, Proposed):
        params = replace(res, evolved=strip_rendered_prompt(individual.pipeline_params).laid_nodes).params
    else:
        params = PipelineParams.model_validate(arm.resolved_params)
    laid, alone = params.laid_nodes, len(res.schema.nodes) == 1
    for name, rows in res.schema.node_config_schema(steer_bound=False, laid=res.param_fold).items():
        for row in rows:
            at = Locus(name, row.key)
            if row.kind in _ONE_LINE and (value := laid.get(name, {}).get(row.key)) is not None:
                label = (row.key if alone else f"{name} · {row.key}").replace("_", " ")
                text, movable = loci_text({at: value})[at.name], bool(row.movable_by)
                yield SubjectFact(key=at.name, label=label, text=text, hint=row.summary, open=movable)


def _elements(res: Resolution, individual: OptSearchPoint) -> Iterator[SubjectFact]:
    """Each step's prompt as one fact, which its elements' content tells apart."""
    for node in res.schema.running_nodes:
        if (prompt := individual.prompts.get(node.name)) is None:
            continue
        held = len(prompt.fields) + bool(prompt.shots)
        yield SubjectFact(
            key=f"elements:{node.name}",
            label="Elements" if len(res.schema.nodes) == 1 else f"{node.name} · elements".replace("_", " "),
            text=numbered(held, "element"),
            elements=StepElements(step=node.name, digest=stable_hash(prompt.model_dump(mode="json"))),
        )


def _spend_to_round(
    stores: Stores, hop: CycleHop, by_round: Mapping[int, Spend[LineKey]], rnd: int
) -> Spend[LineKey] | None:
    """The bill through round *rnd*: each round's spend, a round none covers adding nothing only where every
    candidate of it is served the empty bill under the dashboard's own rule (`DashboardCandidate.bill`); else unknown."""
    unread = [r for r in range(rnd + 1) if r not in by_round]
    if unread:
        dashboard = stores.campaigns.state(hop, CycleState.dashboard)
        if dashboard is None or not {row.round for row in dashboard.rounds}.issuperset(unread):
            return None
        rows = [row for row in dashboard.line if row.reading.arm.round in unread]
        if any(row.bill(None, dashboard.checks) is None for row in rows):
            return None
    return Spend.sum(by_round[r] for r in range(rnd + 1) if r in by_round)

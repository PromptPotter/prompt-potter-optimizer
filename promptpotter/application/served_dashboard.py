import time
from collections.abc import Callable, Iterable, Mapping
from typing import Any, Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.application.bench.fork import next_launch_limits, rounds_remainder
from promptpotter.application.hierarchy_subtree import line_retired
from promptpotter.application.jobs.launcher.admission import admitted
from promptpotter.application.mask.load import load_mask_record
from promptpotter.application.mask.record import MaskReading
from promptpotter.application.mask.tree_lens import subset_rate
from promptpotter.application.pipeline_resolve import cycle_config
from promptpotter.domain.arm_reading import ArmReading
from promptpotter.domain.backend import ServedBackpressure
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.campaign import CampaignCycle, ceiling_meter
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import UNARMED, LookaheadAbreast, LookaheadCells
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import DASHBOARD, LEDGER_SPEND, VERIFY_LEDGER, LedgerSpend, VerifyLedger
from promptpotter.domain.dashboard_fold import ActiveNode, DashboardFacts, LiveDashboard, WaitingOn
from promptpotter.domain.dashboard_rows import (
    AheadArm,
    ArmedCaps,
    CapReading,
    LineArm,
    RunLimits,
    SampleCoverage,
    ServedOvershoot,
    run_said,
)
from promptpotter.domain.fork import ForkRemainder
from promptpotter.domain.hierarchy import READ_ONLY, Figure, RunAdmission
from promptpotter.domain.money_text import bill_text, metered_line, usd_text
from promptpotter.domain.narration import LOOKAHEAD_WORDS, lookahead_axes
from promptpotter.domain.origin_panel import OverlapReading
from promptpotter.domain.paired_reading import ArmKey, ArmName
from promptpotter.domain.phases import (
    PHASE_PAUSE_WORDS,
    PRODUCER_STATE_INFO,
    RUN_PHASE_INFO,
    ProducerReading,
    RunPhase,
    RunState,
    StopReading,
)
from promptpotter.domain.said import Said
from promptpotter.domain.scoring_spec import anchored_criterion_dials
from promptpotter.domain.spend import (
    CAP_AXIS_INFO,
    MONEY_AXES,
    NO_OVERSHOOT,
    NOTHING_METERED,
    PREFIX_STATE_TITLES,
    SPEND_KIND_LABELS,
    Budget,
    CapAxis,
    CeilingMeter,
    Overshoot,
    SpendCount,
)
from promptpotter.domain.spend_rollup import MeteredSpend, SpendRollup
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.llm.spend_book import spend_counts
from promptpotter.infrastructure.store.command_log import HeldLookahead, effective_lookahead
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.read_model import Moment, fork_line_owners, money_on, read_line
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import duration_words, epoch_seconds
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole
from promptpotter.shared.worded import Worded


class WarmingDashboard(StrictModel):
    """A cycle with no dashboard state (replayed inside its check-in), served 200 so a surface renders "initialising"."""

    campaign_id: str
    cycle_id: str
    run_phase: RunPhase
    producer: ProducerReading
    admission: RunAdmission
    stop: StopReading | None


#: A row's place in the walk, around its cursor.
type WalkPlace = Literal["measured", "just_measured", "now", "next", "queued"]

WALK_PLACE_LABELS: Worded[WalkPlace, str] = Worded(
    {
        "measured": "measured",
        "just_measured": "just measured",
        "now": "scoring now",
        "next": "next in line",
        "queued": "queued",
    }
)


class SampleWalk(StrictModel):
    """The measured arm's walk: the cells it took, then those out; nothing past them is promised."""

    ids: list[int] = Field(description="The arm's rows it took, in the order it took them, then those out now.")
    cursor: int = Field(description="The cell in flight in `ids`, else the one after the last taken.")
    places: list[WalkPlace] = Field(description="Each `ids` row's place around `cursor`, as `ids`.")
    key: str = Field(description="Changes when the walk does — a new arm is a new axis.")


def walk_place(at: int, cursor: int) -> WalkPlace:
    """The place of the walk's *at*-th row, its cell in flight at *cursor*."""
    if at == cursor:
        return "now"
    if at < cursor:
        return "just_measured" if at == cursor - 1 else "measured"
    return "next" if at == cursor + 1 else "queued"


LookaheadShut = Literal["one_at_a_time", "settled", "followed"]
# Why no deeper press is admitted now, the switch's reasons first.
LookaheadShallow = Literal[LookaheadShut, "no_run", "past_money", "past_most"]


class LookaheadDepth(StrictModel):
    """One depth the look-ahead control offers: that many calls held in flight per candidate."""

    cells: LookaheadCells
    fill: Literal["full", "part"] | None = Field(description="`full`: that many out now; `part`: the gauge allows it.")
    pickable: bool = Field(description="Whether a press of this depth is admitted now.")
    label: str = Field(description="Its segment's words: one at a time, the count, or Max.")
    hint: str = Field(description="What a press of it holds, a hover away.")


class LookaheadAbreastStep(StrictModel):
    """One count of candidates sending at once the look-ahead control offers."""

    abreast: LookaheadAbreast
    pickable: bool = Field(description="Whether a press of this count is admitted now.")
    label: str = Field(description="Its segment's words: one after another, the count, or All.")
    hint: str = Field(description="What a press of it sends, a hover away.")


class SampleLookahead(StrictModel):
    """The sample look-ahead in force, its gauge of calls held ahead, and what its control offers."""

    pressed: LookaheadCells = Field(description="The depth shown pressed, bounded by `ceiling`.")
    abreast: LookaheadAbreast = Field(description="How many candidates send ahead at once: a count, or `all`.")
    max_speed: bool = Field(description="Both axes at their right end: the Max speed switch.")
    auto: bool = Field(description="Whether that press outlives its round — the operator's auto-arm.")
    ceiling: int = Field(description="The backend's `max_cells_in_flight`; 1 says the control does not apply.")
    in_flight: int = Field(description="Calls out now on the backend, every run's in this process.")
    allowed: int = Field(description="Calls the gauge admits out now; 0 with `in_flight`.")
    most: int = Field(description="The most calls the stop rules allow out; between phases, the next round's.")
    scoring_now: bool = Field(description="Whether a walk holds or admits any call now.")
    pick_max: int = Field(description="The deepest press the next walk can take.")
    affordable: str | None = Field(description="More cells the spend limits admit, where money holds the walk.")
    cell_reserve_usd: float | None = Field(description="What each call out holds of the ceiling; null if unbound.")
    auto_refusal: LookaheadShut | None = Field(description="Why the auto-arm switch is shut; null where offered.")
    depths: list[LookaheadDepth] = Field(description="Each depth the control draws, 1 to `ceiling`, then `max`.")
    abreasts: list[LookaheadAbreastStep] = Field(description="Each count drawn, 1 to `ceiling`, then `all`.")
    shallow: str | None = Field(description="Why no deeper press is admitted now, worded; null where one is.")
    scope: str | None = Field(description="What the depth in force holds and until when; null where auto is shut.")
    flight: str = Field(description="The look-ahead now in one line.")

    @computed_field(description="SERVED: `cell_reserve_usd` in dollars; null beside it.")  # type: ignore[prop-decorator]
    @property
    def cell_reserve_usd_text(self) -> str | None:
        return None if self.cell_reserve_usd is None else usd_text(self.cell_reserve_usd)

    def lines(self) -> list[str]:
        """The panel's rows as text, for a door that prints them: one wording, `LOOKAHEAD_WORDS`."""
        return [self.flight] if self.shallow is None else [self.flight, self.shallow]


class KindSeries(StrictModel):
    label: str
    billed_usd: list[float] = Field(description="Its bill per round, in `SpendByRound.rounds` order.")


class SpendByRound(StrictModel):
    """The cycle's bill per round, keyed by kind across rounds, in round order."""

    rounds: list[int]
    series: list[KindSeries] = Field(description="Every kind, in `SPEND_KIND_LABELS` order.")
    readings: list[str] = Field(description="Each round's bill by kind in one line, as `rounds`.")
    empty: str | None = Field(description="Said in place of the series where no round billed anything; null otherwise.")

    @classmethod
    def of(cls, by_round: Mapping[int, SpendRollup]) -> SpendByRound:
        ordered = sorted(by_round.items())
        billed = {kind: [spent.by_kind[kind].used_usd for _, spent in ordered] for kind in SPEND_KIND_LABELS}
        return cls(
            empty=None
            if any(any(usd) for usd in billed.values())
            else "Nothing billed yet: a bill lands per round as a provider reports one, and a "
            "replay or our rate's price is never one.",
            rounds=[key for key, _ in ordered],
            series=[KindSeries(label=label, billed_usd=billed[kind]) for kind, label in SPEND_KIND_LABELS.items()],
            readings=[
                f"round {key} · "
                + " · ".join(
                    f"{label.lower()} {bill_text(billed[kind][at], floor=spent.by_kind[kind].bill_floor)}"
                    for kind, label in SPEND_KIND_LABELS.items()
                )
                for at, (key, spent) in enumerate(ordered)
            ],
        )


class RoundAxis(StrictModel):
    """The rounds a round-scoped surface may show."""

    completed: list[int] = Field(description="Rounds that closed WITH measurements, in round order.")
    live: int | None = Field(description="The round in flight; null with no producer appending, or once completed.")
    unfiled: int | None = Field(description="`current_round` while no round file holds it.")


def _round_axis(state: LiveDashboard, *, live: bool) -> RoundAxis:
    completed = [r.round for r in state.rounds if r.candidates]
    current = state.current_round.round
    in_flight = current if live and not state.round_closed() else None
    return RoundAxis(completed=completed, live=in_flight, unfiled=state.unfiled())


def _observed(state: LiveDashboard, *, live: bool) -> ArmName | None:
    current = state.current_round
    if live and (rows := current.candidates):
        return ([c for c in rows if c.open_cells] or rows)[-1].reading.arm
    closed = [r for r in state.rounds if r.candidates]
    return closed[-1].candidates[-1].reading.arm if closed else None


def _walk(state: LiveDashboard, hop: CycleHop, *, live: bool) -> SampleWalk | None:
    """The newest arm with a cell out, on the cells it took then those out; ``None`` where no
    arm walks: `current_round` rows linger after a stop."""
    current = state.current_round
    walking = [c for c in current.candidates if c.open_cells]
    if not live or state.round_closed() or not walking:
        return None
    row = walking[-1]
    key = f"{hop.cycle_id}:{current.round}:{row.reading.arm.key}"
    return sample_walk([s.position for s in row.samples], row.open_cells, key)


def sample_walk(taken: list[int], out: list[int], key: str) -> SampleWalk:
    """The walk over the cells *taken*, then those *out* it has not taken, its cursor on the first out:
    one place per row."""
    ids = taken + [c for c in out if c not in taken]
    cursor = ids.index(out[0])
    return SampleWalk(ids=ids, cursor=cursor, places=[walk_place(at, cursor) for at in range(len(ids))], key=key)


class ServedDashboard(DashboardFacts):
    """A cycle's dashboard as SERVED: the fold's facts and what only the serving seam can say, all required."""

    sample_coverage: SampleCoverage
    run_limits: RunLimits = Field(description="What binds the cycle (`CampaignStore.run_limits`).")
    campaign_id: str
    cycle_id: str
    # The served hold reads the banked one's clocks at the response; nothing assigns through it.
    backpressure: ServedBackpressure | None  # type: ignore[assignment]

    run_phase: RunPhase = Field(description="The cycle's phase, derived at the read, never the runner's declared one.")
    producer: ProducerReading = Field(description="The cycle's producer, derived with the phase.")
    admission: RunAdmission = Field(description="The verb the run control offers now, or why it offers none.")
    pausing_note: str = Field(description="What a pause asked now waits on, as one sentence.")
    skip_refusal: str = Field(description="Why `skip-searchpoint` is refused; empty where it is admitted.")
    stop: StopReading | None = Field(description="Why the cycle reads `paused` or `terminal`; null otherwise.")
    newest_origin_panel: OverlapReading | None = Field(
        description="The newest closed round's `origin_panel`, whatever its state; null before a round closes."
    )
    bench_line_n: int | None = Field(description="The rows every bench pass sends; null where none ran or they differ.")
    composite_fitness_weights: dict[str, float] | None = Field(description="An anchored formula's `{term: weight}`.")
    composite_fitness_anchors: dict[str, float] | None = Field(description="Each anchored dial's level, by term.")
    lookahead: SampleLookahead
    spend_metered: MeteredSpend = Field(
        description="The cycle's line's spend under the campaign's ceiling meter: its fork parents' spend up to each cut, then its own."
    )
    spend_by_round: SpendByRound
    metered_line: str = Field(description="This cycle's spend in the campaign's meter, the CLI's stop line.")
    cap_lines: list[str] = Field(
        description="The money caps' rows of `caps`, laid as the terminal lays them; empty where none binds or on a replay."
    )
    caps: ArmedCaps = Field(description="Every cap of `run_limits.budget` read against its own book.")
    overshot: ServedOvershoot | None = Field(
        description="The cycle's calls and its inner runs' calls billed past their hold; null on a replay."
    )
    fork_remainder: ForkRemainder | None = Field(description="What an offshoot of this cycle starts under.")
    live: bool = Field(description="Whether a producer is appending now: the one liveness the others follow.")
    active: ActiveNode | None = Field(description="The node running now; null unless the cycle is appending.")
    successor: Said | None = Field(description="The fork a supersede moved this line to; null where it is its own.")
    line: list[LineArm] = Field(description="The cycle's candidate line, read across its fork chain.")
    ahead: list[AheadArm] = Field(
        description="At a moment, the head's candidates it does not yet hold; empty at the head."
    )
    line_count: Figure = Field(description="The masthead's CANDIDATES figure over the whole line.")
    line_replayed: Figure = Field(description="The arms of `line` carrying a replayed cell, as N of its M.")
    series_version: str = Field(description="The closed series' version, never the rates read on it.")
    series_held: bool = Field(description="The asker holds this `series_version`: closed rounds are not re-sent.")
    observed: ArmName | None = Field(description="The arm a surface following the run shows (`_observed`).")
    walk: SampleWalk | None = Field(description="The scoring walk in flight; null with no producer appending.")
    round_axis: RoundAxis
    held_call: Said | None = Field(description="The call holding the walk and for how long (`held_call`).")
    said: Said | None = Field(description="The run's pinned line (`run_said`); null where nothing needs the operator.")


def producer_row(producer: ProducerReading) -> Said:
    """Read against the clock, so only the dashboard, never the listing, carries it."""
    info, silent = PRODUCER_STATE_INFO[producer.state], producer.silent_for_s
    clocked = "" if silent is None else f" for {duration_words(silent)}"
    return Said(
        key=f"producer_{producer.state.value}",
        tone=info.tone,
        label=info.label,
        detail=None if info.detail is None else info.detail + clocked,
    )


def held_call(producer: ProducerReading, waiting: WaitingOn | None) -> Said | None:
    """THE holding predicate: the open call has run long (`call_holds`) AND its cell is known."""
    if not producer.call_holds or producer.open_for_s is None or waiting is None:
        return None
    held = duration_words(producer.open_for_s)
    holder = "the pass" if waiting.label is None else waiting.label
    # The label is the fact that moves, short enough for a phone row; the holder rides `sub`.
    return Said(
        key="held_call",
        tone="attention",
        label=f"held {held}",
        sub=holder,
        detail=f"Waiting {held} on {holder}, sample {sample_tag(waiting.position)}. Calls are taken in "
        "walk order, so this one holds every call behind it.",
    )


def _addresser(stores: Stores, hop: CycleHop) -> Callable[[int, ArmKey], str]:
    """A round's arm by its address on the cycle of *hop*'s fork chain that ran it."""
    ran = fork_line_owners(stores.campaigns.cycle_dir(hop)).candidates
    return lambda r, arm: (
        stores.campaigns.subject(
            hop if r not in ran else CycleHop(campaign_id=hop.campaign_id, cycle_id=ran[r].named.cycle_id)
        )
        ._replace(round=r, candidate_id=arm)
        .address
    )


def _ahead(stores: Stores, hop: CycleHop, state: LiveDashboard) -> list[AheadArm]:
    """The head's arms the moment *state* holds none of, in the head's order: its closed rounds, then its round in
    flight. Off the fold, never the served line, which a held series empties; a tail the head retired is no arm."""
    head = stores.campaigns.read(hop, DASHBOARD)
    assert head is not None, "a moment folds off a head"
    owners = _addresser(stores, hop)

    def arms(fold: LiveDashboard, live: bool) -> list[ArmName]:
        closed = [c.reading.arm for r in fold.rounds for c in r.candidates]
        return closed + ([c.reading.arm for c in fold.current_round.candidates] if live else [])

    held = {owners(arm.round, arm.key) for arm in arms(state, live=True)}
    skipped = held | line_retired(stores, hop, None)
    return [
        AheadArm(address=address, arm=arm)
        for arm in arms(head, live=head.unfiled() is not None)
        if (address := owners(arm.round, arm.key)) not in skipped
    ]


def _subset_readings(stores: Stores, hop: CycleHop, samples: frozenset[int]) -> Mapping[str, MaskReading | None]:
    """Each closed arm's reading on the pinned sample set, by the arm's address."""
    record = load_mask_record(stores, hop.campaign_id, samples, lens=None)
    return {
        stores.campaigns.subject(CycleHop(campaign_id=hop.campaign_id, cycle_id=r.cycle_id))
        ._replace(round=r.round, candidate_id=c.key)
        .address: c.reading
        for cycle in record.cycles
        for r in cycle.rounds
        for c in r.candidates
    }


class _Present(NamedTuple):
    """Only the PRESENT holds these; a replay takes none — a past moment never had them."""

    allotment: Budget | None
    lookahead: HeldLookahead
    verify: VerifyLedger
    # A pass still running on the ledger that no attached run and no paid pass's job scores.
    orphaned: bool
    fork_remainder: ForkRemainder
    caps: ArmedCaps
    # This cycle's spend book by part, its metered line's count.
    spent: SpendCount
    overshot: Overshoot
    at: float


def _allotment(stores: Stores, hop: CycleHop, run: RunState) -> Budget | None:
    # The share the run's book opened over, or the reshare that last moved it; no run, no share.
    held = stores.campaigns.holder(hop) if run.producer.appending else None
    job = None if held is None else held.run
    claim = None if job is None else stores.campaigns.claim(hop, job.job_id)
    return None if claim is None else claim.bound


def _caps(
    limits: RunLimits,
    meter: CeilingMeter,
    *,
    asked: Budget,
    used: Mapping[CapAxis, float | None],
    count: SpendCount | None,
) -> ArmedCaps:
    return ArmedCaps.of(
        [
            CapReading.of(
                axis,
                asked=getattr(limits.budget.over(asked), axis),
                armed=getattr(limits.budget, axis),
                used=used.get(axis),
                meter=meter if axis in MONEY_AXES else None,
                count=count if axis in MONEY_AXES else None,
            )
            for axis in CAP_AXIS_INFO
        ]
    )


def armed_caps(
    stores: Stores, at: CampaignCycle, *, limits: RunLimits, run: RunState, rounds_closed: int
) -> tuple[ArmedCaps, SpendCount]:
    """THE caps as they bind now, each against its own book: the campaign's spend count, this cycle's rounds closed
    after the origin, the clock of the launch in flight; and this cycle's spend count, its metered line's."""
    campaign, hop = at.campaign, at.hop
    meter = ceiling_meter(campaign.declaration.purpose)
    held = stores.campaigns.holder(hop) if run.producer.appending else None
    job = None if held is None else held.run
    started = None if job is None else epoch_seconds(job.started_at)
    cycle, count = spend_counts(stores.campaigns, stores.charges, hop, meter)
    ceiling = stores.campaigns.read_ceiling(campaign.campaign_id)
    caps = _caps(
        limits,
        meter,
        asked=Budget() if ceiling is None else ceiling.asked,
        used={"rounds": rounds_closed, "wall_clock_s": None if started is None else max(0.0, time.time() - started)},
        count=count,
    )
    return caps, cycle


def current_caps(stores: Stores, hop: CycleHop) -> ArmedCaps:
    """`armed_caps` read whole off the stores: what `set-limits` answers once it applied."""
    at = stores.campaigns.campaign_cycle(hop)
    run = stores.campaigns.run_state(hop)
    config = cycle_config(stores, at).config
    # Unwired yet, it stands under what its operator armed, as its first launch will.
    wired = stores.campaigns.run_limits(at) or RunLimits(budget=stores.campaigns.armed_budget(at))
    limits = next_launch_limits(stores, at, config, run, wired)
    caps, _ = armed_caps(
        stores, at, limits=limits, run=run, rounds_closed=rounds_remainder(stores, hop, limits).rounds_closed
    )
    return caps


def _abreast_step(abreast: LookaheadAbreast, *, pickable: bool) -> LookaheadAbreastStep:
    words = LOOKAHEAD_WORDS
    label, hint = (
        (words["abreast_all"], words["abreast_all_hint"])
        if abreast == "all"
        else (words["abreast_one"], words["abreast_one_hint"])
        if abreast == 1
        else (str(abreast), words["abreast_many"].format(abreast=abreast))
    )
    return LookaheadAbreastStep(abreast=abreast, pickable=pickable, label=label, hint=hint)


def _lookahead(
    state: LiveDashboard, *, run: RunState, standing: _Present | None, in_flight: int, allowed: int
) -> SampleLookahead:
    ceiling = state.max_cells_in_flight
    held = HeldLookahead(UNARMED) if standing is None else standing.lookahead
    depth, asked_abreast, _ = effective_lookahead(held.press, ceiling)
    pressed: LookaheadCells = "max" if ceiling > 1 and held.press.cells == "max" else depth
    abreast: LookaheadAbreast = asked_abreast if ceiling > 1 else 1
    # The most calls both axes together hold out, the ceiling bounding them.
    window = min(ceiling, depth * (ceiling if abreast == "all" else abreast))
    affordable, most = state.lookahead_affordable, state.lookahead_most
    # Both verdicts read the depth and the gauge as just corrected.
    held_by_money = (
        affordable
        if standing is not None and affordable is not None and in_flight + affordable < min(window, allowed)
        else None
    )
    pick_max = max(1, min(ceiling, most)) if most > 0 else ceiling
    auto = held.press.auto
    auto_refusal: LookaheadShut | None = (
        "one_at_a_time"
        if ceiling <= 1
        else "settled"
        if RUN_PHASE_INFO[run.run_phase].settled
        else "followed"
        if held.followed
        else None
    )
    pressable = ceiling > 1 and run.lookahead_refusal is None and not held.followed
    why: LookaheadShallow | None = (
        auto_refusal
        or ("no_run" if not pressable else None)
        or ("past_money" if held_by_money is not None else None)
        or ("past_most" if depth >= pick_max and pick_max < ceiling else None)
    )
    said = {"affordable": held_by_money, "pick_max": pick_max, "ceiling": ceiling}
    shown = LOOKAHEAD_WORDS["depth_max"].format_map(said) if pressed == "max" else depth
    offered: list[LookaheadAbreast] = list(range(1, ceiling + 1))
    if ceiling > 1:
        offered.append("all")
    return SampleLookahead(
        pressed=pressed,
        abreast=abreast,
        max_speed=pressed == "max" and abreast == "all",
        auto=auto,
        ceiling=ceiling,
        in_flight=in_flight,
        allowed=allowed,
        most=most,
        scoring_now=in_flight > 0 or allowed > 0,
        pick_max=pick_max,
        affordable=None
        if held_by_money is None
        else LOOKAHEAD_WORDS["no_further_cell"]
        if held_by_money <= 0
        else f"{held_by_money} {LOOKAHEAD_WORDS['more_affordable']}",
        cell_reserve_usd=state.cell_reserve_usd,
        auto_refusal=auto_refusal,
        depths=[
            LookaheadDepth(
                cells=n,
                fill="full" if n <= in_flight else "part" if n <= allowed else None,
                pickable=pressable and n <= pick_max,
                label=LOOKAHEAD_WORDS["depth_one"] if n == 1 else str(n),
                hint=LOOKAHEAD_WORDS["depth_one" if n == 1 else "depth_many"].format(cells=n),
            )
            for n in range(1, ceiling + 1)
        ]
        + (
            [
                LookaheadDepth(
                    cells="max",
                    fill=None,
                    pickable=pressable,
                    label=LOOKAHEAD_WORDS["depth_max"].format_map(said),
                    hint=LOOKAHEAD_WORDS["depth_max_hint"].format_map(said),
                )
            ]
            if ceiling > 1
            else []
        ),
        abreasts=[_abreast_step(n, pickable=pressable) for n in offered],
        shallow=None if why is None else LOOKAHEAD_WORDS[why].format_map(said),
        scope=None
        if auto_refusal is not None
        else LOOKAHEAD_WORDS["holds_every_round" if auto else "holds_this_round"].format_map(said),
        flight=LOOKAHEAD_WORDS["flight"].format(
            in_flight=in_flight,
            most=most,
            axes=lookahead_axes(shown, abreast),
            scope=LOOKAHEAD_WORDS["scope_every_round" if auto else "scope_this_round"],
            discards=state.sample_lookahead_discards,
        ),
    )


def _serve(
    state: LiveDashboard,
    *,
    hop: CycleHop,
    skip_refusal: str,
    run: RunState,
    admission: RunAdmission,
    meter: CeilingMeter,
    run_limits: RunLimits,
    standing: _Present | None,
    stores: Stores,
    retired: frozenset[str],
    held_series: str | None,
    samples: frozenset[int] | None,
    spend: LedgerSpend,
    ahead: list[AheadArm],
) -> ServedDashboard:
    """*standing* is ``None`` for a replay: the moment it folded, and nothing armed since;
    *held_series* is the closed series' version its asker holds, which is not re-sent; *samples*
    is the pinned sample set, folded only for a closed line sent; *spend* is the cycle's money lines at that moment, its L4
    inner runs' included."""
    banked: dict[str, Any] = {name: getattr(state, name) for name in DashboardFacts.model_fields}
    in_flight, allowed = state.in_flight, state.lookahead_allowed
    # A hold is read against the clock: a past moment has none, and a dead producer holds nothing.
    banked["backpressure"] = None
    passes = state.verification
    if standing is not None:
        if not run.producer.appending:
            # A killed run never publishes its closing zero, so it would go on reporting calls out.
            in_flight = allowed = 0
        if standing.orphaned:
            passes = state.orphaned()
        elif (held := state.backpressure) is not None:
            banked["backpressure"] = ServedBackpressure.at(held, standing.at)
    verify = None if standing is None else standing.verify
    # The closed series' version, each part the version of an aggregate held, none a copy of a closed round: the
    # fold's count of closes, graded passes and lines moving a closed arm's sends, the marks a closed arm carries (an
    # orphaned pass among them), how many passes the verify line graded (a replay reads none), each closed round's
    # bill, which a late bill on the account's book and an inner run's ledger move, the retired set, and the pinned
    # set's ids.
    bills = [(r.round, spend.by_round.get(r.round)) for r in state.rounds]
    stamp = stable_hash(
        [
            state.series_moves,
            [m.model_dump(mode="json") for m in passes],
            None if verify is None else len(verify.passes),
            [[at, None if bill is None else bill.model_dump(mode="json")] for at, bill in bills],
            sorted(retired),
            None if samples is None else sorted(samples),
        ]
    )
    elided = stamp == held_series
    graded = {} if verify is None else {key: read for key, (_, read) in verify.graded.items()}
    # A held series is not built: what the answer says of its closed rounds, it reads off the fold's own.
    rounds = state.rounds if elided else [r.served(graded, spend.by_round.get(r.round)) for r in state.rounds]
    current = banked["current_round"] = state.current_round.served(spend.by_round.get(state.current_round.round))
    formula = state.composite_fitness_formula
    dials = None if formula is None else anchored_criterion_dials(formula)
    live = standing is not None and run.producer.appending
    axis = _round_axis(state, live=live)
    marks = {(m.kind, m.arm.key): m for m in passes}
    benched = {m.rows for m in passes if m.kind is MeasurementRole.BENCH}
    owners = _addresser(stores, hop)

    def line_arm(
        round_: int, reading: ArmReading, subset: Mapping[str, MaskReading | None] | None, in_flight: bool = False
    ) -> LineArm:
        key = reading.arm.key
        address = owners(round_, key)
        return LineArm(
            address=address,
            reading=reading,
            in_flight=in_flight,
            verify=marks.get((MeasurementRole.VERIFY, key)),
            bench=marks.get((MeasurementRole.BENCH, key)),
            # A round in flight at the moment read has no file to fold, though it may hold one now.
            overlap=reading.on_origin_panel
            if samples is None
            else subset_rate(reading.arm, (subset or {}).get(address), len(samples)),
        )

    def kept(arms: Iterable[LineArm]) -> list[LineArm]:
        # Only the arms on the line: a tail a supersede cut retired is the tree's to draw.
        return [a for a in arms if a.address not in retired]

    in_flight_line = kept(
        line_arm(current.round, c.reading, None, bool(c.open_cells))
        for c in current.candidates
        if state.unfiled() is not None
    )
    # A pinned set's rates are a function of the closed state and the set, so the set's ids
    # version them and the subset is folded only for a closed line sent.
    subset = None if samples is None or elided else _subset_readings(stores, hop, samples)
    closed_line = [] if elided else kept(line_arm(r.round, c.reading, subset) for r in rounds for c in r.candidates)
    # The line's counts read every arm on it, sent or held: a closed arm off the fold, its address only where one retires.
    on_line = [
        c.reading
        for r in state.rounds
        for c in r.candidates
        if not retired or owners(r.round, c.reading.arm.key) not in retired
    ] + [arm.reading for arm in in_flight_line]
    scored = sum(1 for reading in on_line if reading.role.is_proposal and reading.own is not None)
    replayed = sum(1 for reading in on_line if reading.samples.cached)
    return ServedDashboard(
        **banked | {"rounds": [] if elided else rounds},
        sample_coverage=SampleCoverage.of(rounds),
        run_limits=run_limits,
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        run_phase=run.run_phase,
        producer=run.producer,
        admission=admission,
        pausing_note=f"Finishing {state.optimizer_step or PHASE_PAUSE_WORDS[state.phase]}"
        " — will pause after the current sample.",
        skip_refusal=skip_refusal,
        stop=run.stop,
        newest_origin_panel=rounds[-1].origin_panel if rounds else None,
        bench_line_n=benched.pop() if len(benched) == 1 else None,
        composite_fitness_weights=None if dials is None else {name: d.weight for name, d in dials.items()},
        composite_fitness_anchors=None
        if dials is None
        else {name: d.anchor for name, d in dials.items() if d.anchor is not None},
        lookahead=_lookahead(state, run=run, standing=standing, in_flight=in_flight, allowed=allowed),
        spend_metered=MeteredSpend.of(spend.spend, meter),
        spend_by_round=SpendByRound.of(spend.by_round),
        metered_line=metered_line(
            meter,
            # A replay holds nothing: the bills it folded are its whole count.
            count=SpendCount(
                billed=spend.spend.metered(meter),
                unreported=NOTHING_METERED,
                set_aside=NOTHING_METERED,
                out=NOTHING_METERED,
            )
            if standing is None
            else standing.spent,
            cap=Budget() if standing is None else run_limits.budget,
            share=Budget() if standing is None else standing.allotment or Budget(),
        ),
        cap_lines=[]
        if standing is None
        else [
            line
            for cap in standing.caps.caps
            if cap.count is not None and cap.armed is not None
            for line in cap.terminal_lines()
        ],
        caps=_caps(run_limits, meter, asked=Budget(), used={}, count=None) if standing is None else standing.caps,
        overshot=None if standing is None else ServedOvershoot.of(standing.overshot),
        fork_remainder=None if standing is None else standing.fork_remainder,
        live=live,
        active=state.active if live else None,
        successor=run.successor,
        series_version=stamp,
        series_held=elided,
        line=[*closed_line, *in_flight_line],
        ahead=ahead,
        line_count=Figure(key="candidates", tone="quiet", label="Candidates", value=str(scored)),
        line_replayed=Figure(
            key="replayed",
            tone="quiet",
            label="Replayed",
            value=f"{replayed} of {len(on_line)}" if replayed else None,
            detail=PREFIX_STATE_TITLES["replayed"]
            + (f" {replayed} of the line's {len(on_line)} carry a replayed cell." if replayed else ""),
        ),
        observed=_observed(state, live=live),
        walk=_walk(state, hop, live=live),
        round_axis=axis,
        held_call=held_call(run.producer, state.waiting_on if live else None),
        said=run_said(state.error, run, rounds[-1].health if rounds else None, producer_row(run.producer)),
    )


def served_dashboard(
    stores: Stores,
    hop: CycleHop,
    *,
    at: int | None = None,
    series: str | None = None,
    samples: frozenset[int] | None = None,
) -> ServedDashboard | WarmingDashboard:
    """``at`` replays to that ledger offset: live ``run_phase`` and ``producer``, nothing armed;
    ``series`` is the closed series' version the asker holds (`ServedDashboard.series_held`);
    ``samples`` pins the sample set each arm's `LineArm.overlap` is read on."""
    cycle_path = cycle_dir_for(stores.base_dir, hop)
    run = stores.campaigns.run_state(hop)
    seat = stores.campaigns.campaign_cycle(hop)
    campaign = seat.campaign
    meter = ceiling_meter(campaign.declaration.purpose)
    # The read's own join, never the checkout's: the campaign's refusal moves no ledger.
    admission = admitted(stores, seat, run)
    skips = CommandKind.SKIP_SEARCHPOINT in filable(stores.identity)
    skip_refusal = run.skip_refusal.message if run.skip_refusal else ("" if skips else READ_ONLY.message)

    moment = None if at is None else Moment(CycleLayout(cycle_path).ledger, at)
    state = stores.campaigns.read(hop, DASHBOARD, moment=moment)
    if state is None:
        return WarmingDashboard(
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            run_phase=run.run_phase,
            producer=run.producer,
            admission=admission,
            stop=run.stop,
        )
    folded = stores.campaigns.run_limits(seat, offset=at)
    assert folded is not None, "a folded state stands on its wiring"
    spend = stores.campaigns.spend(hop, LEDGER_SPEND, moment=moment)
    retired = line_retired(stores, hop, moment)
    if at is not None:
        return _serve(
            state,
            hop=hop,
            skip_refusal=skip_refusal,
            run=run,
            admission=admission,
            meter=meter,
            run_limits=folded,
            standing=None,
            stores=stores,
            retired=retired,
            held_series=series,
            samples=samples or None,
            spend=spend,
            ahead=_ahead(stores, hop, state),
        )
    config = cycle_config(stores, seat).config
    limits = next_launch_limits(stores, seat, config, run, folded)
    remainder = rounds_remainder(stores, hop, limits)
    caps, spent = armed_caps(stores, seat, limits=limits, run=run, rounds_closed=remainder.rounds_closed)
    return _serve(
        state,
        hop=hop,
        skip_refusal=skip_refusal,
        run=run,
        admission=admission,
        meter=meter,
        run_limits=limits,
        standing=_Present(
            allotment=_allotment(stores, hop, run),
            lookahead=stores.commands.book().lookahead(stores.campaigns.subject(hop)),
            verify=read_line(cycle_path, VERIFY_LEDGER),
            orphaned=any(mark.state == "running" for mark in state.verification)
            and stores.campaigns.holder(hop) is None,
            fork_remainder=remainder,
            caps=caps,
            spent=spent,
            overshot=money_on(stores.charges.path).overshot.get(
                stores.charges.held_on(CycleLayout(cycle_path).ledger), NO_OVERSHOOT
            ),
            at=time.time(),
        ),
        stores=stores,
        retired=retired,
        held_series=series,
        samples=samples or None,
        spend=spend,
        ahead=[],
    )

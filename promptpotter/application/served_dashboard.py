import time
from collections.abc import Callable, Mapping
from typing import Any, Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.application.bench.fork import next_launch_limits, rounds_remainder
from promptpotter.application.bench.held_out import derive_verify_samples
from promptpotter.application.jobs.launcher.admission import admissions, run_marks
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, resolved
from promptpotter.application.scoring.closed_rounds import LineCells, cycle_bank
from promptpotter.domain.backend import ServedBackpressure
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.bench import BenchColumn
from promptpotter.domain.campaign import CampaignCycle, ceiling_meter
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import UNARMED, LookaheadAbreast, LookaheadCells
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND, CycleState, LedgerSpend
from promptpotter.domain.dashboard_fold import ActiveNode, DashboardFacts, LiveDashboard, WaitingOn
from promptpotter.domain.dashboard_rows import (
    ArmAt,
    ArmedCaps,
    Candidate,
    CapReading,
    DashboardCandidate,
    RunLimits,
    ServedOvershoot,
    run_said,
)
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.fork import ForkRemainder
from promptpotter.domain.hierarchy import READ_ONLY, Figure, RunAdmission
from promptpotter.domain.money_text import bill_text, metered_line, usd_text
from promptpotter.domain.narration import LOOKAHEAD_WORDS, lookahead_axes
from promptpotter.domain.origin_panel import LineRate, line_by_individual
from promptpotter.domain.paired_reading import ArmName
from promptpotter.domain.phases import (
    PRODUCER_STATE_INFO,
    RUN_PHASE_INFO,
    ProducerReading,
    RunPhase,
    RunState,
    StopReading,
)
from promptpotter.domain.records.provider import Flight
from promptpotter.domain.records.run_wiring import BackendRevision, DefaultsDrift
from promptpotter.domain.said import Said
from promptpotter.domain.spend import (
    CAP_AXIS_INFO,
    MONEY_AXES,
    NO_BILLS,
    NO_OVERSHOOT,
    PREFIX_STATE_TITLES,
    SPEND_KIND_LABELS,
    Budget,
    CapAxis,
    CeilingMeter,
    LineKey,
    Overshoot,
    Spend,
    SpendCount,
)
from promptpotter.domain.spend_rows import BilledSpend, MeteredSpend
from promptpotter.domain.strict_model import StrictModel, filed_dump
from promptpotter.domain.verification import VerifyOffer
from promptpotter.infrastructure.llm.spend_book import spend_counts
from promptpotter.infrastructure.store.command_log import HeldLookahead, effective_lookahead
from promptpotter.infrastructure.store.layout import CycleLayout, cycle_dir_for
from promptpotter.infrastructure.store.read_model import Moment, fork_line_owners, line_walks, money_on
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import duration_words, epoch_seconds
from promptpotter.shared.errors import OperatorInputError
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
    def of(cls, by_round: Mapping[int, Spend[LineKey]]) -> SpendByRound:
        rounds = {n: {kind: own.sent for kind, own in spent.by_kind.items()} for n, spent in sorted(by_round.items())}
        return cls(
            empty=None
            if any(bills.reported for sent in rounds.values() for bills in sent.values())
            else "Nothing billed yet: a bill lands per round as a provider reports one, and a "
            "replay or our rate's price is never one.",
            rounds=list(rounds),
            series=[
                KindSeries(label=label, billed_usd=[sent[kind].reported_usd for sent in rounds.values()])
                for kind, label in SPEND_KIND_LABELS.items()
            ],
            readings=[
                f"round {n} · "
                + " · ".join(
                    f"{label.lower()} {bill_text(sent[kind].reported_usd, floor=sent[kind].floor)}"
                    for kind, label in SPEND_KIND_LABELS.items()
                )
                for n, sent in rounds.items()
            ],
        )


class RoundAxis(StrictModel):
    """The rounds a round-scoped surface may show."""

    completed: list[int] = Field(description="Rounds that closed WITH measurements, in round order.")
    live: int | None = Field(description="The round in flight; null with no producer appending, or once completed.")
    unfiled: int | None = Field(description="`current_round` while no round file holds it.")


def _round_axis(state: LiveDashboard, *, live: bool) -> RoundAxis:
    arms = {row.reading.arm.round for row in state.line}
    completed = [r.round for r in state.rounds if r.round in arms]
    current = state.current_round.round
    in_flight = current if live and not state.round_closed() else None
    return RoundAxis(completed=completed, live=in_flight, unfiled=state.unfiled())


def _observed(state: LiveDashboard, *, live: bool) -> ArmName | None:
    current = state.current_round
    if live and (rows := current.candidates):
        return ([c for c in rows if c.open_cells] or rows)[-1].reading.arm
    closed = [row for row in state.line if row.reading.arm.round != state.unfiled()]
    return closed[-1].reading.arm if closed else None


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


class Compared(StrictModel):
    """The samples every overlap rate is read on: the origin panel, or of a pick those the origin and the winner of
    each round whose draw it touches all answered."""

    positions: list[int]
    left_out: list[int] = Field(description="The picked samples one of them did not answer; empty with none picked.")
    said: Said | None = Field(description="That a pick leaves nothing to compare on; null otherwise.")


class ServedDashboard(DashboardFacts):
    """A cycle's dashboard as SERVED: the fold's facts and what only the serving seam can say, all required."""

    display_metric: BenchColumn
    measured_unit: MeasuredUnit
    defaults_drift: DefaultsDrift | None = Field(
        description="Set where a leaf the optimizer's manifest laid, or another part of the "
        "treatment the campaign's declaration is a delta over, moved since the launch before, under an unchanged "
        "origin: this launch runs today's values. Filed at the launch it moved alone. `bench` or `manifest` null: "
        "the launch before filed no values, so what moved is unknown."
    )
    backend_revision: BackendRevision | None = Field(
        description="What this launch read of the backend's revision beside the one its connector "
        "expects; `None` where the connector checks none. A drift is served, never refused."
    )
    run_limits: RunLimits = Field(description="What binds the cycle (`CampaignStore.run_limits`).")
    campaign_id: str
    cycle_id: str
    # The served hold reads the banked one's clocks at the response; nothing assigns through it.
    backpressure: ServedBackpressure | None  # type: ignore[assignment]

    run_phase: RunPhase = Field(description="The cycle's phase, derived at the read, never the runner's declared one.")
    producer: ProducerReading = Field(description="The cycle's producer, derived with the phase.")
    admission: RunAdmission = Field(description="The verb the run control offers now, or why it offers none.")
    skip_refusal: str = Field(description="Why `skip-searchpoint` is refused; empty where it is admitted.")
    stop: StopReading | None = Field(
        description="Why the cycle reads `pausing`, `paused` or `terminal`; null otherwise."
    )
    compared: Compared
    bench_line_n: int | None = Field(description="The rows every bench pass sends; null where none ran or they differ.")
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
    line: list[Candidate] = Field(description="The cycle's candidate line, read across its fork chain.")
    ahead: list[ArmAt] = Field(
        description="At a moment, the head's candidates it does not yet hold; empty at the head."
    )
    line_count: Figure = Field(description="The masthead's CANDIDATES figure: the proposals the whole line scored.")
    line_replayed: Figure = Field(description="The arms of `line` carrying a replayed cell, as N of its M.")
    series_version: str = Field(description="The closed series' version, never the rates read on it.")
    series_held: bool = Field(description="The asker holds this `series_version`: closed rounds are not re-sent.")
    observed: ArmAt | None = Field(description="The arm a surface following the run shows (`_observed`).")
    selected: ArmAt | None = Field(description="The run's pick (`RunStanding.selection`); null before round 0 closes.")
    walk: SampleWalk | None = Field(description="The scoring walk in flight; null with no producer appending.")
    round_axis: RoundAxis
    held_call: Said | None = Field(description="The call holding the walk and for how long (`held_call`).")
    said: Said | None = Field(description="The run's pinned line (`run_said`); null where nothing needs the operator.")


def producer_row(producer: ProducerReading) -> Said:
    """Read against the clock, so only the dashboard, never the listing, carries it."""
    info = PRODUCER_STATE_INFO[producer.state]
    return Said(key=f"producer_{producer.state.value}", tone=info.tone, label=info.label, detail=info.detail)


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


def arms_at(stores: Stores, hop: CycleHop) -> Callable[[ArmName], ArmAt]:
    """An arm of *hop*'s line at its address on the cycle of the fork chain that ran it."""
    ran = fork_line_owners(stores.campaigns.cycle_dir(hop)).candidates

    def at(arm: ArmName) -> ArmAt:
        owner = ran.get(arm.round)
        on = hop if owner is None else CycleHop(campaign_id=hop.campaign_id, cycle_id=owner.named.cycle_id)
        address = stores.campaigns.subject(on)._replace(round=arm.round, candidate_id=arm.key).address
        return ArmAt(**dict(arm), address=address)

    return at


def _ahead(stores: Stores, hop: CycleHop, state: LiveDashboard) -> list[ArmAt]:
    """The head's arms the moment *state* holds none of, in the head's order: its closed rounds, then its round in
    flight. Off the fold, never the served line, which a held series empties."""
    head = stores.campaigns.state(hop, CycleState.dashboard)
    assert head is not None, "a moment folds off a head"
    at = arms_at(stores, hop)
    held = {at(row.reading.arm).address for row in state.line}
    return [arm for row in head.line if (arm := at(row.reading.arm)).address not in held]


def _on_panel(state: LiveDashboard) -> tuple[Compared, Callable[[ArmName], LineRate | None]]:
    panel = state.rounds[-1].origin_panel if state.rounds else None
    rates = line_by_individual(panel)
    positions = [] if panel is None else [*panel.positions]
    return Compared(positions=positions, left_out=[], said=None), lambda arm: rates.get(arm.key)


def _on_pick(
    stores: Stores, seat: CampaignCycle, state: LiveDashboard, picked: frozenset[int], moment: Moment | None
) -> tuple[Compared, Callable[[ArmName], LineRate | None]]:
    """What *picked* compares on, and an arm's rate there, over every pass its line files on it."""
    walks = line_walks(stores.campaigns.cycle_dir(seat.hop), moment=moment)
    cells = LineCells(stores, walks, resolved(stores, seat).evaluator)
    touched = {0, *(r.round for r in state.rounds if picked.intersection(r.measured))}
    winners = {c.reading.arm.key for c in state.line if c.reading.election.selected and c.reading.arm.round in touched}
    answered = [cells.sheet(key).column("fitness").keys() for key in winners]
    slots = cycle_bank(stores, seat.hop).position_of
    shared = {
        key: at for key, at in slots.items() if at in picked and answered and all(key in held for held in answered)
    }
    positions = sorted(shared.values())
    said = Said(
        key="none_shared",
        tone="attention",
        label="The origin and these rounds' winners share none of the picked samples.",
    )

    def rate(arm: ArmName) -> LineRate | None:
        sheet = cells.sheet(arm.key).where(lambda cell: cell.key in shared)
        level = role_level("fitness", sheet, banded=False)
        if level is None or len(sheet.scoreable) != len(shared):
            return None
        return LineRate(arm=arm, level=level)

    left_out = sorted(picked.difference(positions))
    return Compared(positions=positions, left_out=left_out, said=None if shared else said), rate


class _Present(NamedTuple):
    """Only the PRESENT holds these; a replay takes none — a past moment never had them."""

    allotment: Budget | None
    lookahead: HeldLookahead
    # A pass still running on the ledger that no attached run and no paid pass's job scores.
    orphaned: bool
    fork_remainder: ForkRemainder
    caps: ArmedCaps
    # This cycle's spend book by part, its metered line's count.
    spent: SpendCount
    overshot: Overshoot
    verify_offer: Callable[[DashboardCandidate, Spend[LineKey] | None], VerifyOffer]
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


def _lookahead(state: LiveDashboard, flight: Flight, *, run: RunState, standing: _Present | None) -> SampleLookahead:
    ceiling, in_flight, allowed = state.wiring.max_cells_in_flight, flight.out, flight.allowed
    held = HeldLookahead(UNARMED) if standing is None else standing.lookahead
    depth, asked_abreast, _ = effective_lookahead(held.press, ceiling)
    pressed: LookaheadCells = "max" if ceiling > 1 and held.press.cells == "max" else depth
    abreast: LookaheadAbreast = asked_abreast if ceiling > 1 else 1
    # The most calls both axes together hold out, the ceiling bounding them.
    window = min(ceiling, depth * (ceiling if abreast == "all" else abreast))
    affordable, most = flight.affordable, flight.most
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
        cell_reserve_usd=flight.cell_usd,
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


def _verify_offers(
    stores: Stores, at: CampaignCycle
) -> Callable[[DashboardCandidate, Spend[LineKey] | None], VerifyOffer]:
    """What a verify buys of a row at most, priced off its own round's spend: the archive may hold more of it than its
    row does, so the pass may buy fewer."""
    search = len(drawn_partition(stores.campaigns, at.hop).search_ids)
    verified, per_round, refused = stores.campaigns.state(at.hop, CycleState.facts).verified or 0, 0, ""
    try:
        per_round = resolved(stores, at).optimizer.round_cells(search)
    except OperatorInputError as exc:
        refused = str(exc)

    def offer(row: DashboardCandidate, spent: Spend[LineKey] | None) -> VerifyOffer:
        arm, scored = row.reading.arm, row.reading.samples.scored
        if refused or scored is None:
            return VerifyOffer(samples=0, said=refused or "Never measured, so it has no level to check.")
        most = derive_verify_samples(
            round_cell_budget=per_round, rounds_unverified=arm.round - verified, unmeasured=search - scored
        )
        own = NO_BILLS if spent is None else spent.where(lambda key: key.arm == arm.key).sent
        # Unknown unless a provider billed every part of it.
        billed = row.unreplayed and not (own.floor or own.rate_priced)
        each = own.reported_usd / row.unreplayed if billed else 0.0
        cost = f"about {usd_text(each * most)}" if each else "cost unknown"
        said = f"At most {most} cells, {cost}." if most else "Every search cell is already measured."
        return VerifyOffer(samples=most, said=said)

    return offer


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
    held_series: str | None,
    on: tuple[Compared, Callable[[ArmName], LineRate | None]],
    spend: LedgerSpend,
    ahead: list[ArmAt],
) -> ServedDashboard:
    """*standing* is ``None`` for a replay: the moment it folded, and nothing armed since;
    *held_series* is the closed series' version its asker holds, which is not re-sent; *on* is what the line compares
    on and an arm's rate there; *spend* is the cycle's money lines at that moment, its L4 inner runs' included."""
    compared, rate_of = on
    banked: dict[str, Any] = {name: getattr(state, name) for name in DashboardFacts.model_fields}
    wiring, flight = state.wiring, state.flight
    # A hold is read against the clock: a past moment has none, and a dead producer holds nothing.
    banked["backpressure"] = None
    checks = state.checks
    if standing is not None:
        if not run.producer.appending:
            # A killed run never publishes its closing zero, so it would go on reporting calls out.
            flight = flight.model_copy(update={"out": 0, "allowed": 0})
        if standing.orphaned:
            checks = [check.orphaned() for check in checks]
        elif (held := state.backpressure) is not None:
            banked["backpressure"] = ServedBackpressure.at(held, standing.at)
    # The closed series' version, each part the version of an aggregate held, none a copy of a closed round: the
    # fold's count of closes and lines moving a closed arm's sends, the checks a closed arm carries (an orphaned one
    # among them), each closed round's bill, which a late bill on the account's book and an inner run's ledger move,
    # and the samples the line compares on.
    stamp = stable_hash(
        [
            state.series_moves,
            [filed_dump(check) for check in checks],
            [None if (bill := spend.by_round.get(r.round)) is None else str(bill.by_kind) for r in state.rounds],
            compared.positions,
        ]
    )
    elided = stamp == held_series
    live = standing is not None and run.producer.appending
    axis = _round_axis(state, live=live)
    checked = {(check.kind, check.arm.key): check for check in checks}
    benched = {check.rows for check in checks if check.kind is MeasurementRole.BENCH}
    at = arms_at(stores, hop)
    unfiled, measuring = state.unfiled(), {c.reading.arm.key for c in state.current_round.candidates if c.open_cells}

    def candidate(row: DashboardCandidate) -> Candidate:
        arm = at(row.reading.arm)
        filed, spent = arm.round != unfiled, spend.by_round.get(arm.round)
        return Candidate(
            **dict(row),
            address=arm.address,
            in_flight=not filed and arm.key in measuring,
            verify=checked.get((MeasurementRole.VERIFY, arm.key)),
            verify_offer=None if standing is None else standing.verify_offer(row, spent),
            bench=checked.get((MeasurementRole.BENCH, arm.key)),
            spend=row.bill(spent, checks),
            # A round in flight at the moment read has no file to fold, though it may hold one now.
            overlap=rate_of(arm) if filed else None,
        )

    # A held series is not built: what the answer says of its closed rounds, it reads off the fold's own.
    line = [candidate(row) for row in state.line if not elided or row.reading.arm.round == unfiled]
    on_line = [row.reading for row in state.line]

    def remainder(n: int) -> BilledSpend | None:
        """Every call of round *n* on none of its arms, one no arm names included."""
        own = {reading.arm.key for reading in on_line if reading.arm.round == n}
        spent = spend.by_round.get(n)
        return None if spent is None else BilledSpend.of(spent.where(lambda key: key.arm not in own))

    led = {arm.arm.round: at(arm.arm) for arm in on_line if arm.election.leading}
    rounds = [
        r.model_copy(update={"remainder": remainder(r.round), "leading": led.get(r.round)})
        for r in (() if elided else state.rounds)
    ]
    observed = _observed(state, live=live)
    selected = None if state.run_standing is None else state.run_standing.selection
    scored = sum(r.role.is_proposal and r.role is not MeasurementRole.ORIGIN and r.own is not None for r in on_line)
    replayed = sum(1 for reading in on_line if reading.samples.cached)
    return ServedDashboard(
        **banked | {"rounds": rounds},
        display_metric=wiring.display_metric,
        measured_unit=wiring.measured_unit,
        defaults_drift=wiring.defaults_drift,
        backend_revision=wiring.backend_revision,
        run_limits=run_limits,
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        run_phase=run.run_phase,
        producer=run.producer,
        admission=admission,
        skip_refusal=skip_refusal,
        stop=run.stop,
        compared=compared,
        bench_line_n=benched.pop() if len(benched) == 1 else None,
        lookahead=_lookahead(state, flight, run=run, standing=standing),
        spend_metered=MeteredSpend.of(spend.spend, meter),
        spend_by_round=SpendByRound.of(spend.by_round),
        metered_line=metered_line(
            meter,
            # A replay holds nothing: the bills it folded are its whole count.
            count=SpendCount.of(spend.spend.metered(meter)) if standing is None else standing.spent,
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
        line=line,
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
        observed=None if observed is None else at(observed),
        selected=None if selected is None else at(selected),
        walk=_walk(state, hop, live=live),
        round_axis=axis,
        held_call=held_call(run.producer, state.waiting_on if live else None),
        said=run_said(state.error, run, state.rounds[-1].health if state.rounds else None, producer_row(run.producer)),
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
    ``samples`` are the picked ones the line is compared on (`Compared`)."""
    cycle_path = cycle_dir_for(stores.base_dir, hop)
    seat = stores.campaigns.campaign_cycle(hop)
    campaign = seat.campaign
    # The read's own join, never the checkout's: the campaign's refusal moves no ledger.
    marks = run_marks(stores, campaign, {hop: stores.campaigns.live_cycle(hop).cycle_id})
    run, admission = admissions(stores, campaign, marks)[hop]
    meter = ceiling_meter(campaign.declaration.purpose)
    skips = CommandKind.SKIP_SEARCHPOINT in filable(stores.identity)
    skip_refusal = run.skip_refusal.message if run.skip_refusal else ("" if skips else READ_ONLY.message)

    moment = None if at is None else Moment(CycleLayout(cycle_path).ledger, at)
    state = stores.campaigns.state(hop, CycleState.dashboard, moment=moment)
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
    on = _on_pick(stores, seat, state, samples, moment) if samples else _on_panel(state)
    spend = stores.campaigns.spend(hop, LEDGER_SPEND, moment=moment)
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
            held_series=series,
            on=on,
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
            orphaned=any(check.state == "running" for check in state.checks) and stores.campaigns.holder(hop) is None,
            fork_remainder=remainder,
            caps=caps,
            spent=spent,
            overshot=money_on(stores.charges.path).overshot.get(
                stores.charges.held_on(CycleLayout(cycle_path).ledger), NO_OVERSHOOT
            ),
            verify_offer=_verify_offers(stores, seat),
            at=time.time(),
        ),
        stores=stores,
        held_series=series,
        on=on,
        spend=spend,
        ahead=[],
    )

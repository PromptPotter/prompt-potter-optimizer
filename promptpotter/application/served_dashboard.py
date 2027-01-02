import time
from collections.abc import Callable, Mapping
from typing import Any, Literal

from pydantic import Field, computed_field

from promptpotter.application.bench.fork import next_launch_limits
from promptpotter.application.bench.held_out import derive_verify_samples
from promptpotter.application.bench.line import refuse_verify
from promptpotter.application.jobs.launcher.admission import admissions, launch_ask
from promptpotter.application.pipeline_resolve import cycle_config, drawn_partition, resolved, rounds_closed
from promptpotter.application.scoring.closed_rounds import LineCells, cycle_bank
from promptpotter.domain.arms import label_said
from promptpotter.domain.backend import ServedBackpressure
from promptpotter.domain.bank import sample_tag
from promptpotter.domain.campaign import CampaignCycle, ceiling_meter
from promptpotter.domain.command_kinds import CommandKind, filable
from promptpotter.domain.command_payloads import Act, Asked, VerifyCandidatePayload
from promptpotter.domain.connector import MeasuredUnit
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.cycle_state import LEDGER_SPEND, CycleState
from promptpotter.domain.dashboard_fold import ActiveNode, DashboardFacts, LiveDashboard, WaitingOn
from promptpotter.domain.dashboard_rows import ArmAt, ArmedCaps, Candidate, CapReading, DashboardCandidate, run_said
from promptpotter.domain.draft_edit import LookaheadAbreast, LookaheadCells
from promptpotter.domain.fitness_fold import role_level
from promptpotter.domain.hierarchy import Figure, RunAdmission
from promptpotter.domain.money_text import bill_text, metered_line, usd_text
from promptpotter.domain.narration import LOOKAHEAD_WORDS, lookahead_axes
from promptpotter.domain.paired_reading import ArmName, Estimate
from promptpotter.domain.pass_kinds import individual_cells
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
from promptpotter.domain.round_ending import level_label
from promptpotter.domain.round_steps import RoundStep, steps_of
from promptpotter.domain.said import Said
from promptpotter.domain.scoring import CellSheet
from promptpotter.domain.spend import (
    CAP_AXIS_INFO,
    MONEY_AXES,
    NO_BILLS,
    PREFIX_STATE_TITLES,
    SPEND_KIND_LABELS,
    Budget,
    CapAxis,
    LineKey,
    Spend,
    SpendCount,
)
from promptpotter.domain.spend_rows import BilledSpend, MeteredSpend, SpendRow
from promptpotter.domain.strict_model import StrictModel, filed_dump
from promptpotter.domain.verification import VERIFY_STRATEGY_LABELS
from promptpotter.infrastructure.llm.spend_book import spend_counts
from promptpotter.infrastructure.store.command_log import HeldLookahead, effective_lookahead
from promptpotter.infrastructure.store.read_model import fork_line_owners, line_walks
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.clock import duration_words, epoch_seconds
from promptpotter.shared.errors import OperatorInputError, PotterError
from promptpotter.shared.hashing import stable_hash
from promptpotter.shared.measurement_context import MeasurementRole, RoleScope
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
    """The sample look-ahead in force, the gauge of calls out, and what its control offers."""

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


def _observed(state: LiveDashboard, *, live: bool) -> ArmName | None:
    line = [row for row in state.line if live or row.reading.arm.round != state.unfiled()]
    return ([row for row in line if row.open_cells] or line)[-1].reading.arm if line else None


def _walk(state: LiveDashboard, *, live: bool) -> SampleWalk | None:
    """The newest arm with a cell out, on the cells it took then those out; ``None`` where no
    arm walks: a cell a stop cut stays open on its row."""
    walking = [row for row in state.line if row.open_cells]
    return sample_walk(walking[-1].samples or [], walking[-1].open_cells) if live and walking else None


def sample_walk(taken: list[int], out: list[int]) -> SampleWalk:
    """The walk over the cells *taken*, then those *out* it has not taken, its cursor on the first out:
    one place per row."""
    ids = taken + [c for c in out if c not in taken]
    cursor = ids.index(out[0])
    return SampleWalk(ids=ids, cursor=cursor, places=[walk_place(at, cursor) for at in range(len(ids))])


class ServedDashboard(DashboardFacts):
    """A cycle's dashboard as SERVED: the fold's facts and what only the serving seam can say, all required."""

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
    campaign_id: str
    cycle_id: str
    # The served hold reads the banked one's clocks at the response; nothing assigns through it.
    backpressure: ServedBackpressure | None  # type: ignore[assignment]

    run_phase: RunPhase = Field(description="The cycle's phase, derived at the read, never the runner's declared one.")
    producer: ProducerReading = Field(description="The cycle's producer, derived with the phase.")
    admission: RunAdmission = Field(description="The verb the run control offers now, or why it offers none.")
    stop: StopReading | None = Field(
        description="Why the cycle reads `pausing`, `paused` or `terminal`; null otherwise."
    )
    picked_apart: Said | None = Field(
        description="That the winners' `overlap` levels are read on different ones of the picked samples; null where "
        "on the same, or with none picked."
    )
    shared: list[int] = Field(description="The samples the origin and every round's winner were all asked.")
    level_label: str | None = Field(
        description="What an arm's level is called, as the table says it; null before one is graded."
    )
    bench_line_n: int | None = Field(description="What each final test asks; null where none ran or they differ.")
    lookahead: SampleLookahead
    spend_metered: MeteredSpend = Field(
        description="The cycle's line's spend under the campaign's ceiling meter: its fork parents' spend up to each cut, then its own."
    )
    spend_by_round: SpendByRound
    metered_line: str = Field(description="This cycle's spend in the campaign's meter, the CLI's stop line.")
    cap_lines: list[str] = Field(
        description="The money caps' rows of `caps`, laid as the terminal lays them; empty where none binds."
    )
    caps: ArmedCaps = Field(description="Every cap that binds the cycle, read against its own book.")
    live: bool = Field(description="Whether a producer is appending now: the one liveness the others follow.")
    active: ActiveNode | None = Field(description="The node running now; null unless the cycle is appending.")
    successor: Said | None = Field(description="The fork a supersede moved this line to; null where it is its own.")
    line: list[Candidate] = Field(description="The cycle's candidate line, read across its fork chain.")
    line_count: Figure = Field(
        description="The masthead's candidates figure: the closed rounds' `candidates_tested`, as the climb counts them."
    )
    line_replayed: Figure = Field(description="The arms of `line` carrying a replayed cell, as N of its M.")
    series_version: str = Field(description="The closed series' version, never the rates read on it.")
    series_held: bool = Field(description="The asker holds this `series_version`: closed rounds are not re-sent.")
    observed: ArmAt | None = Field(description="The arm a surface following the run shows (`_observed`).")
    selected: ArmAt | None = Field(description="The run's pick (`RunStanding.selection`); null before round 0 closes.")
    walk: SampleWalk | None = Field(description="The scoring walk in flight; null with no producer appending.")
    unfiled_round: int | None = Field(description="The round no file holds: in flight while `live`, else cut short.")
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


def _winners(state: LiveDashboard) -> set[str]:
    return {c.reading.arm.key for c in state.line if c.reading.election.selected}


def _shared(stores: Stores, seat: CampaignCycle, state: LiveDashboard) -> list[int]:
    """Off the addresses alone, so a read pays no grading for it."""
    walks = line_walks(stores.campaigns.cycle_dir(seat.hop))
    asked = [{cell.key for cell in individual_cells(walks.get(key, ()), RoleScope.REPORT)} for key in _winners(state)]
    slots = cycle_bank(stores, seat.hop).position_of
    return sorted(slots[key] for key in set[str]().union(*asked).intersection(*asked) if key in slots)


def _on_pick(
    stores: Stores, seat: CampaignCycle, state: LiveDashboard, picked: frozenset[int]
) -> tuple[Said | None, Callable[[ArmName], Estimate | None]]:
    """`ServedDashboard.picked_apart`, and an arm's level on those of *picked* it answered, over every pass its line
    files on them."""
    cells = LineCells(stores, line_walks(stores.campaigns.cycle_dir(seat.hop)), resolved(stores, seat).evaluator)
    asked = {key for key, at in cycle_bank(stores, seat.hop).position_of.items() if at in picked}

    def answered(arm_key: str) -> CellSheet:
        return cells.sheet(arm_key).where(lambda cell: cell.key in asked)

    read_on = {frozenset(answered(key).column("fitness")) for key in _winners(state)} - {frozenset()}
    said = Said(
        key="picked_apart",
        tone="attention",
        label="These bars stand on different questions: each on the picked ones its prompt answered.",
        detail="So two bars differ by their questions too, not by their prompts alone. Picking one round's questions "
        "sets the prompts that met in it side by side.",
    )
    return said if len(read_on) > 1 else None, lambda arm: role_level("fitness", answered(arm.key))


def _purse(stores: Stores, hop: CycleHop, run: RunState) -> Budget | None:
    # What the run on *hop* joined its campaign with, as a set-limits last moved it; none where it drew on the cap.
    held = stores.campaigns.holder(hop) if run.producer.appending else None
    job = None if held is None else held.run
    claim = None if job is None else stores.campaigns.claim(hop, job.job_id)
    return None if claim is None else claim.bound


def armed_caps(stores: Stores, at: CampaignCycle, *, limits: Budget, run: RunState) -> tuple[ArmedCaps, SpendCount]:
    """THE caps as they bind now, each against its own book: the campaign's spend count, this cycle's rounds closed
    after the origin, the clock of the launch in flight; and this cycle's spend count, its metered line's."""
    campaign, hop = at.campaign, at.hop
    meter = ceiling_meter(campaign.declaration.purpose)
    held = stores.campaigns.holder(hop) if run.producer.appending else None
    job = None if held is None else held.run
    started = None if job is None else epoch_seconds(job.started_at)
    cycle, count = spend_counts(stores.campaigns, stores.charges, hop, meter)
    given, armed = stores.campaigns.given_ceiling(campaign.campaign_id), limits.as_amount
    asked = Budget() if given is None else given.asked
    # The allowance's clamp of it, until what a run brought lifts the cap past it.
    asked = limits.over(asked.only(axis for axis in asked.named if getattr(asked, axis) > getattr(armed, axis)))
    used: dict[CapAxis, float | None] = {
        "rounds": rounds_closed(stores, hop),
        "wall_clock_s": None if started is None else max(0.0, time.time() - started),
    }
    caps = [
        CapReading.of(
            axis,
            asked=getattr(asked, axis),
            armed=getattr(limits, axis),
            used=used.get(axis),
            meter=meter if axis in MONEY_AXES else None,
            count=count if axis in MONEY_AXES else None,
        )
        for axis in CAP_AXIS_INFO
    ]
    return ArmedCaps.of(caps), cycle


def current_caps(stores: Stores, hop: CycleHop) -> ArmedCaps:
    """`armed_caps` read whole off the stores: what `set-limits` answers once it applied."""
    at = stores.campaigns.campaign_cycle(hop)
    run = stores.campaigns.run_state(hop)
    config = cycle_config(stores, at).config
    # Unwired yet, it stands under what its operator armed, as its first launch will.
    wired = stores.campaigns.run_limits(at) or stores.campaigns.armed_budget(at)
    limits = next_launch_limits(stores, at, config, run, wired)
    return armed_caps(stores, at, limits=limits, run=run)[0]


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


def _lookahead(state: LiveDashboard, flight: Flight, held: HeldLookahead, *, run: RunState) -> SampleLookahead:
    ceiling, in_flight, allowed = state.wiring.max_cells_in_flight, flight.out, flight.allowed
    depth, asked_abreast, *_ = effective_lookahead(held.press, ceiling)
    pressed: LookaheadCells = "max" if ceiling > 1 and held.press.cells == "max" else depth
    abreast: LookaheadAbreast = asked_abreast if ceiling > 1 else 1
    affordable, most = flight.affordable, flight.most
    held_by_money = affordable if affordable is not None and in_flight + affordable < allowed else None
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


def _verifies(
    stores: Stores, at: CampaignCycle, refused: str | None, left: float | None
) -> Callable[[DashboardCandidate, Spend[LineKey] | None, str | None], Act]:
    """The verify of a row and the most it buys, priced off its own round's spend: the archive may hold more of it than
    its row does, so the pass may buy fewer. *refused* is why the cycle admits none, *left* the campaign's dollars; *by*
    the command verifying it."""
    search = len(drawn_partition(stores.campaigns, at.hop).search_ids)
    verified, per_round = stores.campaigns.state(at.hop, CycleState.facts).verified or 0, 0
    try:
        per_round = resolved(stores, at).optimizer.round_cells(search)
    except OperatorInputError as exc:
        refused = refused or str(exc)
    address, picks = stores.campaigns.subject(at.hop).address, dict[str, str](VERIFY_STRATEGY_LABELS.items())

    def verify(row: DashboardCandidate, spent: Spend[LineKey] | None, by: str | None) -> Act:
        arm, scored = row.reading.arm, row.reading.samples.scored
        most = derive_verify_samples(
            round_cell_budget=per_round, rounds_unverified=arm.round - verified, unmeasured=search - (scored or 0)
        )
        own = NO_BILLS if spent is None else spent.where(lambda key: key.arm == arm.key).sent
        # Unknown unless a provider billed every part of it.
        billed = row.unreplayed and not (own.floor or own.rate_priced)
        each = own.reported_usd / row.unreplayed if billed else 0.0
        costs = f"about {usd_text(each * most)}" if each else "cost unknown"
        if left is not None and each * most > left:
            costs += f"; the campaign's ceiling leaves {usd_text(left)}, and it stops there"
        unread = "Never measured, so it has no level to check." if scored is None else None
        return Act(
            kind=CommandKind.VERIFY_CANDIDATE,
            sends={"address": address, "candidate_id": arm.key},
            label="Verify",
            doing="Verifying…",
            running=by is not None,
            refusal=refused or unread or (None if most else "Every training question is already measured."),
            costs=f"At most {most} questions, {costs}.",
            stops=None if by is None else Act.cancels(by, "Stop at the next question; what it measured is kept."),
            title=f"Verify {arm.label}",
            says="Asks it training questions no round measured it on, which tells whether its level holds.",
            button="Verify",
            asks=[
                Asked(field="strategy", label="Fresh questions picked", value="random", options=picks),
                Asked(
                    field="samples",
                    label="questions",
                    value="",
                    placeholder=str(most),
                    note="is no count of questions: give a whole number, or leave it blank for all of them.",
                    counts=True,
                ),
            ],
        )

    return verify


def served_dashboard(
    stores: Stores, hop: CycleHop, *, series: str | None = None, samples: frozenset[int] | None = None
) -> ServedDashboard | WarmingDashboard:
    """``series`` is the closed series' version the asker holds (`ServedDashboard.series_held`), which is not re-sent;
    ``samples`` are the picked ones each arm is read on besides its own (`Candidate.overlap`)."""
    seat = stores.campaigns.campaign_cycle(hop)
    campaign = seat.campaign
    # The read's own join, never the checkout's: the campaign's refusal moves no ledger.
    run, admission = admissions(stores, campaign, {hop: launch_ask(stores, campaign, hop)})[hop]
    state = stores.campaigns.state(hop, CycleState.dashboard)
    if state is None:
        return WarmingDashboard(
            campaign_id=hop.campaign_id,
            cycle_id=hop.cycle_id,
            run_phase=run.run_phase,
            producer=run.producer,
            admission=admission,
            stop=run.stop,
        )
    folded = stores.campaigns.run_limits(seat)
    assert folded is not None, "a folded state stands on its wiring"
    picked_apart, level_of = _on_pick(stores, seat, state, samples) if samples else (None, lambda _: None)
    # The cycle's money lines, its L4 inner runs' included.
    spend = stores.campaigns.spend(hop, LEDGER_SPEND)
    limits = next_launch_limits(stores, seat, cycle_config(stores, seat).config, run, folded)
    caps, spent_count = armed_caps(stores, seat, limits=limits, run=run)
    files, shut, left = filable(stores.identity), None, None
    try:
        refuse_verify(stores, seat)
        left = next((cap.armed - cap.used for cap in caps.caps if cap.axis == "usd" and cap.armed and cap.used), None)
    except PotterError as refused:
        shut = str(refused)
    verify = _verifies(stores, seat, shut, left)
    banked: dict[str, Any] = {name: getattr(state, name) for name in DashboardFacts.model_fields}
    wiring, flight, meter = state.wiring, state.flight, ceiling_meter(campaign.declaration.purpose)
    live = run.producer.appending
    if not live:
        # A killed run never publishes its closing zero, so it would go on reporting calls out.
        flight = flight.model_copy(update={"out": 0, "allowed": 0})
    # A hold is read against the clock, and a dead producer holds nothing.
    banked["backpressure"] = None
    checks = state.checks
    # A pass still running on the ledger that no attached run and no paid pass's job scores.
    if any(check.state == "running" for check in checks) and stores.campaigns.holder(hop) is None:
        checks = [check.orphaned() for check in checks]
    elif (held := state.backpressure) is not None:
        banked["backpressure"] = ServedBackpressure.at(held, time.time())
    book, subject = stores.commands.book(), stores.campaigns.subject(hop)
    acting = {asked.candidate_id: by for by, asked in book.acting(subject, VerifyCandidatePayload)}
    unfiled = state.unfiled()
    # The closed series' version, each part the version of an aggregate held, none a copy of a closed round: the log's
    # where each closed, each closed arm's sends, the checks a closed arm carries (an orphaned one among them), each
    # closed round's bill, which a late bill on the account's book and an inner run's ledger move, the picked
    # samples, why no arm of it is verified now, else what the ceiling leaves one, and which command verifies which.
    stamp = stable_hash(
        [
            state.closed_at,
            [row.unreplayed for row in state.line if row.reading.arm.round != unfiled],
            [filed_dump(check) for check in checks],
            [None if (bill := spend.by_round.get(r.round)) is None else str(bill.by_kind) for r in state.rounds],
            sorted(samples or ()),
            shut,
            left,
            sorted(acting.items()),
        ]
    )
    elided = stamp == series
    checked = {(check.kind, check.arm.key): check for check in checks}
    benched = {check.rows for check in checks if check.kind is MeasurementRole.BENCH}
    at = arms_at(stores, hop)
    observed = _observed(state, live=live)
    # The one arm a skip names: offered while its walk is what it would cut.
    standing = stores.campaigns.standing_rounds(hop, moment=None)
    walks = observed is not None and standing.walks_on(observed.key)
    skipped = observed if run.skip_refusal(walks=walks) is None else None

    def candidate(row: DashboardCandidate) -> Candidate:
        arm = at(row.reading.arm)
        filed, spent = arm.round != unfiled, spend.by_round.get(arm.round)
        check = checked.get((MeasurementRole.VERIFY, arm.key))
        acts = [verify(row, spent, acting.get(arm.key))]
        if skipped is not None and arm.key == skipped.key:
            says = "Accept the partial score, keep running; marks it hands-on"
            acts.append(
                Act(
                    kind=CommandKind.SKIP_SEARCHPOINT,
                    sends=acts[0].sends,
                    label=f"Skip {label_said(arm.label)}",
                    says=says,
                )
            )
        return Candidate(
            **dict(row),
            address=arm.address,
            verify=check,
            acts=[act for act in acts if act.kind in files],
            bench=checked.get((MeasurementRole.BENCH, arm.key)),
            spend=row.bill(spent, checks),
            overlap=level_of(arm) if filed else None,
        )

    # A held series is not built: what the answer says of its closed rounds, it reads off the fold's own.
    line = [candidate(row) for row in state.line if not elided or row.reading.arm.round == unfiled]
    on_line = [row.reading for row in state.line]

    def remainder(n: int) -> BilledSpend | None:
        """Every call of round *n* on none of its arms, one no arm names included."""
        own = {reading.arm.key for reading in on_line if reading.arm.round == n}
        spent = spend.by_round.get(n)
        return None if spent is None else BilledSpend.of(spent.where(lambda key: key.arm not in own))

    current = state.current_round

    def steps(n: int) -> list[RoundStep]:
        spent: Spend[LineKey] = spend.by_round.get(n, Spend())

        def bill(node: str) -> str | None:
            """``None`` on a step that filed no call: a prompt written by hand cost nobody knows what."""
            if node == current.measurement_node:
                own = spent.where(lambda key: key.kind in ("backend", "judge"))
            else:
                own = spent.where(lambda key: key.kind == "optimizer" and key.node == node)
            return SpendRow.of(own).billed_usd_text if own else None

        ran = steps_of(standing.at(n).spans, live=live)
        return [step.model_copy(update={"billed_usd_text": bill(step.node)}) for step in ran]

    banked["current_round"] = current.model_copy(update={"steps": steps(current.round)})
    led = {arm.arm.round: at(arm.arm) for arm in on_line if arm.election.leading}
    rounds = [
        r.model_copy(update={"remainder": remainder(r.round), "leading": led.get(r.round), "steps": steps(r.round)})
        for r in (() if elided else state.rounds)
    ]
    closes = state.run_standing
    selected, tested = (None, 0) if closes is None else (closes.selection, closes.candidates_tested)
    replayed = sum(1 for reading in on_line if reading.samples.cached)
    return ServedDashboard(
        **banked | {"rounds": rounds},
        measured_unit=wiring.measured_unit,
        defaults_drift=wiring.defaults_drift,
        backend_revision=wiring.backend_revision,
        campaign_id=hop.campaign_id,
        cycle_id=hop.cycle_id,
        run_phase=run.run_phase,
        producer=run.producer,
        admission=admission,
        stop=run.stop,
        picked_apart=picked_apart,
        shared=_shared(stores, seat, state),
        level_label=next((level_label(own.fitness.unit) for c in on_line if (own := c.own) and own.fitness), None),
        bench_line_n=benched.pop() if len(benched) == 1 else None,
        lookahead=_lookahead(state, flight, book.lookahead(subject), run=run),
        spend_metered=MeteredSpend.of(spend.spend, meter),
        spend_by_round=SpendByRound.of(spend.by_round),
        metered_line=metered_line(meter, count=spent_count, cap=limits, purse=_purse(stores, hop, run) or Budget()),
        cap_lines=[
            line
            for cap in caps.caps
            if cap.count is not None and cap.armed is not None
            for line in cap.terminal_lines()
        ],
        caps=caps,
        live=live,
        active=state.active if live else None,
        successor=run.successor,
        series_version=stamp,
        series_held=elided,
        line=line,
        line_count=Figure(key="candidates", tone="quiet", label="Candidates", value=f"{tested} tested"),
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
        walk=_walk(state, live=live),
        unfiled_round=unfiled,
        held_call=held_call(run.producer, state.waiting_on if live else None),
        said=run_said(state.error, run, state.rounds[-1].health if state.rounds else None, producer_row(run.producer)),
    )

from collections.abc import Callable, Iterator, Mapping, Sequence
from enum import StrEnum
from typing import Annotated, Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.domain.arm_reading import ArmReading, Crown
from promptpotter.domain.bench import BenchScore, PassAdmission
from promptpotter.domain.campaign import CampaignRunsWith, LifecycleStatus
from promptpotter.domain.command_kinds import (
    INNER_LAUNCH_REFUSAL,
    CommandKind,
    NextAct,
    RefusedKinds,
    RunAction,
    acts_filed,
)
from promptpotter.domain.command_payloads import PAYLOAD_MODELS, ForkCyclePayload
from promptpotter.domain.cycle_index import CycleIndex, RunStatus
from promptpotter.domain.cycle_paths import CyclePath
from promptpotter.domain.fork import ForkDirection, ForkSpec, ForkTrigger, lens_overrides
from promptpotter.domain.opt_search_point import Variation
from promptpotter.domain.paired_reading import ArmKey, ReadPair, level_text
from promptpotter.domain.phases import RUN_PHASE_INFO, STOP_REASON_INFO, RunState, StopReading, worded_refusal
from promptpotter.domain.records.lineage import CycleStart
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_standing import RunStanding
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.scoring import GradedParts
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.errors import ActValue
from promptpotter.shared.worded import Worded

type CycleMint = Literal["root", "fork", "inner"]


class CycleMintInfo(NamedTuple):
    word: str
    glyph: str


CYCLE_MINT_INFO: Worded[CycleMint, CycleMintInfo] = Worded(
    {"root": CycleMintInfo("root", "●"), "fork": CycleMintInfo("fork", "⑂"), "inner": CycleMintInfo("inner run", "◇")}
)
type TagKind = Literal[
    "dataset",
    "optimizer",
    "vendor",
    "mint",
    "lifecycle",
    "self_optimization",
    "campaign_name",
    "superseded",
    "untaken",
    "verdict",
]
type RankMove = Literal["up", "down", "unchanged"]


class RankMoveInfo(NamedTuple):
    glyph: str
    word: str
    tone: Tone


RANK_MOVE_INFO: Worded[RankMove, RankMoveInfo] = Worded(
    {
        "up": RankMoveInfo("▲", "moved up", "success"),
        "down": RankMoveInfo("▼", "moved down", "warn"),
        "unchanged": RankMoveInfo("·", "unchanged", "quiet"),
    }
)
DeleteKind = Literal[CommandKind.DELETE_CAMPAIGN, CommandKind.DISCARD_DRAFT]


class CandidateStanding(StrEnum):
    """What a candidate is on its cycle's record, derived once every line resolves."""

    ORIGIN = "origin"
    PROPOSED = "proposed"
    REWOUND = "rewound"
    # Rewound, and a fork's line stands on it.
    REWOUND_STOOD_ON = "rewound_stood_on"
    RETIRED = "retired"


CANDIDATE_STANDING_INFO: dict[CandidateStanding, str] = {
    CandidateStanding.ORIGIN: "This cycle's ORIGIN: the specification it started from, measured.",
    CandidateStanding.PROPOSED: "A candidate this cycle proposed.",
    CandidateStanding.REWOUND: "Rewound: its cycle re-ran this round in place after a fork was "
    "cut from it. It stays as the record of what ran.",
    CandidateStanding.REWOUND_STOOD_ON: "Rewound: its cycle re-ran this round in place after a "
    "fork was cut from it. It stays as the record of what ran, and a fork's line stands on it.",
    CandidateStanding.RETIRED: "Retired: the run branched and continued in the cycle that took "
    "its place. It stays as the record of what ran, its line as it ran.",
}
assert CANDIDATE_STANDING_INFO.keys() == set(CandidateStanding)

# A step window: what one request is served, and the most a store's fold keeps.
DEFAULT_STEP_LIMIT = 200
MAX_STEP_LIMIT = 1000


class HierarchyTag(FrozenModel):
    """One chip an entry wears, worded by the server."""

    kind: TagKind
    value: str = Field(description="What a surface routes on: a slug, vendor id, mint, address.")
    label: str = Field(description="The chip as it reads.")


class HierarchySpan(FrozenModel):
    opened_at: str
    last_at: str = Field(description="The newest activity under the entry.")


READ_ONLY = worded_refusal("read_only", "You read this run; acting on it is not yours.")


RUN_ACTION_WORDS: Worded[RunAction, str] = Worded({"pause": "Pause run", "resume": "Resume run", "start": "Start run"})
#: How every surface words a cycle's last launch's refusal beside the offer it never withholds.
REFUSED_WITH_WORDS: Worded[Literal["refused_with"], str] = Worded({"refused_with": "Last launch refused"})


def _said(refusal: Refusal) -> dict[str, object]:
    """What a refusal says, as served: a kept one read back off its line equals the live one it was."""
    return refusal.model_dump(mode="json", include={"code", "message", "details"})


class RunAdmission(FrozenModel):
    """What the one run control offers: a cycle's run verbs, its campaign's refusal and its reader's kinds."""

    offers: RunAction | None = Field(description="The verb offered; null where none is.")
    label: str | None = Field(description="The offered verb's words; null where none is.")
    refusal: Refusal | None = Field(description="Why none is offered; null where one is.")
    payload: dict[str, dict[str, ActValue]] = Field(description="What the offered start or resume sends, as served.")
    stop_acts: tuple[NextAct, ...] = Field(description="Acts past the stop its reader files, `start-run` if admitted.")
    refused_with: Refusal | None = Field(
        description="Last claim's end before any run, never a bar; null once claimed, or where `refusal` says the same."
    )

    @staticmethod
    def launches(run: RunState) -> bool:
        """A resume files what a start does."""
        action = RUN_PHASE_INFO[run.run_phase].action
        return action in CommandKind.START_RUN.run_actions

    @classmethod
    def of(cls, run: RunState, *, launch_refusal: Refusal | None, filable: tuple[CommandKind, ...]) -> RunAdmission:
        """Read only through `admission.py::admitted`: a verb either input refuses is not offered."""
        info = RUN_PHASE_INFO[run.run_phase]
        pausing = info.action == "pause"
        # The phase's verb is refused by the def its handler raises, read whole.
        declined = run.pause_refusal if pausing else run.start_refusal
        refusal = info.refusal if info.action is None else declined
        refuses_launch = cls.launches(run) and (launch_refusal is not None or run.runs_on is not None)
        # The refusal the offer says, as raised, before it is worded as the act it bars.
        says = refusal
        if refuses_launch and refusal is None and launch_refusal and (action := info.action):
            # A preflight refusal names the act it bars, the dock's collapsed line being its head.
            said = f"{RUN_ACTION_WORDS[action]} is refused: {launch_refusal.message}"
            refusal, says = Refusal(**{**dict(launch_refusal), "message": said}), launch_refusal
        if refusal is None:
            # The run asks its verb alone: a reader who may not file it reads the run.
            if info.action and not any(info.action in k.run_actions for k in filable):
                refusal = READ_ONLY
        elif refusal.next_acts:
            # Its own refusal stands with the acts past it its reader files; none, it reads the run.
            if filed := acts_filed(refusal.next_acts, filable):
                refusal = Refusal(**{**dict(refusal), "next_acts": filed})
            else:
                refusal, says = READ_ONLY, None
        stop = None if run.stop is None else run.stop.stop_reason
        named = () if stop is None else STOP_REASON_INFO[stop].next_acts
        acts = acts_filed(tuple(a for a in named if not refuses_launch or a.kind != "start-run"), filable)
        offers = info.action if refusal is None else None
        ended = run.refused_with
        if ended is not None and says is not None and _said(ended) == _said(says):
            # The last claim's end the offer's own refusal says is said once, by the offer, at every door.
            ended = None
        return cls(
            offers=offers,
            label=offers and RUN_ACTION_WORDS[offers],
            refusal=refusal,
            payload={} if pausing else {k: v for act in acts for k, v in act.payload.items()},
            stop_acts=acts,
            refused_with=ended and Refusal(**{**dict(ended), "next_acts": acts_filed(ended.next_acts, filable)}),
        )


class HierarchyState(FrozenModel):
    status: RunStatus
    attached: bool = Field(description="A process holds this cycle, running or launching it.")
    stop: StopReading | None = Field(description="Why the run reads paused or ended, or null.")
    admission: RunAdmission
    intervened: bool = Field(description="An operator intervened by hand: not purely reproducible.")

    @classmethod
    def of(
        cls, run: RunState, index: CycleIndex | None, *, lifecycle: LifecycleStatus, admission: RunAdmission
    ) -> HierarchyState:
        return cls(
            status=RunStatus.of(run, lifecycle=lifecycle),
            attached=run.producer.attached,
            stop=run.stop,
            admission=admission,
            intervened=index is not None and index.human_intervened,
        )


class CampaignFacts(FrozenModel):
    label: str | None = Field(description="The operator's own name for it; null where none.")
    root: str = Field(description="The root cycle's address.")
    root_cycle_id: str = Field(description="The root cycle's id: campaigns of one specification share it.")
    root_label: str = Field(description="The root cycle's served `label`.")
    live_cycle: str = Field(description="The cycle holding the line: the root or a supersede.")
    lifecycle: LifecycleStatus
    runs_with: CampaignRunsWith | None = Field(description="What the root cycle runs with; null where unresolved.")
    deep: CampaignDeep | None = Field(description="The subtree read's facts; null in the listing.")


class CampaignDeep(FrozenModel):
    deletable_stubs: int = Field(description="What `cleanup-empty-cycles` deletes now; 0 where its reader may not.")
    filable: list[CommandKind] = Field(description="The kinds this read's reader may file.")
    filable_refusals: list[RefusedKinds] = Field(
        description="The kinds outside `filable`, grouped by what a control for one says."
    )
    candidates: int = Field(ge=0, description="Its own cycles' candidates; a nested campaign's are its own.")


class CycleSpawn(FrozenModel):
    """Where a fork was cut from its parent's line, as an event."""

    parent: str = Field(description="The address of the cycle it branched from.")
    cut_round: int = Field(description="The first round it ran itself.")
    said: Said = Field(description="The cut: its glyphs, whether a person steered it, where the line goes on.")

    @classmethod
    def of(cls, parent: str, cut_round: int, fork: ForkSpec) -> CycleSpawn:
        steered = fork.trigger is ForkTrigger.OPERATOR_STEERED
        supersede = fork.direction is ForkDirection.SUPERSEDE
        said = Said(
            key="spawn",
            tone="quiet",
            label=("✎" if steered else "") + ("↳" if supersede else ""),
            value="steered" if steered else None,
            detail="↳ this branch is the line — the parent keeps what it was cut from" if supersede else None,
        )
        return cls(parent=parent, cut_round=cut_round, said=said)


class CycleEntryFacts(FrozenModel):
    mint: CycleMint = Field(description="How the cycle was minted; the `mint` tag renders it.")
    spawn: CycleSpawn | None = Field(description="Null on a root, and on a cut from another tree.")
    task: str | None = Field(description="The outer panel cell an L4 inner cycle measures.")
    line_live: str = Field(description="The cycle holding its supersede line now: itself until a fork takes its line.")
    standing: RunStanding | None = Field(description="Null before round 0 closes.")
    rounds_closed: int = Field(description="Rounds closed AFTER the origin.")
    elects_on: str | None = Field(
        description="The campaign part its newest election elected on, by name; null before one."
    )
    graded_parts: GradedParts | None = Field(
        description="Each role's part, as the campaign's knob names it: a column is the elected one where its role's "
        "part is `elects_on`, and none is where no role's is. Null where the campaign's config is unread."
    )
    composite_formula: str | None = Field(
        description="The text of the part `graded_parts.composite` names, as the cycle scores it; null before it scores."
    )
    bench: BenchScore | None = Field(description="The bench, on the cycle holding the line; null elsewhere.")
    verify: PassAdmission | None = Field(description="Whether `verify-candidate` is admitted now; null under a moment.")
    deep: CycleDeep | None = Field(description="The subtree read's facts; null in the listing.")


class CycleDeep(FrozenModel):
    lens_criterion: str | None = Field(
        description="The evaluator part's formula the request's lens reads it under, or null."
    )
    lens_shift: LensShift | None = Field(description="How the lens reorders its candidates; null without a rank.")
    lens_fork: LensFork | None = Field(
        description="Where a fork applying the lens or sample mask cuts; null without either, and on a line forked "
        "after an ancestor's parting, which parts on no round of its own (its fork is that ancestor's)."
    )
    origin: str | None = Field(description="The round-0 arm its standing pairs against; null on a branch cut before.")
    from_candidate: str | None = Field(description="The candidate a fork hangs from, if its line ran it, or null.")
    rests_on: list[str] | None = Field(
        description="The closure, by address, of the candidate the run hangs from (a fork's from-candidate, an inner "
        "run's host): an edit to any of them leaves its numbers describing a setup nothing would run. Empty on a "
        "root no candidate produced; null where its record names a producer this read does not hold: unknown."
    )
    unreadable_inner: list[UnreadableEntry] = Field(
        description="Inner campaigns under it whose manifest or ledger is unreadable."
    )


class UnreadableEntry(FrozenModel):
    """A campaign whose manifest or ledger this build cannot read, listed by its directory: nothing else of it is
    known."""

    campaign_id: str
    fault: str = Field(description="Why its manifest or ledger is unreadable, and its remedy.")


class LensFork(FrozenModel):
    """The round a fork carrying the lens is cut at: where record and re-reading part."""

    round: int = Field(description="The first round the re-reading decides otherwise, or dims, else the next round.")
    parts: bool = Field(description="The re-reading parts from the record at `round`.")
    lede: Said = Field(description="Where they part, then what applying the lens keeps, or why no fork applies it.")
    press: ForkCyclePayload | None = Field(
        description="The `fork-cycle` press laying the lens's evaluator part from `round` on the full bank, "
        "posted as served; null where no fork carries this read, for the reason `lede` gives."
    )

    @classmethod
    def at(
        cls, round_: int, *, parts: bool, path: CyclePath, lensed: tuple[str, str] | None, sampled: bool, replays: bool
    ) -> LensFork:
        """The cut at *round_* of the cycle at *path*, its press laying the *lensed* evaluator part from it, unless no
        round is kept (its optimizer was edited since round 0) or a `LensForkBar` stands, which the lede then says.
        *replays*: the rounds were sent under the reply form the part asks (`launching.py::fork_lay`)."""
        way: LensForkWay = "held" if not parts else "parts" if round_ else "none_kept"
        bars: dict[LensForkBar, bool] = {
            "inner": len(path) > 1,
            "sampled": sampled,
            "no_part": lensed is None,
            "other_reply": not replays,
        }
        bar = next((why for why, stands in bars.items() if stands), None)
        *lead, applied = LENS_FORK_WORDS[way]
        kept = f"{round_} measured round" + ("" if round_ == 1 else "s")
        applied = applied.format(at=round_, kept=kept) if bar is None else LENS_FORK_BAR_WORDS[bar]
        label, value, sub = (w.format(at=round_, last=round_ - 1, applied=applied) for w in lead)
        press = None
        if bar is None and way != "none_kept":
            start = CycleStart(config_overrides=lens_overrides(lensed))
            press = ForkCyclePayload(address=path[0].address, round=round_, start=start, keep_rounds=True)
        lede = Said(key=f"lens_fork_{way}", tone="quiet", label=label, value=value, sub=sub)
        return cls(round=round_, parts=parts, lede=lede, press=press)


type LensForkWay = Literal["parts", "held", "none_kept"]
# Each way's lede as its `Said` reads it: the lead, the part it stresses, the rest, and what a press then does.
LENS_FORK_WORDS: Worded[LensForkWay, tuple[str, str, str, str]] = Worded(
    {
        "parts": (
            "Under this criterion the record and the counterfactual",
            "part at round {at}",
            "— rounds 0 to {last} are a stretch both readings agree on. {applied} Nothing past that point is claimed: "
            "the run would have stood on a parent it never had, so there is no measurement to read.",
            "Applying it keeps those and continues from {at}.",
        ),
        "held": (
            "This criterion",
            "never parts from the record",
            "— every decision it re-takes lands where the run took it. {applied}",
            "Applying it keeps all {kept} and changes only what happens from round {at}.",
        ),
        "none_kept": (
            "The optimizer this run loads now",
            "is not the one that ran round 0",
            "— no measured round stands under it, so no fork keeps one: a fresh campaign reads this criterion.",
            "",
        ),
    }
)
# Why no fork applies the lens, whatever round it parts at.
type LensForkBar = Literal["inner", "sampled", "no_part", "other_reply"]
LENS_FORK_BAR_WORDS: Worded[LensForkBar, str] = Worded(
    {
        "inner": INNER_LAUNCH_REFUSAL,
        "sampled": "No fork applies a sample mask: a fork measures every sample.",
        "no_part": "No fork applies it: it lays no part of the evaluator.",
        "other_reply": "No fork applies it and keeps these rounds: it asks another reply form than they were sent under, "
        "so none would replay.",
    }
)

# Why the Candidates card has nothing to draw, by what it was handed.
type CandidatesEmpty = Literal["no_candidates", "no_reading", "no_rounds", "no_registry"]
CANDIDATES_EMPTY_WORDS: Worded[CandidatesEmpty, str] = Worded(
    {
        "no_candidates": "No candidate stands on this cycle yet: its rounds are read from the "
        "lineage, and it serves none here.",
        "no_reading": "No candidate on this cycle has a served reading yet, so there is nothing to draw.",
        "no_rounds": "No rounds on disk yet — the tree appears once round 1 lands.",
        "no_registry": "Evaluator registry loads with round 1, then candidates surface here as "
        "scoring completes — toggle these on/off to preview alternative scoring without re-running.",
    }
)


class LensShift(FrozenModel):
    top: Said = Field(description="The first by composite and by `lens_value`, worded.")
    moves: list[Said] = Field(description="Per rank move, keyed by it: its glyph and count, then its word.")


def lens_top(composite: str | None, lens: str | None, *, changed: bool) -> Said:
    """`LensShift.top`, off the labels of the firsts that stand: null where none does."""
    first, then = (NO_FIRST if c is None else c for c in (composite, lens))
    label = f"top fitness flips {first} → {then}" if changed else f"top fitness unchanged ({first})"
    return Said(key="lens_top", tone="attention" if changed else "quiet", label=label)


def rank_moves(tally: Mapping[RankMove | None, int]) -> list[Said]:
    """`LensShift.moves`, one per move: its glyph and count, then its word."""
    return [Said(key=m, tone=i.tone, label=f"{i.glyph} {tally[m]}", value=i.word) for m, i in RANK_MOVE_INFO.items()]


NO_FIRST = "no standing candidate"


class LineageDivergence(FrozenModel):
    alternative: str | None = Field(description="The candidate the lens would have elected; null where the round held.")


class MainLineStep(FrozenModel):
    round: int
    candidates: list[str] = Field(description="Whom the round crowned (at its own, the candidate).")


class RoundFacts(FrozenModel):
    round: int
    elects_on: str | None = Field(
        description="The campaign part its election elected on, by name; null if never elected."
    )


class GeneSource(FrozenModel):
    """A candidate one locus of a child may have come from, other than its main."""

    source: str | None = Field(
        description="The address of the candidate whose value it resembles; null where the tree lists none."
    )
    note: str | None = Field(
        description="SERVED: which locus resembles the source and how alike, above its parent; null where `source` is."
    )


class CandidateFacts(FrozenModel):
    """One arm a round proposed; everything measured or decided about it is its `reading`."""

    individual: str = Field(description="`OptSearchPoint.id`; not a key: it can be proposed again.")
    variations: list[Variation] = Field(description="The nodes that wrote it, in order run.")
    standing: CandidateStanding
    reading: ArmReading = Field(description="Its reading; a retired one's election as recorded.")
    selected: bool = Field(description="Its round elected it and it still stands on its line.")
    crown: Crown | None = Field(description="`reading.election.crown`; null once retired.")
    stands: bool = Field(description="Its cycle's newest crowned live candidate: the next parent.")
    main_line: list[MainLineStep] = Field(description="The line to it, origin first, read off crowns.")
    descends_from: str | None = Field(description="Its main parent, last measured before it; null at an origin.")
    donor: str | None = Field(description="Its crossover donor, last measured before it; null without one.")
    rests_on: list[str] | None = Field(
        description="Every candidate its numbers rest on, by address: itself, then its main parent's closure, its "
        "donor's and its cycle's. An edit to any of them leaves its numbers describing a setup nothing would run; "
        "null is unknown (a producer this read does not hold)."
    )
    donor_note: str | None = Field(
        description="SERVED: the loci the donor gave and none later rewrote, worded; null without a donor."
    )
    gene_sources: list[GeneSource] | None = Field(
        description="Per other moved locus, the earlier candidate closest to it, as its proposal filed; null where it filed none."
    )
    lens_value: float | None = Field(description="Its composite under the `score:` lens; null without one or verdict.")
    lens_rank_move: RankMove | None = Field(description="Its rank by `lens_value` vs composite; null where either is.")
    divergence: LineageDivergence | None = Field(description="On a crowned candidate the request's lens would replace.")
    divergent: bool = Field(description="Inside the counterfactual below a divergence.")

    @computed_field(description="SERVED: `lens_value` as a score; null beside it.")  # type: ignore[prop-decorator]
    @property
    def lens_value_text(self) -> str | None:
        return None if self.lens_value is None else level_text(self.lens_value, "score")


class _HierarchyNode(FrozenModel):
    address: str = Field(description="Server-minted and stable: the key of every row and open set.")
    parent: str | None = Field(description="The parent's address; null on a top-level campaign.")


type FigureKey = Literal[
    "state",
    "optimizer",
    "spend",
    "spend_lifetime",
    "bench",
    "rounds",
    "candidates",
    "replayed",
    "selection",
    "lift",
    "lift_per_usd",
    "lift_per_candidate",
    "time_per_lift",
    "lives",
    "fitness",
    "criterion_reads",
]


class Figure(Said):
    key: FigureKey = Field(description="Which figure, for code to look up; never shown.")


class _HierarchyEntry(_HierarchyNode):
    """A level a row or a card renders; its numbers for code are `facts`."""

    label: str = Field(description="The display name.")
    tags: list[HierarchyTag]
    figures: list[Figure] = Field(description="Its figures for a person, in row order.")
    lines: list[Said] = Field(description="Its sentences under the figures, the unread among them.")

    def tag(self, kind: TagKind) -> HierarchyTag | None:
        return next((t for t in self.tags if t.kind == kind), None)


class DeleteAct(FrozenModel):
    kind: DeleteKind
    says: str = Field(description="The payload's own sentence: what the act removes and keeps.")
    keep_results: str | None = Field(description="What `keep_results` spares; null without it.")

    @classmethod
    def of(cls, kind: DeleteKind) -> DeleteAct:
        payload = PAYLOAD_MODELS[kind]
        keep = payload.model_fields.get("keep_results")
        return cls(kind=kind, says=str(payload.__doc__), keep_results=keep and keep.description)


class _RunEntry(_HierarchyEntry):
    state: HierarchyState
    span: HierarchySpan


class HierarchyCycle(_RunEntry):
    entry_kind: Literal["cycle"] = "cycle"
    owner: str = Field(description="The address of the top-level cycle it ran under: its own where it is one.")
    facts: CycleEntryFacts
    climb: Said | None = Field(description="`RunStanding.climb`; null until lift vs origin reads.")
    said: Said | None = Field(description="The run's pinned line; null where nothing needs one.")
    children: list[Annotated[HierarchyRound | InnerCampaignOutline, Field(discriminator="entry_kind")]] = Field(
        description="Its rounds, then any unplaced inner campaign; empty in the listing."
    )


class HierarchyCampaign(_RunEntry):
    """A campaign listed, or read at its own address at any depth: its state and line stats are its line cycle's."""

    entry_kind: Literal["campaign"] = "campaign"
    facts: CampaignFacts
    children: Sequence[HierarchyCycle] = Field(description="Its cycles, root first, to `?depth=`.")


class HierarchyCandidate(_HierarchyEntry):
    """One candidate a round proposed; its children are the inner campaigns that measured it, its round's own first."""

    entry_kind: Literal["candidate"] = "candidate"
    facts: CandidateFacts
    children: list[InnerCampaignOutline]


class InnerCycleFacts(FrozenModel):
    standing: RunStanding | None = Field(description="Null before round 0 closes.")
    spawn: CycleSpawn | None = Field(description="Null on a root, and on a cut from another tree.")
    rounds_closed: int = Field(description="Rounds closed AFTER the origin.")
    deep: CycleDeep = Field(description="The subtree read's facts, the lens's among them.")

    @computed_field(  # type: ignore[prop-decorator]
        description="SERVED: the run's standing rate on its origin panel, `standing.vs_origin`'s headline `rate_b`; "
        "null before round 0 or with no read pair. A bar draws null blank, never 0."
    )
    @property
    def standing_rate(self) -> float | None:
        pair = self.standing.vs_origin if self.standing else None
        return pair.headline.rate_b if isinstance(pair, ReadPair) else None


class InnerCycleOutline(_HierarchyNode):
    """An inner cycle as its outer's read hangs it: what the outer view draws; its own address serves it whole."""

    entry_kind: Literal["inner_cycle"] = "inner_cycle"
    label: str = Field(description="The display name.")
    facts: InnerCycleFacts
    children: list[InnerCampaignOutline] = Field(
        description="Any inner campaign it holds unplaced; its rounds come at its own address."
    )


class InnerCampaignOutline(_HierarchyNode):
    """An inner campaign as its outer's read hangs it: what the outer view draws; its own address serves it whole."""

    entry_kind: Literal["inner_campaign"] = "inner_campaign"
    label: str = Field(description="The display name.")
    status: RunStatus = Field(description="Its line cycle's, as `HierarchyState.status`; no admission is read.")
    span: HierarchySpan
    note: Said | None = Field(
        description="The pass beside its round's arms that asked for it, or that no candidate holds it; None where neither."
    )
    children: list[InnerCycleOutline] = Field(description="Its cycles, root first.")


class HierarchyRound(_HierarchyNode):
    entry_kind: Literal["round"] = "round"
    facts: RoundFacts
    children: list[HierarchyCandidate] = Field(description="In slot order.")


class StepFacts(FrozenModel):
    offset: int = Field(ge=0, description="The line index in its cycle's OWN ledger; sparse.")
    ts: str = Field(description="The record's time, raised to its file predecessor's.")
    gap_before_s: float = Field(ge=0, description="Seconds since the family's last step or beat.")
    activity: Said = Field(description="The record's line, as the readout log writes it.")
    round: int | None = Field(description="The round the record names.")
    arm: ArmKey | None = Field(description="The arm the record is about, by its key.")
    candidate: str | None = Field(
        description="The candidate its round and arm name on its own cycle, by address; null where either is."
    )
    host: str | None = Field(
        description="The outer candidate whose pass asked the inner launch it is a step of, by address; null elsewhere."
    )


class HierarchyStep(_HierarchyNode):
    """One ledger record that reads as a line, under its own cycle; served in a window only."""

    entry_kind: Literal["step"] = "step"
    parent: str = Field(description="The cycle whose own ledger holds the record.")
    facts: StepFacts


class HierarchySteps(FrozenModel):
    """One window of a family's chronology, oldest-first: a cycle, its forks and inner runs."""

    steps: list[HierarchyStep]
    cursor_prev: str | None = Field(description="The cursor of the next older window; null at the family's beginning.")
    unreadable_inner: list[UnreadableEntry] = Field(description="Inner campaigns whose steps are missing: unreadable.")


HierarchyEntry = Annotated[
    HierarchyCampaign | HierarchyCycle | HierarchyRound | HierarchyCandidate | InnerCampaignOutline | InnerCycleOutline,
    Field(discriminator="entry_kind"),
]


def entries_under(entry: HierarchyEntry) -> Iterator[HierarchyEntry]:
    yield entry
    for child in entry.children:
        yield from entries_under(child)


def map_entries(entry: HierarchyEntry, fields: Callable[[HierarchyEntry], Mapping[str, object]]) -> HierarchyEntry:
    """*entry* copied with *fields*' answer for it, asked before its children are mapped beneath it."""
    return entry.model_copy(update={**fields(entry), "children": [map_entries(c, fields) for c in entry.children]})


class StartedCampaign(HierarchyCampaign):
    delete: DeleteAct = Field(DeleteAct.of(CommandKind.DELETE_CAMPAIGN), description="The Delete a listed row offers.")


class UnstartedCampaign(_HierarchyEntry):
    """An open check-in listed as a campaign: no Start has minted it; its `address` is the draft id."""

    entry_kind: Literal["unstarted"] = "unstarted"
    span: HierarchySpan
    delete: DeleteAct = DeleteAct.of(CommandKind.DISCARD_DRAFT)


# What a listing filter picks: a stored lifecycle, or the open check-ins no manifest holds.
type ListingLifecycle = Literal["unstarted", "active", "archived", "deleted", "all"]

ListedCampaign = Annotated[StartedCampaign | UnstartedCampaign, Field(discriminator="entry_kind")]


class HierarchyResponse(StrictModel):
    """Every campaign in one store: the unstarted first, then root-major and newest first."""

    entries: list[ListedCampaign]
    unreadable: list[UnreadableEntry] = Field(
        description="The campaigns no entry could be built for; an unread manifest's under no filter, as its is unknown."
    )
    docked: list[str] = Field(description="The attached cycles' addresses, in dock order.")

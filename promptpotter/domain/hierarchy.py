from __future__ import annotations

from collections.abc import Iterator, Sequence
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import Field

from promptpotter.domain.arm_reading import ArmReading, Crown, DisplayMetric
from promptpotter.domain.bench import BenchScore, PassAdmission
from promptpotter.domain.campaign import CampaignRunsWith, LifecycleStatus
from promptpotter.domain.command_kinds import CommandKind, NextAct, RunAction, acts_filed
from promptpotter.domain.command_payloads import PAYLOAD_MODELS
from promptpotter.domain.cycle_index import CycleIndex, RunStatus
from promptpotter.domain.fork import ForkDirection, ForkSpec, ForkTrigger
from promptpotter.domain.opt_search_point import Variation
from promptpotter.domain.paired_reading import ArmKey
from promptpotter.domain.phases import (
    RUN_PHASE_INFO,
    STOP_REASON_INFO,
    RunState,
    StopReading,
    worded_refusal,
)
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.run_standing import RunStanding
from promptpotter.domain.said import Said
from promptpotter.domain.spend_rollup import MeteredSpend
from promptpotter.domain.strict_model import FrozenModel, StrictModel
from promptpotter.shared.errors import ActValue
from promptpotter.shared.worded import Worded

type CycleMint = Literal["root", "fork", "inner"]
type TagKind = Literal[
    "dataset",
    "optimizer",
    "vendor",
    "mint",
    "lifecycle",
    "self_optimization",
    "arm",
    "superseded",
    "verdict",
]
type RankMove = Literal["up", "down", "unchanged"]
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
    value: str = Field(
        description="What a surface routes or branches on: the dataset slug, the vendor id, the "
        "mint word, the successor's address."
    )
    label: str = Field(description="The chip as it reads.")


class HierarchySpan(FrozenModel):
    """When an entry opened and last moved."""

    opened_at: str
    last_at: str = Field(description="The newest activity under the entry.")


READ_ONLY = worded_refusal("read_only", "You read this run; acting on it is not yours.")


RUN_ACTION_WORDS: Worded[RunAction, str] = Worded(
    {"pause": "Pause run", "resume": "Resume run", "start": "Start run"}
)


class RunAdmission(FrozenModel):
    """The launch half of a cycle's run verbs, its campaign's refusal and its reader's kinds
    joined: what the one run control offers. The loop's verbs answer off `RunState` alone, which
    no campaign moves."""

    offers: RunAction | None = Field(
        description="The verb the one run control offers; null where it offers none."
    )
    label: str | None = Field(description="The offered verb's words; null where it offers none.")
    refusal: Refusal | None = Field(
        description="Why the control offers none, with the acts past it; null where it offers one."
    )
    payload: dict[str, dict[str, ActValue]] = Field(
        description="What the offered start or resume sends beside the cycle's address: the "
        "`start-run` its stop names (a DIVERGED stop's `mode.on_divergence: fork`), sent as served."
    )
    stop_acts: tuple[NextAct, ...] = Field(
        description="The acts past the run's stop its reader files: no `start-run` where its "
        "campaign refuses every launch (archived, its definition moved) or its line runs on in a "
        "fork."
    )
    refused_with: Refusal | None = Field(
        description="How the cycle's last claim ended before any run, with the acts its reader "
        "files; null once a later job claims it."
    )

    @staticmethod
    def launches(run: RunState) -> bool:
        """The verb *run*'s phase names files a launch: a resume files what a start does."""
        action = RUN_PHASE_INFO[run.run_phase].action
        return action in CommandKind.START_RUN.run_actions

    @classmethod
    def of(
        cls,
        run: RunState,
        *,
        launch_refusal: Refusal | None,
        filable: tuple[CommandKind, ...],
    ) -> RunAdmission:
        """Read only through `admission.py::admitted`, which joins *launch_refusal* (what a launch
        on the cycle meets) and *filable* (its reader's): a verb either refuses is not offered."""
        info = RUN_PHASE_INFO[run.run_phase]
        pausing = info.action == "pause"
        declined = run.pause_refusal if pausing else run.start_refusal
        refusal: Refusal | None = None
        if info.action is None:
            refusal = info.refusal
        elif declined:
            # The phase names a verb its producer does not admit yet; a pause, an inner run and a
            # line moved on say their own refusal.
            own = pausing or run.inner or run.runs_on is not None
            refusal = worded_refusal("run_declined", declined) if own else info.refusal
        refuses_launch = cls.launches(run) and (
            launch_refusal is not None or run.runs_on is not None
        )
        if refuses_launch and refusal is None and launch_refusal and (action := info.action):
            # A preflight refusal names the act it bars, the dock's collapsed line being its head.
            said = f"{RUN_ACTION_WORDS[action]} is refused: {launch_refusal.message}"
            refusal = Refusal(**{**dict(launch_refusal), "message": said})
        if refusal is None:
            # The run asks its verb alone: a reader who may not file it reads the run.
            if info.action and not any(info.action in k.run_actions for k in filable):
                refusal = READ_ONLY
        elif refusal.next_acts:
            # Its own refusal stands with the acts past it its reader files; none, it reads the run.
            filed = acts_filed(refusal.next_acts, filable)
            refusal = Refusal(**{**dict(refusal), "next_acts": filed}) if filed else READ_ONLY
        stop = None if run.stop is None else run.stop.stop_reason
        named = () if stop is None else STOP_REASON_INFO[stop].next_acts
        acts = acts_filed(
            tuple(a for a in named if not refuses_launch or a.kind != "start-run"), filable
        )
        offers = info.action if refusal is None else None
        return cls(
            offers=offers,
            label=offers and RUN_ACTION_WORDS[offers],
            refusal=refusal,
            payload={} if pausing else {k: v for act in acts for k, v in act.payload.items()},
            stop_acts=acts,
            refused_with=(ended := run.refused_with)
            and Refusal(**{**dict(ended), "next_acts": acts_filed(ended.next_acts, filable)}),
        )


class HierarchyState(FrozenModel):
    """A run's state as one value: its status, whether it is held, the verbs."""

    status: RunStatus
    attached: bool = Field(description="A process holds this cycle, running or launching it.")
    stop: StopReading | None = Field(description="Why the run reads paused or ended, or null.")
    admission: RunAdmission
    intervened: bool = Field(
        description="An operator intervened by hand, so the run is no longer purely reproducible."
    )

    @classmethod
    def of(
        cls,
        run: RunState,
        index: CycleIndex | None,
        *,
        lifecycle: LifecycleStatus,
        admission: RunAdmission,
    ) -> HierarchyState:
        """*admission* is *run*'s with its campaign's refusal joined (`admission.py::admitted`)."""
        return cls(
            status=RunStatus.of(run, lifecycle=lifecycle),
            attached=run.producer.attached,
            stop=run.stop,
            admission=admission,
            intervened=index is not None and index.human_intervened,
        )


class CampaignFacts(FrozenModel):
    """A campaign's typed facts, for a pane or a route argument; its rows read the envelope."""

    label: str | None = Field(
        description="The operator's own name for it; null where none was given, and the envelope's "
        "`label` falls back to the dataset."
    )
    short_label: str = Field(
        description="Its name where runs stand side by side: `label`, else its dataset and the "
        "suffix that tells two runs of it apart."
    )
    root: str = Field(description="The root cycle's address.")
    root_label: str = Field(description="The root cycle's served `label`.")
    live_cycle: str = Field(
        description="The live cycle's address: the root, or the fork a supersede handed the "
        "line to."
    )
    lifecycle: LifecycleStatus
    runs_with: CampaignRunsWith | None = Field(
        description="What the root cycle runs with; null where its pipeline did not resolve."
    )
    deep: CampaignDeep | None = Field(
        description="What only the subtree read knows; null in the listing, which scans no "
        "sibling ledger and reads no candidate."
    )


class CampaignDeep(FrozenModel):
    """A campaign's facts only the subtree read knows: it scans every sibling's ledger."""

    deletable_stubs: int = Field(
        description="How many cycles `cleanup-empty-cycles` deletes here now "
        "(`opening.py::deletable_stubs`, the command's own list: no held stub counts); 0 where "
        "its reader may not file it."
    )
    filable: list[CommandKind] = Field(
        description="The kinds this read's reader may file (`command_kinds.py::filable`): what "
        "an act no read offers (limits, look-ahead, a fork, a scenario, a bank) is drawn by."
    )
    filable_refusal: Said = Field(description="What a control for a kind outside `filable` says.")
    candidates: int = Field(
        ge=0,
        description="The candidates this read serves under the campaign, at every depth it "
        "reads: the count the lineage tree draws.",
    )


class CycleSpawn(FrozenModel):
    """Where a fork was born on its parent's time line: the cut, as an event."""

    parent: str = Field(description="The address of the cycle it branched from.")
    cut_round: int = Field(
        description="The first round it ran itself: every round below it is its parent line's."
    )
    said: Said = Field(
        description="The cut worded: `label` its trigger's and direction's glyphs (empty for none), "
        "`value` who steered it, `detail` where the line continues, each null where it says none."
    )

    @classmethod
    def of(cls, parent: str, cut_round: int, fork: ForkSpec) -> CycleSpawn:
        steered = fork.trigger is ForkTrigger.OPERATOR_STEERED
        supersede = fork.direction is ForkDirection.SUPERSEDE
        by = fork.issued_by.display
        said = Said(
            key="spawn",
            tone="quiet",
            label=("✎" if steered else "") + ("↳" if supersede else ""),
            value=(f"steered by {by}" if by else "steered") if steered else None,
            detail="↳ this branch is the line — the parent keeps what it was cut from"
            if supersede
            else None,
        )
        return cls(parent=parent, cut_round=cut_round, said=said)


class CycleEntryFacts(FrozenModel):
    """A cycle's typed facts, for a pane or a route argument; its rows read the envelope."""

    mint: CycleMint = Field(description="How the cycle was minted; the `mint` tag renders it.")
    spawn: CycleSpawn | None = Field(
        description="Null on a root, and on a cycle cut from another tree."
    )
    task: str | None = Field(description="The outer panel cell an L4 inner cycle measures.")
    standing: RunStanding | None = Field(description="Null before round 0 closes.")
    rounds_closed: int = Field(description="Rounds closed AFTER the origin.")
    elects_on: DisplayMetric | None = Field(
        description="The column the cycle's newest election elected on; null before its first."
    )
    spend: MeteredSpend = Field(
        description="Its line's bill at the moment: its fork prefix's, then its own ledger's "
        "(`read_model.py::CHAIN`), what its dashboard's spend folds."
    )
    bench: BenchScore | None = Field(
        description="The campaign's bench, on the cycle holding the line, read whole at the "
        "head; null on every other cycle (the line's reads `held_elsewhere` there) and under a "
        "moment."
    )
    verify: PassAdmission | None = Field(
        description="Whether `verify-candidate` on this cycle is admitted now; null under a moment."
    )
    deep: CycleDeep | None = Field(
        description="What only the subtree read knows; null in the listing, which reads no "
        "candidate."
    )


class CycleDeep(FrozenModel):
    """A cycle's facts only the subtree read knows: it reads every candidate, under the lens."""

    lens_criterion: str | None = Field(
        description="The `per_cell` formula this cycle was read under for the request's lens — "
        "a `dials:` lens realized against this campaign's anchors, a `score:` one as given. What a "
        "fork applying the lens carries as `scoring.per_cell`. Null without one."
    )
    lens_shift: LensShift | None = Field(
        description="How the request's lens reorders this cycle's candidates. Null without a "
        "lens, and where it ranked none of them."
    )
    lens_fork: LensFork | None = Field(
        description="Where a fork applying the request's lens or sample mask cuts. Null without "
        "one."
    )
    origin: str | None = Field(
        description="The address of the arm the cycle's standing is paired against: the "
        "round-0 pick its line holds, whichever cycle ran it. Null on a branch cut at round 0 "
        "before it measured its own."
    )
    from_candidate: str | None = Field(
        description="The address of the candidate a fork hangs from: the arm its mint record "
        "names, on the cycle of its parent's line that ran it. Null on a root."
    )


class LensFork(FrozenModel):
    """Where the record and its re-reading part: the round a fork carrying the lens is cut at."""

    round: int = Field(
        description="The first round the re-reading re-elects or dims; where it parts nowhere, "
        "the next round, after every closed one."
    )
    parts: bool = Field(description="The re-reading parts from the record at `round`.")
    lede: Said = Field(description="What applying the lens keeps and where it continues.")

    @classmethod
    def at(cls, round_: int, *, parts: bool) -> LensFork:
        kept = f"{round_} measured round" + ("" if round_ == 1 else "s")
        way: LensForkWay = "parts" if parts else "held"
        label, value, sub = (
            w.format(at=round_, last=round_ - 1, kept=kept) for w in LENS_FORK_WORDS[way]
        )
        lede = Said(key=f"lens_fork_{way}", tone="quiet", label=label, value=value, sub=sub)
        return cls(round=round_, parts=parts, lede=lede)


type LensForkWay = Literal["parts", "held"]
# Each way's lede as its `Said` reads it: the lead, the part it stresses, and the rest.
LENS_FORK_WORDS: Worded[LensForkWay, tuple[str, str, str]] = Worded(
    {
        "parts": (
            "Under this criterion the record and the counterfactual",
            "part at round {at}",
            "— rounds 0 to {last} are a stretch both readings agree on. Applying it keeps those and "
            "continues from {at}. Nothing past that point is claimed: the run would have stood on a "
            "parent it never had, so there is no measurement to read.",
        ),
        "held": (
            "This criterion",
            "never parts from the record",
            "— every election it re-decides lands on the winner that was crowned. Applying it keeps "
            "all {kept} and changes only what happens from round {at}.",
        ),
    }
)

# Why the Candidates card has nothing to draw, by what it was handed.
type CandidatesEmpty = Literal["no_candidates", "no_reading", "no_rounds", "no_registry"]
CANDIDATES_EMPTY_WORDS: Worded[CandidatesEmpty, str] = Worded(
    {
        "no_candidates": "No candidate stands on this cycle yet: its rounds are read from the "
        "lineage, and it serves none here.",
        "no_reading": "No candidate on this cycle has a served reading yet, so there is nothing "
        "to draw.",
        "no_rounds": "No rounds on disk yet — the tree appears once round 1 lands.",
        "no_registry": "Evaluator registry loads with round 1, then candidates surface here as "
        "scoring completes — toggle these on/off to preview alternative scoring without "
        "re-running.",
    }
)


class LensShift(FrozenModel):
    """What the request's lens did to one cycle's candidate ordering."""

    top_changed: bool = Field(description="The lens ranks another candidate first.")
    top: Said = Field(
        description="The first by composite and by `lens_value`, worded by their labels; a "
        "first that does not stand (retired, or none ranked) reads as `NO_FIRST`."
    )
    moved_up: int
    moved_down: int
    unchanged: int


def lens_top(composite: str | None, lens: str | None, *, changed: bool) -> Said:
    """`LensShift.top`, off the labels of the firsts that stand: null where none does."""
    first, then = (NO_FIRST if c is None else c for c in (composite, lens))
    label = f"top fitness flips {first} → {then}" if changed else f"top fitness unchanged ({first})"
    return Said(key="lens_top", tone="attention" if changed else "quiet", label=label)


NO_FIRST = "no standing candidate"


class LineageDivergence(FrozenModel):
    """Where an alternative criterion would have elected someone else, on the candidate it names."""

    alternative: str | None = Field(
        description="The address of the candidate the masked criterion would have elected instead "
        "(measured, so nameable); null when the round would simply have held on origin."
    )


class MainLineStep(FrozenModel):
    """One round on the main line to a candidate."""

    round: int
    candidates: list[str] = Field(
        description="The addresses of the candidates the round's election crowned; at the "
        "candidate's own round, the candidate. Empty: the election crowned nobody."
    )


class RoundFacts(FrozenModel):
    """A round's typed facts: what its election declared."""

    round: int
    elects_on: DisplayMetric | None = Field(
        description="The column the round's election elected on (`Election.elects_on`); null on "
        "a round never elected."
    )


class GeneSource(FrozenModel):
    """A candidate one locus of a child may have come from, other than the parent it descends from."""

    locus: str = Field(description="The locus the child moved off its parent, as `node.key`.")
    source: str = Field(description="The address of the candidate whose value it resembles.")
    similarity: float = Field(
        description="How alike the child's value and the source's are, 0 to 1: a verbatim copy "
        "is 1. Always above the child's similarity to its parent on that locus."
    )


class CandidateFacts(FrozenModel):
    """One arm a round proposed; everything measured or decided about it is its `reading`."""

    individual: str = Field(
        description="`OptSearchPoint.id`. Not a key: a later round, or a fork, can propose one "
        "individual again."
    )
    variations: list[Variation] = Field(
        description="The variation nodes that wrote this individual, in the order they ran. Empty "
        "on an origin."
    )
    standing: CandidateStanding
    reading: ArmReading = Field(
        description="`reading.arm` is the key every per-cycle document of this cycle speaks; "
        "`reading.sp_hash` joins to the archive rows. A retired candidate's election is its "
        "round's as recorded: its `retired` verdict says it no longer stands."
    )
    selected: bool = Field(
        description="Its round's election selected it and it still stands on its line: false "
        "on a retired candidate, whatever `reading.election` recorded."
    )
    crown: Crown | None = Field(
        description="`reading.election.crown` while it stands on its line; null once retired."
    )
    stands: bool = Field(
        description="The newest crowned live candidate of its cycle — the parent the next round "
        "mutates from. At most one per cycle."
    )
    cycle_latest: bool = Field(description="The newest candidate its cycle proposed.")
    main_line: list[MainLineStep] = Field(
        description="The main line to THIS candidate, origin first: the line of the candidate its "
        "cycle hangs from (a fork's from-candidate, an inner cycle's host) up to the cut, each elected round of its cycle before it with the "
        "candidates crowned, then this candidate, then any later round that crowned nobody up to "
        "the next crown. Read off crowns, never `parent_ids`."
    )
    descends_from: str | None = Field(
        description="The address of the candidate its first parent, its main, was last measured as "
        "before it: the ONE edge a lineage view draws it from. Null at an origin, and where no "
        "candidate of its campaign measured that parent."
    )
    donor: str | None = Field(
        description="The address of the candidate its second parent, the donor of a crossover, was "
        "last measured as before it, of any round. Null without a second parent or a main, and "
        "where no candidate of its campaign measured it."
    )
    donated_loci: list[str] = Field(
        description="The loci, as `node.key`, its lineage records the donor gave and no later "
        "variation rewrote. Empty without a donor."
    )
    gene_sources: list[GeneSource] = Field(
        description="Per other locus it moved off its main, the one earlier candidate whose value "
        "there is closest to its own and closer than the main's, the most recently measured of a tie."
    )
    lens_value: float | None = Field(
        description="This candidate's composite fitness under the request's `score:` lens. Null "
        "without a lens, or where no row carries a verdict under it."
    )
    lens_rank_move: RankMove | None = Field(
        description="Which way the lens moved this candidate among its cycle's: its position by "
        "`lens_value` against its position by the reading's composite. Null without a lens, or "
        "where either value is."
    )
    divergence: LineageDivergence | None = Field(
        description="Set on a closed round's crowned candidate where the request's lens would "
        "have elected someone else."
    )
    divergent: bool = Field(
        description="Inside the counterfactual below a divergence — the client dims it."
    )


class _HierarchyNode(FrozenModel):
    address: str = Field(
        description="Server-minted and stable: the key of every row and every open set. A "
        "cycle's is its `CyclePath` on the wire (`encodeCyclePath`)."
    )
    parent: str | None = Field(
        description="The hierarchy parent's address; a top-level campaign's is null, an inner "
        "one's the outer cycle it sits under."
    )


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
    "fitness_terms",
]


class Figure(Said):
    """An entry's figure: a `Said` row keyed by the closed set code looks a figure up by."""

    key: FigureKey = Field(description="Which figure, for code to look up; never shown.")


class _HierarchyEntry(_HierarchyNode):
    """A level a row or a card renders: named, tagged and figured by the server; its numbers for
    code are `facts`."""

    label: str = Field(description="The display name.")
    tags: list[HierarchyTag]
    figures: list[Figure] = Field(
        description="Its figures for a person, each composed once with a value, in the order a "
        "row shows them."
    )
    lines: list[Said] = Field(
        description="Its sentences under the figures, without a value; what could not be read is "
        "among them."
    )

    def tag(self, kind: TagKind) -> HierarchyTag | None:
        return next((t for t in self.tags if t.kind == kind), None)


class DeleteAct(FrozenModel):
    """What a listed campaign's Delete files, worded by its kind's own payload."""

    kind: DeleteKind
    says: str = Field(description="The payload's own sentence: what the act removes and keeps.")
    keep_results: str | None = Field(
        description="What pressing `keep_results` spares; null where the act takes no such choice."
    )

    @classmethod
    def of(cls, kind: DeleteKind) -> DeleteAct:
        payload = PAYLOAD_MODELS[kind]
        keep = payload.model_fields.get("keep_results")
        return cls(kind=kind, says=str(payload.__doc__), keep_results=keep and keep.description)


class _RunEntry(_HierarchyEntry):
    """What only a level with a run of its own carries."""

    state: HierarchyState
    span: HierarchySpan


class HierarchyCycle(_RunEntry):
    """One cycle's run — root, fork or inner — as the listing serves it."""

    entry_kind: Literal["cycle"] = "cycle"
    facts: CycleEntryFacts
    climb: Said | None = Field(
        description="The lead line (`RunStanding.climb`): the selection's lift vs origin and vs "
        "parent, then per search dollar, per candidate tested and in worked time per unit. Its "
        "detail is the measurand they all read in. Null until the lift vs origin is read."
    )
    said: Said | None = Field(
        description="The run's pinned line from what no clock reads (`run_said`): a producer's "
        "row is its dashboard's alone. Null where nothing needs the operator."
    )
    children: list[
        Annotated[HierarchyRound | HierarchyCampaign, Field(discriminator="entry_kind")]
    ] = Field(
        description="Its rounds in round order, then any inner campaign its sandbox holds "
        "that no candidate's spawn stamp names — that one says so among its `lines`. Empty in "
        "the listing, which reads no round."
    )


class HierarchyCampaign(_RunEntry):
    """A campaign at any depth: its state and line stats are its line cycle's."""

    entry_kind: Literal["campaign"] = "campaign"
    facts: CampaignFacts
    delete: DeleteAct | None = Field(
        DeleteAct.of(CommandKind.DELETE_CAMPAIGN),
        description="The Delete a listed row offers; null under the subtree read, where an inner "
        "campaign is deleted with its outer, never on its own.",
    )
    children: Sequence[HierarchyCycle] = Field(
        description="Its cycles, root first: in the listing to `?depth=`, none at depth 0."
    )


class HierarchyCandidate(_HierarchyEntry):
    """One candidate a round proposed; its children are the inner campaigns it spawned."""

    entry_kind: Literal["candidate"] = "candidate"
    facts: CandidateFacts
    children: list[HierarchyCampaign]


class HierarchyRound(_HierarchyNode):
    """One round of a cycle's own ledger; its children are the candidates it proposed."""

    entry_kind: Literal["round"] = "round"
    facts: RoundFacts
    children: list[HierarchyCandidate] = Field(description="In slot order.")


class StepFacts(FrozenModel):
    offset: int = Field(
        ge=0,
        description="The line index in its cycle's OWN ledger — the space `?at=` and "
        "`ProjectionEnvelope.sequence` speak, so a live frame de-duplicates against a step on "
        "(cycle, offset). SPARSE: a record no line is made of is no step.",
    )
    ts: str = Field(
        description="The record's own time, raised to its file predecessor's when the two invert "
        "(records are stamped at construction but appended later)."
    )
    gap_before_s: float = Field(
        ge=0,
        description="Seconds of silence before it: since the newest step or heartbeat anywhere in "
        "the family that the window knows of; 0 where none. A heartbeat takes no slot of a "
        "window, so a long open call never serves one empty.",
    )
    activity: Said = Field(
        description="The record's line, as the readout log writes it. A `live` step with no later "
        "step on its cycle is a call still open."
    )
    round: int | None = Field(description="The round the record names.")
    arm: ArmKey | None = Field(description="The arm the record is about, by its key.")


class HierarchyStep(_HierarchyNode):
    """One ledger record that reads as a line, under its own cycle; served in a window only."""

    entry_kind: Literal["step"] = "step"
    parent: str = Field(description="The cycle whose own ledger holds the record.")
    facts: StepFacts


class HierarchySteps(FrozenModel):
    """One window of a family's chronology, oldest-first: a cycle, its forks and inner runs."""

    steps: list[HierarchyStep]
    cursor_prev: str | None = Field(
        description="Opaque cursor for the window immediately older than this one; null when "
        "this window already reaches the family's beginning."
    )


HierarchyEntry = Annotated[
    HierarchyCampaign | HierarchyCycle | HierarchyRound | HierarchyCandidate,
    Field(discriminator="entry_kind"),
]


def entries_under(entry: HierarchyEntry) -> Iterator[HierarchyEntry]:
    yield entry
    for child in entry.children:
        yield from entries_under(child)


class UnstartedCampaign(_HierarchyEntry):
    """An open check-in, listed as a campaign: no Start has minted it, so it has no cycle, cycle,
    line or run. Its `address` is the draft id Start mints from and its `delete` discards."""

    entry_kind: Literal["unstarted"] = "unstarted"
    span: HierarchySpan
    delete: DeleteAct = DeleteAct.of(CommandKind.DISCARD_DRAFT)


# What a listing filter picks: a stored lifecycle, or the open check-ins no manifest holds.
type ListingLifecycle = Literal["unstarted", "active", "archived", "deleted", "all"]

ListedCampaign = Annotated[HierarchyCampaign | UnstartedCampaign, Field(discriminator="entry_kind")]


class HierarchyResponse(StrictModel):
    """Every campaign in one store: the unstarted first, then root-major and newest first."""

    entries: list[ListedCampaign] = Field(
        description="Unstarted campaigns lead, most recently edited first; then campaigns sharing "
        "a root cycle sit together, the group of the newest first. A `campaign` or `attached` "
        "filter asks after runs, so it serves no unstarted one."
    )
    docked: list[str] = Field(
        description="The addresses of the listed cycles a producer holds (`state.attached`), in "
        "dock order (`RunPhaseInfo.dock_priority`), listing order within one priority."
    )

import enum
from collections.abc import Iterable, Sequence
from typing import Literal, NamedTuple

from pydantic import Field, computed_field

from promptpotter.domain.command_kinds import (
    INNER_ARMS_REFUSAL,
    INNER_LAUNCH_REFUSAL,
    INNER_PAUSE_REFUSAL,
    INNER_SKIP_REFUSAL,
    CommandKind,
    NextAct,
    RunAction,
)
from promptpotter.domain.refusal import Refusal
from promptpotter.domain.said import Said, Tone, said_text
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.errors import DiagnosticError, ErrorCategory, InputAuthor, ServedCode
from promptpotter.shared.worded import Worded


class CampaignPhase(enum.StrEnum):
    """The bench's phases. An optimizer's own are its llm nodes' (``LlmNode.phase``)."""

    INIT = "init"
    ORIGIN = "origin"
    PROPOSE = "propose"
    MEASURE = "measure"
    SELECT = "select"
    ADAPT = "adapt"
    # The held-out pass grading the selection, bracketed once per pass with no round.
    BENCH = "bench"
    VERIFY = "verify"


#: What a pause asked in each phase waits on; an optimizer's open step is named by its own name.
PHASE_PAUSE_WORDS: Worded[CampaignPhase, str] = Worded(
    {
        CampaignPhase.INIT: "starting up",
        CampaignPhase.ORIGIN: "scoring origin",
        CampaignPhase.PROPOSE: "generating candidates",
        CampaignPhase.MEASURE: "scoring samples",
        CampaignPhase.SELECT: "the optimizer's step",
        CampaignPhase.ADAPT: "the optimizer's step",
        CampaignPhase.BENCH: "grading on the bench set",
        CampaignPhase.VERIFY: "grading the verification pass",
    }
)
assert set(PHASE_PAUSE_WORDS) == set(CampaignPhase)
#: The same phases as a page says them to somebody waiting on the run.
PHASE_DOING_WORDS: Worded[CampaignPhase, str] = Worded(
    {
        CampaignPhase.INIT: "Starting up.",
        CampaignPhase.ORIGIN: "Asking your examples with your own prompt first, to have something to beat.",
        CampaignPhase.PROPOSE: "Writing the next versions of your prompt.",
        CampaignPhase.MEASURE: "Trying each new version on your examples.",
        CampaignPhase.SELECT: "Deciding which version goes on.",
        CampaignPhase.ADAPT: "Reading what went wrong, to know what to change next.",
        CampaignPhase.BENCH: "Checking it on examples the search never saw.",
        CampaignPhase.VERIFY: "Checking a version again on fresh examples.",
    }
)
assert set(PHASE_DOING_WORDS) == set(CampaignPhase)


class StopReason(enum.StrEnum):
    """Why a cycle's run ended or paused."""

    ROUNDS_BUDGET = "rounds_budget"
    LIVES_EXHAUSTED = "lives_exhausted"
    PAUSED = "paused"
    # The panel gate's, on a round whose panel holds an errored cell, whatever its category.
    PANEL_HOLE = "panel_hole"
    # The round before's adapter landed nothing, and its re-runs before this walk failed.
    ADAPTER_OWED = "adapter_output_owed"
    CRASHED = "crashed"
    DIVERGED = "diverged"
    OPTIMIZER_ABORT = "optimizer_abort"
    OPTIMIZER_EXHAUSTED = "optimizer_exhausted"
    # A concluding stop's, where no round closed past the origin elected an arm (a tie may still move the parent).
    NOTHING_KEPT = "nothing_kept"
    HARD_CAP = "hard_cap_reached"
    TARGET_HIT = "target_hit"
    SPEND_BUDGET = "spend_budget"
    TOKEN_BUDGET = "token_budget"
    HOST_ALLOWANCE = "host_allowance"
    WALL_CLOCK = "wall_clock"
    ORIGIN_GATE = "origin_gate"
    # Raised at the first cell the backend could not reach once its own retries were spent.
    BACKEND_UNREACHABLE = "backend_unreachable"
    # PANEL_HOLE's, where a hole's category holes on it (``ErrorCategoryInfo.holes``).
    BACKEND_HOLE = "backend_hole"
    PROVIDER_CREDIT = "provider_credit_exhausted"
    PROVIDER_THROTTLED = "provider_throttled"
    KEY_REJECTED = "key_rejected"
    PRICE_LIST_UNREACHABLE = "price_list_unreachable"
    NO_RATE = "no_rate"
    RENDER_ERROR = "render_error"
    OPTIMIZER_TIMEOUT = "optimizer_timeout"
    REBASED = "rebased_to_fork"
    PRODUCER_VANISHED = "producer_vanished"
    # One per `InputAuthor` (`REFUSAL_STOPS`): whose value a `PayloadInvalidError` refused.
    INPUT_REFUSED = "input_refused"
    OPTIMIZER_OUTPUT_REFUSED = "optimizer_output_refused"
    BACKEND_ANSWER_REFUSED = "backend_answer_refused"


class WalkEnd(enum.StrEnum):
    """Why one walk ended before its last cell while its round went on."""

    SKIP = "skip"
    STOP_RULE = "stop_rule"
    BUDGET = "budget"
    CLIENT_ERROR = "client_error"
    PARAMETER_REFUSED = "parameter_refused"
    PIPELINE_ERROR = "pipeline_error"
    CONSECUTIVE_ERRORS = "consecutive_errors"
    UNMEASURED = "cells_unmeasured"


assert not {end.value for end in WalkEnd} & {reason.value for reason in StopReason}
WALK_END_WORDS: Worded[WalkEnd, str] = Worded(
    {
        WalkEnd.SKIP: "it was skipped, its cells so far accepted",
        WalkEnd.STOP_RULE: "the stop rule had read enough",
        WalkEnd.BUDGET: "the run's cap was reached",
        WalkEnd.CLIENT_ERROR: "the model's provider refused the request",
        WalkEnd.PARAMETER_REFUSED: "the model's provider refused one of its settings",
        WalkEnd.PIPELINE_ERROR: "the pipeline failed on it",
        WalkEnd.CONSECUTIVE_ERRORS: "it failed on several cells in a row",
        WalkEnd.UNMEASURED: "several cells in a row got no answer, by no fault of the prompt",
    },
    covers=WalkEnd,
)


class RunPhase(enum.StrEnum):
    """The one run-state vocabulary every surface reads.

    - ``queued``: a launch claimed the cycle and waits for a machine slot.
    - ``starting``: a claimed launch past the queue, its process coming up.
    - ``running``: a process is attached and driving the cycle.
    - ``scoring``: a paid pass (bench, verify, noise floor) holds the cycle outside its loop.
    - ``paused``: the worker exited and the cycle stays active and resumable.
    - ``gate``: holding for the operator, at the round-0 origin gate or for a round's arms.
    - ``detached``: active with no process holding its lock; derived at the read, never stored.
    - ``terminal``: the cycle finished, and its stop reason says why.
    """

    QUEUED = "queued"
    STARTING = "starting"
    RUNNING = "running"
    SCORING = "scoring"
    PAUSED = "paused"
    GATE = "gate"
    DETACHED = "detached"
    TERMINAL = "terminal"


LaunchStage = Literal[RunPhase.QUEUED, RunPhase.STARTING]


class PauseCause(enum.StrEnum):
    """What paused a run, beside the stop reason that says how the cycle was left."""

    COMMAND = "command"
    # The run this one measures FOR was paused (an L4 inner cycle under its outer's pause).
    ENCLOSING = "enclosing"
    # An interrupt signal reached the process with no command behind it.
    INTERRUPT = "interrupt"
    # Cancelled by its host: the L4 outer sample deadline, an embedder, a withdrawn launch.
    CANCELLED = "cancelled"
    # The launch reached the round allowance it was started with (``start-run {step_rounds}``).
    STEP = "step"
    # An adapter's round output stayed owed past its re-runs (``StopReason.ADAPTER_OWED``).
    OWED = "owed"


def stop_said(stop_reason: StopReason | None, *, cause: PauseCause | None, detail: str) -> str:
    """A stop as every door words it: its label, a pause's its cause ("Paused by interrupt"), then
    what said so, in the declarer's own words."""
    if cause is not None:
        label = f"Paused by {cause.value}"
    else:
        assert stop_reason is not None, "a stop no pause caused names its reason"
        label = STOP_REASON_INFO[stop_reason].label
    return f"{label}: {detail}" if detail else label


class StopReading(FrozenModel):
    """Why a cycle reads stopped: its declared stop, or an accepted pause not yet reached."""

    stop_reason: StopReason | None = Field(description="Null on an accepted pause the loop has yet to reach.")
    cause: PauseCause | None = Field(description="What paused it; null on a run that ended.")
    detail: str = Field(description="Its command's reason, or what its raiser said, in its own words.")
    site: str | None = Field(
        description="Where a failed run raised, off the traceback its error filed; null where it filed none."
    )
    at: str

    @computed_field(description="SERVED: the stop as every door words it (`stop_said`).")  # type: ignore[prop-decorator]
    @property
    def said(self) -> str:
        return stop_said(self.stop_reason, cause=self.cause, detail=self.detail)


class ProducerState(enum.StrEnum):
    """Whether a process is attached to a cycle, and whether it is getting anywhere."""

    LIVE = "live"
    # Attached, heartbeats alone past that window — legitimate while a cell is open.
    IDLE = "idle"
    # Attached, getting nowhere: no heartbeat, or only heartbeats past the wedge window, no cell open.
    WEDGED = "wedged"
    # Attached and waiting on the operator at a gate; it appends nothing until answered.
    HELD = "held"
    # No process holds the cycle, and its last word was that it was running or holding at a gate: it died where it
    # stood.
    SILENT = "silent"
    # No process runs the cycle yet and a live launch has CLAIMED it.
    CLAIMED = "claimed"
    # No producer and none owed: never launched, paused, or ended.
    ABSENT = "absent"


_APPENDING = frozenset({ProducerState.LIVE, ProducerState.IDLE, ProducerState.WEDGED})

# An open cell younger than this is an ordinary call; past it, a surface names it as the hold.
CALL_HOLDS_AFTER_S = 10.0


class ProducerStateInfo(NamedTuple):
    """No defaults: a new state states every column."""

    tone: Tone
    label: str
    detail: str | None


PRODUCER_STATE_INFO: Worded[ProducerState, ProducerStateInfo] = Worded(
    {
        ProducerState.LIVE: ProducerStateInfo("live", "Running", None),
        ProducerState.IDLE: ProducerStateInfo("live", "Running", None),
        ProducerState.WEDGED: ProducerStateInfo("warn", "Run wedged", "heartbeats only"),
        ProducerState.HELD: ProducerStateInfo("attention", "Waiting on the operator", None),
        ProducerState.SILENT: ProducerStateInfo(
            "warn", "Run went silent", "its producer is gone — Start relaunches from the last closed round"
        ),
        ProducerState.CLAIMED: ProducerStateInfo("live", "Starting", None),
        ProducerState.ABSENT: ProducerStateInfo("quiet", "No producer", None),
    },
    covers=ProducerState,
)


class ProducerReading(FrozenModel):
    """One cycle's producer as served: its state and its two server-measured clocks."""

    state: ProducerState
    attached: bool = Field(description="A process holds this cycle, running or launching it.")
    appending: bool = Field(description="That process is walking the loop, so the transient indicators are live.")
    silent_for_s: float | None = Field(description="Seconds since the last non-heartbeat record, or null.")
    # Off the wire: its one reader is the served `held_call`, which words it.
    open_for_s: float | None = Field(None, exclude=True)

    @classmethod
    def of(
        cls, state: ProducerState, *, silent_for_s: float | None = None, open_for_s: float | None = None
    ) -> ProducerReading:
        appending = state in _APPENDING
        open_s = open_for_s if appending else None
        silent_s = silent_for_s if appending else None
        return cls(
            state=state,
            attached=appending or state in (ProducerState.HELD, ProducerState.CLAIMED),
            appending=appending,
            silent_for_s=silent_s,
            open_for_s=open_s,
        )

    @property
    def call_holds(self) -> bool:
        """The waited-on cell has been open past `CALL_HOLDS_AFTER_S`: calls are taken in walk order,
        so it holds every call behind it."""
        return self.open_for_s is not None and self.open_for_s >= CALL_HOLDS_AFTER_S


def worded_refusal(code: ServedCode, said: str, *acts: NextAct) -> Refusal:
    return Refusal(code=code, message=said, details={}, next_acts=acts)


# `RunState`'s inner branches say each kind's row's sentence (`Row.on_inner`), as the refusing command and the served
# offer do.
# What a loop press says of a cycle no run holds: its run state's, and its handler's for an ask that found no job
# holding the cycle (`cycle_acts.py::accepted_standing`).
PAUSE_NO_RUN = worded_refusal("run_declined", "No run of this cycle is in flight to pause.")
SKIP_NO_WALK = worded_refusal("run_declined", "No searchpoint is being scored to skip.")
ARMS_NO_GATE = worded_refusal("run_declined", "This cycle is not holding for a round's arms.")
LOOKAHEAD_NO_RUN = worded_refusal("run_declined", "No run of this cycle is in flight to hold calls ahead for.")


def skip_unwalked(candidate_id: str) -> Refusal:
    """What a skip naming a candidate with no walk open or to come in the round is told."""
    return worded_refusal("run_declined", f"Candidate {candidate_id} has no walk left to skip in this round.")


def arms_offered(drafts: Sequence[Said]) -> Refusal:
    """What an answer naming no arm is told: what the hold asks, and each draft it offers."""
    asked = "keep a draft by its index, add an arm of your own, or both" if drafts else "every arm it measures is yours"
    said = f"This round holds for its arms: {asked}."
    return Refusal(code="run_declined", message=said, details={}, notes=tuple(said_text(draft) for draft in drafts))


class RunState(NamedTuple):
    """``inner``: the cycle is an L4 inner run, which answers every run verb for itself.

    ``drafts`` and ``held_at`` (its declaration's stamp, which names it) are the standing hold's
    own, set only while the phase is ``gate``."""

    run_phase: RunPhase
    producer: ProducerReading
    # Set where the cycle reads paused or terminal: its stop, whose next acts its relaunch fills.
    stop: StopReading | None = None
    inner: bool = False
    drafts: tuple[Said, ...] = ()
    held_at: str = ""
    # The fork a supersede moved this cycle's line to: a launch here would run the line twice.
    runs_on: str | None = None
    # How its last claim ended before any run, as its release filed it; ``None`` once one claims it.
    refused_with: Refusal | None = None

    @property
    def resumable(self) -> bool:
        """A launch may take this cycle up, and a rewrite of its ledger races nobody."""
        return not self.producer.attached

    @property
    def successor(self) -> Said | None:
        """The one sentence naming the fork this cycle's line runs on; null where it is its own."""
        if self.runs_on is None:
            return None
        return Said(
            key="superseded",
            tone="attention",
            label=f"Its line runs on in fork {self.runs_on}: open that cycle to run, pause or limit it.",
            value=self.runs_on,
        )

    @property
    def superseded_refusal(self) -> Refusal | None:
        """Why a cycle its line left takes nothing that stands for its runs: no run reads it there."""
        return None if self.successor is None else worded_refusal("run_declined", self.successor.label)

    @property
    def start_refusal(self) -> Refusal | None:
        """Why `start-run` / `resume` is refused, as its handler raises and its offer serves; null where
        one is admitted. An inner or superseded cycle is refused even where resumable."""
        if self.inner:
            return worded_refusal("run_declined", INNER_LAUNCH_REFUSAL)
        if (left := self.superseded_refusal) is not None:
            return left
        if self.resumable:
            return None
        return RUN_PHASE_INFO[self.run_phase].refusal or worded_refusal(
            "run_declined", "A run of this cycle is in flight. Pause it or let it end, then ask again."
        )

    @property
    def pause_refusal(self) -> Refusal | None:
        """Why `pause` is refused; null where it is admitted."""
        if self.inner:
            return worded_refusal("run_declined", INNER_PAUSE_REFUSAL)
        return None if self.producer.attached else PAUSE_NO_RUN

    @property
    def _walking(self) -> bool:
        # A skip and a look-ahead are spent by a walk: accepted anywhere else, the next launch would drop them.
        return RUN_PHASE_INFO[self.run_phase].walks and self.producer.appending

    @property
    def skip_refusal(self) -> Refusal | None:
        """Why `skip-searchpoint` is refused; null where it is admitted."""
        if self.inner:
            return worded_refusal("run_declined", INNER_SKIP_REFUSAL)
        return None if self._walking else SKIP_NO_WALK

    @property
    def lookahead_refusal(self) -> Refusal | None:
        """Why `set-sample-lookahead` for ONE round is refused; null where it is admitted. `auto`
        is a mode and a disarm removes an arming, so neither needs a walk and neither is refused but where the line
        left the cycle (`superseded_refusal`). A launch still starting takes it too: its run boundary spares what its own hold was asked."""
        if self._walking or self.run_phase in (RunPhase.QUEUED, RunPhase.STARTING):
            return None
        return LOOKAHEAD_NO_RUN

    def arms_refusal(self, keep: Sequence[int], *, authored: int) -> Refusal | None:
        """Why `submit-arms` keeping the drafts at *keep* beside *authored* arms is refused; null where it is
        admitted. One naming no arm is answered with the drafts."""
        if self.inner:
            return worded_refusal("run_declined", INNER_ARMS_REFUSAL)
        if self.run_phase is not RunPhase.GATE:
            return ARMS_NO_GATE
        if not keep and not authored:
            return arms_offered(self.drafts)
        if not keep:
            return None
        if not self.drafts:
            return worded_refusal("run_declined", "No proposer ran this round, so there is no draft to keep.")
        if stray := sorted(i for i in keep if i >= len(self.drafts)):
            return worded_refusal(
                "run_declined", f"This round holds drafts 0 to {len(self.drafts) - 1}; there is no draft {stray}."
            )
        return None


class RunPhaseInfo(NamedTuple):
    """What one run phase is, for every surface that names or tests it."""

    label: str
    # The mark drawn beside a run's row; a terminal run's is its stop's (`stop_mark`).
    glyph: str
    tone: Tone
    walks: bool
    settled: bool
    awaits_operator: bool
    dock_priority: int
    action: RunAction | None
    # What the run control answers where the phase offers no verb, or its producer declines the
    # one it names; `None` where the phase's verb stands alone.
    refusal: Refusal | None


QUEUE_STARTS_ITSELF = "it starts by itself when a slot frees"


RUN_PHASE_INFO: Worded[RunPhase, RunPhaseInfo] = Worded(
    {
        RunPhase.QUEUED: RunPhaseInfo(
            "Queued",
            "…",
            "quiet",
            False,
            False,
            False,
            2,
            None,
            worded_refusal("run_queued", f"Queued — {QUEUE_STARTS_ITSELF}."),
        ),
        RunPhase.STARTING: RunPhaseInfo(
            "Starting", "◌", "live", False, False, False, 1, None, worded_refusal("run_starting", "Starting up…")
        ),
        RunPhase.RUNNING: RunPhaseInfo("Running", "●", "live", True, False, False, 1, "pause", None),
        # No loop walks it, so a skip or a look-ahead has nothing to spend; the one stop reaches it.
        RunPhase.SCORING: RunPhaseInfo("Scoring", "◐", "live", False, False, False, 1, "pause", None),
        # Asked to pause, an attached producer runs on to its checkpoint.
        RunPhase.PAUSED: RunPhaseInfo(
            "Paused",
            "‖",
            "quiet",
            False,
            False,
            False,
            2,
            "resume",
            worded_refusal("run_stopping", "Stopping at its next checkpoint."),
        ),
        # Blocked on the operator, so it leads the dock; its act answers the arms it holds for. The verb
        # alone: a hold with no draft (authored) takes `arms`, one with drafts `keep` too, as its own line says.
        RunPhase.GATE: RunPhaseInfo(
            "Holding",
            "◆",
            "attention",
            False,
            False,
            True,
            0,
            None,
            worded_refusal(
                "run_held", "Holding for you — the chat says what it waits on.", NextAct(kind=CommandKind.SUBMIT_ARMS)
            ),
        ),
        RunPhase.DETACHED: RunPhaseInfo(
            "Detached", "⊘", "warn", False, False, False, 3, "start", worded_refusal("run_detached", "Producer gone.")
        ),
        RunPhase.TERMINAL: RunPhaseInfo(
            "Ended",
            "?",
            "quiet",
            False,
            True,
            False,
            3,
            "start",
            worded_refusal("run_ending", "Writing its last files."),
        ),
    },
    covers=RunPhase,
)


def run_phase_label(run_phase: RunPhase, stop_reason: StopReason | None) -> str:
    if run_phase is not RunPhase.TERMINAL:
        return RUN_PHASE_INFO[run_phase].label
    return "—" if stop_reason is None else STOP_REASON_INFO[stop_reason].label


class StopOutcome(enum.StrEnum):
    """``PAUSED`` is the ONLY non-terminal outcome: the worker exited, the cycle keeps no ``finished_at``."""

    SUCCESS = "success"
    HALTED = "halted"
    FAILED = "failed"
    PAUSED = "paused"

    @property
    def exit_code(self) -> int:
        """All a shell, a CI wrapper or a spawning server reads; a pause exits as an interrupt does."""
        return {StopOutcome.FAILED: 1, StopOutcome.PAUSED: 130}.get(self, 0)


class StopCategory(enum.StrEnum):
    SEARCH = "search"
    LIMIT = "limit"
    BUDGET = "budget"
    OPERATOR = "operator"
    EXTERNAL = "external"
    FAILURE = "failure"


class StopReasonInfo(NamedTuple):
    """No defaults, on purpose."""

    label: str
    outcome: StopOutcome
    category: StopCategory
    has_traceback: bool
    next_step: str
    grades_selection: bool
    next_acts: tuple[NextAct, ...]


# `next_step` states the fact past
# the stop in every surface's words, naming no verb or file; `next_acts` are the acts it names.
STOP_REASON_INFO: Worded[StopReason, StopReasonInfo] = Worded(
    {
        StopReason.ROUNDS_BUDGET: StopReasonInfo(
            "Rounds budget reached",
            StopOutcome.SUCCESS,
            StopCategory.LIMIT,
            False,
            "Every allowed round ran. If the curve was still moving, raise the rounds cap and resume; "
            "else read the review.",
            True,
            (
                NextAct(kind=CommandKind.SET_LIMITS, field="budget.rounds", value="more"),
                NextAct(kind=CommandKind.START_RUN),
                NextAct(reads="readout.log"),
            ),
        ),
        StopReason.TARGET_HIT: StopReasonInfo(
            "Target reached", StopOutcome.SUCCESS, StopCategory.SEARCH, False, "", True, ()
        ),
        StopReason.LIVES_EXHAUSTED: StopReasonInfo(
            "Out of lives", StopOutcome.SUCCESS, StopCategory.SEARCH, False, "", True, ()
        ),
        StopReason.HARD_CAP: StopReasonInfo("Arm cap", StopOutcome.SUCCESS, StopCategory.LIMIT, False, "", True, ()),
        StopReason.OPTIMIZER_EXHAUSTED: StopReasonInfo(
            "Optimizer out of moves", StopOutcome.SUCCESS, StopCategory.SEARCH, False, "", True, ()
        ),
        # SUCCESS read as "concluded on its own terms": an L4 cell measures a run that kept nothing.
        StopReason.NOTHING_KEPT: StopReasonInfo(
            "Nothing kept",
            StopOutcome.SUCCESS,
            StopCategory.SEARCH,
            False,
            "No version did better than the prompt it started from, so that one stands. Read why they fell short, "
            "then start a run that searches otherwise, or go on with this one.",
            True,
            (
                NextAct(reads="readout.log"),
                NextAct(kind=CommandKind.MINT_CAMPAIGN),
                NextAct(kind=CommandKind.START_RUN),
            ),
        ),
        StopReason.REBASED: StopReasonInfo(
            "Rebased to fork", StopOutcome.SUCCESS, StopCategory.SEARCH, False, "", False, ()
        ),
        StopReason.PAUSED: StopReasonInfo(
            "Paused",
            StopOutcome.PAUSED,
            StopCategory.OPERATOR,
            False,
            "Resuming picks it up at the next checkpoint.",
            False,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        StopReason.PANEL_HOLE: StopReasonInfo(
            "Panel left holed",
            StopOutcome.HALTED,
            StopCategory.LIMIT,
            False,
            "The round is discarded, each hole named by its category and error: resuming re-measures the holes alone. "
            "One that comes back fails the same way each time: mend what its error names, or turn the panel gate off, "
            "which elects on the holed panel.",
            True,
            (NextAct(field="optimization.panel_gate", value="off"), NextAct(kind=CommandKind.START_RUN)),
        ),
        StopReason.ADAPTER_OWED: StopReasonInfo(
            "Adapter output owed",
            StopOutcome.PAUSED,
            StopCategory.FAILURE,
            False,
            "The round before's adapter landed nothing in its re-runs; resuming re-runs it before the next walk.",
            False,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        StopReason.OPTIMIZER_ABORT: StopReasonInfo(
            "Optimizer abort",
            StopOutcome.HALTED,
            StopCategory.SEARCH,
            False,
            "The optimizer judged the run past recovering and said why: fix what it names, then "
            "resume, or start a fresh campaign.",
            True,
            (NextAct(kind=CommandKind.START_RUN), NextAct(kind=CommandKind.MINT_CAMPAIGN)),
        ),
        StopReason.SPEND_BUDGET: StopReasonInfo(
            "Spend budget reached",
            StopOutcome.HALTED,
            StopCategory.BUDGET,
            False,
            "The spend cap counts every launch so far, and a resume holds the bench's set-aside again: the stop "
            "names the cap that runs another cell, or says that it is not known.",
            True,
            (
                NextAct(kind=CommandKind.SET_LIMITS, field="budget.usd", value="the cap the stop names, or more"),
                NextAct(kind=CommandKind.START_RUN),
            ),
        ),
        StopReason.TOKEN_BUDGET: StopReasonInfo(
            "Token budget reached",
            StopOutcome.HALTED,
            StopCategory.BUDGET,
            False,
            "The token cap counts every launch so far, and a resume holds the bench's set-aside again: the stop "
            "names the cap that runs another cell, or says that it is not known.",
            True,
            (
                NextAct(kind=CommandKind.SET_LIMITS, field="budget.tokens", value="the cap the stop names, or more"),
                NextAct(kind=CommandKind.START_RUN),
            ),
        ),
        # Not SPEND_BUDGET: `set-limits` moves the campaign's ceiling, never the host's coupon.
        StopReason.HOST_ALLOWANCE: StopReasonInfo(
            "Host allowance used up",
            StopOutcome.HALTED,
            StopCategory.BUDGET,
            False,
            "The box's allowance for this account is spent: a resume sends on the account's own key, "
            "and a backend's sends still run on the box's key.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # A cell still open at the edge was cut; each launch's clock starts afresh.
        StopReason.WALL_CLOCK: StopReasonInfo(
            "Wall clock reached",
            StopOutcome.HALTED,
            StopCategory.BUDGET,
            False,
            "Resuming runs another launch under the same clock; the run limits move it.",
            True,
            (
                NextAct(kind=CommandKind.START_RUN),
                NextAct(kind=CommandKind.SET_LIMITS, field="budget.wall_clock_s", value=""),
            ),
        ),
        StopReason.ORIGIN_GATE: StopReasonInfo(
            "Origin gate (unhealthy origin)",
            StopOutcome.HALTED,
            StopCategory.OPERATOR,
            False,
            "Fix what the halt names, then resume: resuming re-measures the cells the origin lost, "
            "and the gate grades it again; an origin still unhealthy when resumed passes on that "
            "resume. The resume that proceeds runs the bench pass the halt skipped. An edited origin "
            "is a new campaign or an operator-steered fork at round 0: resuming refuses it.",
            False,
            (
                NextAct(kind=CommandKind.START_RUN),
                NextAct(kind=CommandKind.MINT_CAMPAIGN),
                NextAct(kind=CommandKind.FORK_CYCLE),
            ),
        ),
        StopReason.BACKEND_UNREACHABLE: StopReasonInfo(
            "Backend unreachable",
            StopOutcome.HALTED,
            StopCategory.EXTERNAL,
            False,
            "The unreached cell is a hole, not a score: restore the backend or the network it "
            "needs, then resuming re-measures it.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        StopReason.BACKEND_HOLE: StopReasonInfo(
            "Backend left a cell unanswered",
            StopOutcome.HALTED,
            StopCategory.EXTERNAL,
            False,
            "The service that answers the examples failed on one and did not recover; these are its words. "
            "Going on asks again only what went unanswered.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # Not SPEND_BUDGET: that ceiling is ours and `set-limits` moves it. This one is the provider's.
        StopReason.PROVIDER_CREDIT: StopReasonInfo(
            "Provider out of credit",
            StopOutcome.HALTED,
            StopCategory.EXTERNAL,
            False,
            "Raise the provider key's limit or top up its credit, then resume; a refused cell is a "
            "hole it re-measures.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # Not BACKEND_UNREACHABLE: the provider answered, with a refusal the run already waited out.
        StopReason.PROVIDER_THROTTLED: StopReasonInfo(
            "Provider rate-limited",
            StopOutcome.HALTED,
            StopCategory.EXTERNAL,
            False,
            "Use your own key for that provider (OpenRouter BYOK), route to another host, or wait "
            "out its quota, then resume; the refused cell is a hole it re-measures.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        StopReason.KEY_REJECTED: StopReasonInfo(
            "Key rejected",
            StopOutcome.HALTED,
            StopCategory.EXTERNAL,
            False,
            "Replace the key or token the detail names, then resume; a refused cell is a hole it re-measures.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # Not BACKEND_UNREACHABLE: the send was refused before it left, for want of a price.
        StopReason.PRICE_LIST_UNREACHABLE: StopReasonInfo(
            "Price list unreachable",
            StopOutcome.HALTED,
            StopCategory.EXTERNAL,
            False,
            "Nothing was sent and the backend is untouched: the gateway's host price list did not answer, so no send "
            "under the USD ceiling could be priced. Resume once it answers; a refused cell is a hole it re-measures.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # Not SPEND_BUDGET: no ceiling was reached; the send has no price to hold.
        StopReason.NO_RATE: StopReasonInfo(
            "No rate under the spend cap",
            StopOutcome.HALTED,
            StopCategory.BUDGET,
            False,
            "Nothing was sent: no rate bounds the call, so the dollar cap cannot be enforced for it. "
            "Run it on a provider and model the rate table prices, or drop the dollar cap and bound "
            "the run in tokens; then resume.",
            True,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        StopReason.CRASHED: StopReasonInfo(
            "Crashed",
            StopOutcome.FAILED,
            StopCategory.FAILURE,
            True,
            "The run raised an error it did not expect, and its traceback is kept; resuming re-runs "
            "from the last closed round.",
            False,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # Not CRASHED: a `PayloadInvalidError`, its author's (`REFUSAL_STOPS`); its words are the stop's.
        StopReason.INPUT_REFUSED: StopReasonInfo(
            "Input refused",
            StopOutcome.FAILED,
            StopCategory.FAILURE,
            False,
            "The run declined a value the operator wrote, as its words name it: fix it there, then resume.",
            False,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        StopReason.OPTIMIZER_OUTPUT_REFUSED: StopReasonInfo(
            "Optimizer output refused",
            StopOutcome.FAILED,
            StopCategory.FAILURE,
            False,
            "The run declined a value an optimizer wrote, as its words name it; the operator's "
            "input stands. Fork before the round to search past it, or change the optimizer.",
            False,
            (NextAct(kind=CommandKind.FORK_CYCLE),),
        ),
        StopReason.BACKEND_ANSWER_REFUSED: StopReasonInfo(
            "Backend answer refused",
            StopOutcome.FAILED,
            StopCategory.EXTERNAL,
            False,
            "The run declined a value the backend or its registry answered, as its words name "
            "it; the operator's input stands. Resume once the backend answers in its form.",
            False,
            (NextAct(kind=CommandKind.START_RUN),),
        ),
        # Declared by the REAPER; mid-round because a vanished process died at an arbitrary point.
        StopReason.PRODUCER_VANISHED: StopReasonInfo(
            "Producer vanished", StopOutcome.FAILED, StopCategory.FAILURE, False, "", False, ()
        ),
        # Like OPTIMIZER_TIMEOUT, caught by TYPE at the round loop: the closed rounds' selection stands.
        StopReason.RENDER_ERROR: StopReasonInfo(
            "Render error", StopOutcome.FAILED, StopCategory.FAILURE, True, "", True, ()
        ),
        StopReason.DIVERGED: StopReasonInfo(
            "Diverged",
            StopOutcome.FAILED,
            StopCategory.FAILURE,
            False,
            "A recorded decision no longer replays under the loaded optimizer and evaluator: fork "
            "here to branch under them, or revert the change to continue.",
            False,
            (NextAct(kind=CommandKind.START_RUN, field="mode.on_divergence", value="fork"),),
        ),
        StopReason.OPTIMIZER_TIMEOUT: StopReasonInfo(
            "Optimizer timeout", StopOutcome.FAILED, StopCategory.FAILURE, False, "", True, ()
        ),
    },
    covers=StopReason,
)

#: The same stops as a page says them to somebody who runs no optimizer for a living.
STOP_REASON_PLAIN_WORDS: Worded[StopReason, str] = Worded(
    {
        StopReason.ROUNDS_BUDGET: "It ran every round it was allowed.",
        StopReason.TARGET_HIT: "It reached the result you asked for.",
        StopReason.LIVES_EXHAUSTED: "It stopped finding better versions.",
        StopReason.HARD_CAP: "It tried as many versions as it was allowed.",
        StopReason.OPTIMIZER_EXHAUSTED: "It ran out of things to try.",
        StopReason.NOTHING_KEPT: "It found nothing better than your prompt.",
        StopReason.REBASED: "It goes on in another run.",
        StopReason.PAUSED: "Paused.",
        StopReason.PANEL_HOLE: "Some examples got no answer, so the round does not count.",
        StopReason.ADAPTER_OWED: "A step between two rounds failed. It is tried again when the run goes on.",
        StopReason.OPTIMIZER_ABORT: "The optimizer gave up, and says why.",
        StopReason.SPEND_BUDGET: "It reached your money limit.",
        StopReason.TOKEN_BUDGET: "It reached your token limit.",
        StopReason.HOST_ALLOWANCE: "The free allowance is used up.",
        StopReason.WALL_CLOCK: "It reached your time limit.",
        StopReason.ORIGIN_GATE: "Your prompt could not be measured cleanly, so nothing was tried against it.",
        StopReason.BACKEND_UNREACHABLE: "The service that answers your examples cannot be reached.",
        StopReason.BACKEND_HOLE: "The service that answers your examples failed.",
        StopReason.PROVIDER_CREDIT: "The model's provider says the key is out of credit.",
        StopReason.PROVIDER_THROTTLED: "The model's provider allows no more calls for now.",
        StopReason.KEY_REJECTED: "A key was turned down.",
        StopReason.PRICE_LIST_UNREACHABLE: "The price list did not answer, so nothing was sent.",
        StopReason.NO_RATE: "This model has no known price, so your money limit cannot hold.",
        StopReason.CRASHED: "It broke off on an error of its own.",
        StopReason.INPUT_REFUSED: "A value in the set-up cannot be used.",
        StopReason.OPTIMIZER_OUTPUT_REFUSED: "The optimizer wrote something that cannot be used.",
        StopReason.BACKEND_ANSWER_REFUSED: "The service answered in a form that cannot be read.",
        StopReason.PRODUCER_VANISHED: "The program running it went away.",
        StopReason.RENDER_ERROR: "It broke off while writing its report.",
        StopReason.DIVERGED: "The optimizer changed since this run began, so it cannot go on as it is.",
        StopReason.OPTIMIZER_TIMEOUT: "The optimizer took too long.",
    }
)
assert STOP_REASON_PLAIN_WORDS.keys() == STOP_REASON_INFO.keys()

# A next step every surface words names its acts, and no act stands without its words.
_unspelled = sorted(r.value for r, info in STOP_REASON_INFO.items() if bool(info.next_step) != bool(info.next_acts))
if _unspelled:
    raise RuntimeError(f"STOP_REASON_INFO rows {_unspelled} word a next step one surface lacks")


# A pause the run raises on itself names its own cause, whatever else reached the process.
SELF_PAUSE_CAUSE: dict[StopReason, PauseCause] = {StopReason.ADAPTER_OWED: PauseCause.OWED}
assert all(STOP_REASON_INFO[r].outcome is StopOutcome.PAUSED for r in SELF_PAUSE_CAUSE)


# The stop a `PayloadInvalidError` ends a run on: its author's, so its words and acts are theirs.
REFUSAL_STOPS: dict[InputAuthor, StopReason] = {
    InputAuthor.OPERATOR: StopReason.INPUT_REFUSED,
    InputAuthor.OPTIMIZER: StopReason.OPTIMIZER_OUTPUT_REFUSED,
    InputAuthor.BACKEND: StopReason.BACKEND_ANSWER_REFUSED,
}
assert REFUSAL_STOPS.keys() == set(InputAuthor)


def stop_reason_outcome(reason: StopReason) -> StopOutcome:
    return STOP_REASON_INFO[reason].outcome


def worst_exit(ends: Iterable[StopOutcome | None]) -> int:
    """The exit code of several runs: any failure's; else a pause's or an unfiled end's (an end
    unobserved is no success); else success's."""
    codes = {StopOutcome.PAUSED.exit_code if end is None else end.exit_code for end in ends}
    return 1 if 1 in codes else max(codes, default=0)


_OUTCOME_MARKS: dict[StopOutcome, tuple[str, Tone]] = {
    StopOutcome.SUCCESS: ("✓", "success"),
    StopOutcome.HALTED: ("■", "warn"),
    StopOutcome.FAILED: ("✕", "danger"),
    StopOutcome.PAUSED: ("‖", "warn"),
}


def stop_mark(reason: StopReason) -> tuple[str, Tone]:
    """The glyph and tone a run *reason* ended is drawn with: its outcome's (a pause's is its
    phase's), a run that concluded keeping nothing in the warning's tone."""
    glyph, tone = _OUTCOME_MARKS[STOP_REASON_INFO[reason].outcome]
    return glyph, "warn" if reason is StopReason.NOTHING_KEPT else tone


def stop_refused(reason: StopReason, *, unmeasured: int | None = None) -> DiagnosticError:
    """THE refusal a verb scoring outside a run answers a stop with: its label, then its step and
    its acts, as the stop's row words them."""
    info = STOP_REASON_INFO[reason]
    cells = "" if unmeasured is None else f", {unmeasured} cell(s) unmeasured"
    return DiagnosticError(f"{info.label}{cells}. {info.next_step}".strip(), next_acts=info.next_acts)


class ErrorCategoryInfo(NamedTuple):
    # The configuration under test answers for it, so a cell of it scores, never a hole.
    charged: bool
    # The stop a refused send (`SendRefusedError`) of it ends the run on, replayed or fresh.
    refuses: StopReason | None
    # The stop a panel holed by it halts on, the hole a re-measure may heal; else `PANEL_HOLE`.
    holes: StopReason | None


ERROR_CATEGORY_INFO: dict[ErrorCategory, ErrorCategoryInfo] = {
    ErrorCategory.CLIENT: ErrorCategoryInfo(True, None, None),
    ErrorCategory.PARAMETER_REFUSED: ErrorCategoryInfo(True, None, None),
    ErrorCategory.SERVER: ErrorCategoryInfo(False, None, StopReason.BACKEND_HOLE),
    ErrorCategory.CONNECTION: ErrorCategoryInfo(False, StopReason.BACKEND_UNREACHABLE, None),
    ErrorCategory.PROVIDER_CREDIT: ErrorCategoryInfo(False, StopReason.PROVIDER_CREDIT, None),
    ErrorCategory.PROVIDER_THROTTLED: ErrorCategoryInfo(False, StopReason.PROVIDER_THROTTLED, None),
    ErrorCategory.KEY_REJECTED: ErrorCategoryInfo(False, StopReason.KEY_REJECTED, None),
    ErrorCategory.SPEND_CEILING: ErrorCategoryInfo(False, StopReason.SPEND_BUDGET, None),
    ErrorCategory.TOKEN_CEILING: ErrorCategoryInfo(False, StopReason.TOKEN_BUDGET, None),
    ErrorCategory.HOST_ALLOWANCE: ErrorCategoryInfo(False, StopReason.HOST_ALLOWANCE, None),
    ErrorCategory.WALL_CLOCK: ErrorCategoryInfo(False, StopReason.WALL_CLOCK, None),
    ErrorCategory.PRICE_LIST_UNREACHABLE: ErrorCategoryInfo(False, StopReason.PRICE_LIST_UNREACHABLE, None),
    ErrorCategory.NO_RATE: ErrorCategoryInfo(False, StopReason.NO_RATE, None),
    ErrorCategory.PIPELINE: ErrorCategoryInfo(True, None, None),
    ErrorCategory.REPLY_UNPARSED: ErrorCategoryInfo(True, None, None),
    ErrorCategory.HALTED: ErrorCategoryInfo(True, None, None),
    ErrorCategory.UNSCOREABLE: ErrorCategoryInfo(False, None, None),
    ErrorCategory.UNKNOWN: ErrorCategoryInfo(False, None, None),
}
assert set(ERROR_CATEGORY_INFO) == set(ErrorCategory), "every ErrorCategory must take a side"
#: The hole stops a re-measure may heal.
HEALED_HOLES = frozenset(i.holes for i in ERROR_CATEGORY_INFO.values() if i.holes is not None)

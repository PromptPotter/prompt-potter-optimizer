import threading
import time
from collections.abc import Sequence
from typing import NamedTuple, assert_never

from pydantic import Field

from promptpotter.application.account import account_or_opening
from promptpotter.application.jobs.capacity import SLOT_BOUND_WORDS, SlotBound, run_limit
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.settings import settings
from promptpotter.domain.job import CampaignLaunch, Job, JobHolder, PaidCall, ScoringPass
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.shared.errors import ConflictError, LaunchRefusalReason, RateLimitedError
from promptpotter.shared.identity import IdentityContext, acting_principal
from promptpotter.shared.worded import Worded

# Per process: survives the request scope, not a restart, and each server grants a stranger its
# own rate — abuse-bound, not audit-bound.
_rate_buckets: dict[str, tuple[float, float]] = {}  # bucket key → (tokens, last_refill_ts)
_rate_lock = threading.Lock()


def _draw(bucket: str, *, burst: float, per_s: float, asked: float, take: bool) -> float:
    """What *bucket* holds now, *asked* tokens taken from it where it holds them and *take*: a refused
    ask takes nothing."""
    now = time.monotonic()
    with _rate_lock:
        held, last = _rate_buckets.get(bucket, (burst, now))
        held = min(burst, held + (now - last) * per_s)
        if take and held >= asked:
            _rate_buckets[bucket] = (held - asked, now)
        return held


class _Meter(NamedTuple):
    """An admission's rate bucket: asked before anything can refuse, debited only on admission."""

    bucket: str
    refusal: str


def _slot_meter(stores: Stores, holder: JobHolder, *, mints: bool) -> _Meter | None:
    """The launch rate (per server process) meters a stranger's fresh mint alone, as the daily ceiling (per home) does.
    The host is exempt: they bound a stranger on its key."""
    user = stores.identity.user_id
    if stores.identity.host:
        return None
    match holder:
        case CampaignLaunch(slot="machine") if mints:
            return _Meter(f"launch:{user}", "Too many campaign launches; slow down and retry shortly.")
        # Its spawner or its host meters it.
        case CampaignLaunch():
            return None
        case ScoringPass(pass_kind=verb) | PaidCall(bucket=verb):
            return _Meter(f"{verb}:{user}", f"Too many {verb} requests; slow down and retry shortly.")
        case _:
            assert_never(holder)


def slot_rate(stores: Stores, holder: JobHolder, *, mints: bool, asked: int, take: bool) -> None:
    """Refused at the slot door, and debited *asked* tokens (*take*) once it admitted, under one gate, so no two asks
    read one bucket; a refused ask spends no token."""
    if (meter := _slot_meter(stores, holder, mints=mints)) is None:
        return
    burst, per_min = settings.USER_RATE_BURST, settings.USER_RATE_PER_MIN
    if (held := _draw(meter.bucket, burst=burst, per_s=per_min / 60.0, asked=asked, take=take)) < asked:
        raise RateLimitedError(meter.refusal, retry_after_s=(asked - held) * 60.0 / per_min)


# A read is what a poll repeats, so it has the wider bucket: sized above a person opening every tab in
# a row, each mount firing its reads at once, then two tabs re-asking what the feed moved. A write is every other request, a free verb's included:
# sized above a person working a check-in by hand, each committed edit one write, none on a timer.
_REQUEST_RATES = {  # by `read`: (bucket, burst, per second, refusal)
    True: ("read", 300.0, 20.0, "Too many reads, faster than the dashboard polls; slow down and retry shortly."),
    False: ("write", 60.0, 1.0, "Too many changes in a row; slow down and retry shortly."),
}


def refuse_request_rate(identity: IdentityContext, *, read: bool) -> None:
    """The host is exempt, as from every bucket that meters a stranger. Each bucket is this server
    process's (`_rate_buckets`): N servers over one home grant N times the rate."""
    if identity.host:
        return
    bucket, burst, per_s, refusal = _REQUEST_RATES[read]
    if _draw(f"{bucket}:{acting_principal(identity).id}", burst=burst, per_s=per_s, asked=1, take=True) < 1:
        raise RateLimitedError(refusal, retry_after_s=1 / per_s)


def refused_place(stores: Stores, job_registry: JobRegistry, asked: Sequence[Job]) -> ConflictError:
    """Which limit leaves no place for each of *asked*: their campaign's runs in flight, the machine's where their places
    and the waiting ones' fill it, else their account's."""
    if beside := [job.what for job in job_registry.list_in_flight() if asked[0].follows(job) and not job.placeless]:
        return ConflictError(
            f"{' and '.join(beside)} still draws on this campaign's ceiling. Name a budget this run brings of its own, or "
            "wait until that one ends.",
            code="campaign_ceiling_held",
        )
    together = "" if len(asked) == 1 else f", and this comparison starts {len(asked)} at once"
    if job_registry.machine_full(asked):
        free = "Every run slot on this machine is taken" if not together else "This machine has too few free run slots"
        return ConflictError(f"{free}{together}. Try again once one finishes.", code="machine_busy")
    user = account_or_opening(stores)
    running = sum(j.person_launch for j in job_registry.list_running(user_id=user.user_id))
    return ConflictError(
        f"Concurrent-cycles ceiling reached ({running}/{run_limit(user.user_id, user)}{together}); stop one before "
        "starting another.",
        code="quota_exceeded",
    )


def check_daily_quota(*, stores: Stores, job_registry: JobRegistry, mints: bool, launches: int) -> None:
    """Runs before any job is asked, same gate: the campaigns prior launches made today, then the *launches* asked
    together, all admitted or none."""
    user = account_or_opening(stores)
    if mints and not stores.identity.host:
        today = campaigns_today(job_registry, user.user_id)
        if today + launches > user.max_campaigns_per_day:
            asking = "" if launches == 1 else f", and this comparison starts {launches} at once"
            raise ConflictError(
                code="quota_exceeded",
                message=(
                    f"Daily campaigns ceiling reached ({today}/{user.max_campaigns_per_day} today{asking}); resets at "
                    "UTC midnight."
                ),
            )


def campaigns_today(job_registry: JobRegistry, user_id: str) -> int:
    """The daily quota's count, off the box log alone: each campaign a launch asked today made (`Job.mints`), one
    cancelled in line or deleted since included."""
    return sum(job.mints for job in job_registry.list_launched_today(user_id=user_id))


LAUNCH_REFUSAL_LABELS: Worded[LaunchRefusalReason, str] = Worded(
    {
        LaunchRefusalReason.USED_UP: "Allowance used up",
        LaunchRefusalReason.HELD: "Allowance held",
        LaunchRefusalReason.OVER_DECLARED: "Ceiling past the allowance",
        LaunchRefusalReason.NO_KEY: "No key for a provider",
        LaunchRefusalReason.UNPRICED: "No rate bounds the cells",
    }
)
assert LAUNCH_REFUSAL_LABELS.keys() == set(LaunchRefusalReason)


class QuotaStatus(StrictModel):
    """Usage against the next launch's machine gates; the money is `/auth/coupon`'s."""

    concurrent_running: int
    concurrent_queued: int = Field(description="This account's queued launches: each starts once a slot is free.")
    max_concurrent_cycles: int = Field(
        description="Launches this account runs at once: the host's is `ceiling`; another's is set in its `user.json` "
        "by whoever runs the box."
    )
    ceiling: int = Field(description="The machine's `MACHINE_RUN_CAPACITY`.")
    bound: SlotBound | None = Field(description="`machine` while `max_concurrent_cycles` passes `ceiling`, else null.")
    campaigns_today: int
    max_campaigns_per_day: int

    @property
    def bound_text(self) -> str | None:
        """What holds its launches below its own limit; null where nothing does."""
        return None if self.bound is None else SLOT_BOUND_WORDS[self.bound].format(**self.model_dump())


def quota_status(*, stores: Stores, job_registry: JobRegistry) -> QuotaStatus:
    user = account_or_opening(stores)
    # The launches `max_concurrent_cycles` binds: a scoring pass is not among them.
    launches = [job for job in job_registry.list_in_flight(user_id=user.user_id) if job.person_launch]
    ceiling, limit = settings.MACHINE_RUN_CAPACITY, run_limit(user.user_id, user)
    return QuotaStatus(
        concurrent_running=sum(j.holds_slot for j in launches),
        concurrent_queued=sum(j.in_line for j in launches),
        max_concurrent_cycles=limit,
        ceiling=ceiling,
        bound=SlotBound.MACHINE if limit > ceiling else None,
        campaigns_today=campaigns_today(job_registry, user.user_id),
        max_campaigns_per_day=user.max_campaigns_per_day,
    )

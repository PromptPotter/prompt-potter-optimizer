from __future__ import annotations

import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import NamedTuple, assert_never

from pydantic import Field

from promptpotter.application.account import account_of, account_or_opening
from promptpotter.application.jobs.capacity import SlotBound
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.settings import settings
from promptpotter.domain.command_kinds import NextAct
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.domain.job import (
    CampaignLaunch,
    EmbeddedRun,
    InnerRun,
    Job,
    JobHolder,
    PaidCall,
    ScoringPass,
    launch_campaign,
)
from promptpotter.domain.strict_model import StrictModel
from promptpotter.infrastructure.store.stores import Stores
from promptpotter.infrastructure.store.user_store import User
from promptpotter.shared.errors import LaunchRefusalReason, PayloadInvalidError, PotterError
from promptpotter.shared.identity import (
    CAMPAIGN_BUDGET_CAP,
    IdentityContext,
    acting_principal,
    has_capability,
)
from promptpotter.shared.worded import Worded


class QuotaExceededError(PotterError):
    """A user-scoped limit refused a request — 409, a state a retry does not change, as against
    ``PayloadInvalidError``'s 422 for a malformed or unowned request. Only a retryable refusal
    serves 429 (`RateLimitedError`). Both map to one HTTP response through the ``PotterError`` seam."""

    http_status = 409


# Per process: survives the request scope, not a restart, and each server grants a stranger its
# own rate — abuse-bound, not audit-bound.
_rate_buckets: dict[str, tuple[float, float]] = {}  # bucket key → (tokens, last_refill_ts)
_rate_lock = threading.Lock()

# Sized above a person opening every tab in a row, each mount firing its reads at once
# (`e2e/cold/first-run.spec.ts`'s tab sweep is the probe), then two tabs re-asking what the feed moved.
_READ_BURST = 300.0
_READ_PER_S = 20.0


def _refilled(bucket: str, *, burst: float, per_s: float, now: float) -> float:
    """What *bucket* holds at *now*; the caller holds ``_rate_lock``."""
    held, last = _rate_buckets.get(bucket, (burst, now))
    return min(burst, held + (now - last) * per_s)


def _consume_rate_token(bucket: str, *, burst: float, per_s: float) -> bool:
    """One token or none: a refused ask takes nothing from the bucket."""
    now = time.monotonic()
    with _rate_lock:
        held = _refilled(bucket, burst=burst, per_s=per_s, now=now)
        taken = held >= 1
        _rate_buckets[bucket] = (held - 1 if taken else held, now)
        return taken


class _Meter(NamedTuple):
    """An admission's rate bucket: asked before anything can refuse, debited only on admission."""

    bucket: str
    refusal: str


def _new_campaign(stores: Stores, holder: JobHolder, hop: CycleHop | None) -> bool:
    """A stranger's fresh mint, a check-in's Start included (it names no cycle yet), never a fork
    (it names its campaign): what the launch rate (per server process) and the daily ceiling (per
    home) meter. The host is exempt: they bound a stranger on its key."""
    return not stores.identity.host and launch_campaign(holder, hop) is None


def _verb_meter(stores: Stores, verb: str) -> _Meter | None:
    if stores.identity.host:
        return None
    return _Meter(
        f"{verb}:{stores.identity.user_id}",
        f"Too many {verb} requests; slow down and retry shortly.",
    )


def _slot_meter(stores: Stores, holder: JobHolder, hop: CycleHop | None) -> _Meter | None:
    match holder:
        case CampaignLaunch():
            if not _new_campaign(stores, holder, hop):
                return None
            return _Meter(
                f"launch:{stores.identity.user_id}",
                "Too many campaign launches; slow down and retry shortly.",
            )
        case ScoringPass(pass_kind=pass_kind):
            return _verb_meter(stores, pass_kind)
        case PaidCall(bucket=bucket):
            return _verb_meter(stores, bucket)
        # Neither asks the slot door: an embedded run is a declared exemption (`opening.py::slotless_opening`).
        case EmbeddedRun() | InnerRun():
            return None
        case _:
            assert_never(holder)


def _metered_held(meter: _Meter, now: float) -> float:
    return _refilled(
        meter.bucket,
        burst=settings.USER_RATE_BURST,
        per_s=settings.USER_RATE_PER_MIN / 60.0,
        now=now,
    )


@contextmanager
def slot_rate(
    stores: Stores, holder: JobHolder, hop: CycleHop | None, *, asked: int
) -> Iterator[None]:
    """Refused at the slot door, debited *asked* tokens when its body admits: the caller holds the
    admission gate across both, so no two asks read one bucket; a refused ask spends no token."""
    if (meter := _slot_meter(stores, holder, hop)) is None:
        yield
        return
    with _rate_lock:
        held = _metered_held(meter, time.monotonic())
    if held < asked:
        raise RateLimitedError(
            meter.refusal, retry_after_s=(asked - held) * 60.0 / settings.USER_RATE_PER_MIN
        )
    yield
    now = time.monotonic()
    with _rate_lock:
        _rate_buckets[meter.bucket] = (_metered_held(meter, now) - asked, now)


#: The act past every retryable refusal: the same ask, once its served wait passes.
_RETRY = NextAct(field="Retry-After", value="seconds to wait, then ask the same again")


class RateLimitedError(QuotaExceededError):
    """A refusal a retry after ``retry_after_s`` passes: it repeats as fast as it is asked, so the
    trail banks none of it (`main.py::_bank_refusal`). It alone serves 429, with `Retry-After`."""

    http_status = 429

    def __init__(self, message: str, *, retry_after_s: float, code: str = "rate_limited") -> None:
        super().__init__(code=code, message=message, next_acts=(_RETRY,))
        self.retry_after_s = retry_after_s
        self.details = {"retry_after_s": round(retry_after_s, 3)}


# Sized above a person working a check-in by hand: each committed edit is one write, none on a timer.
_WRITE_BURST = 60.0
_WRITE_PER_S = 1.0


def refuse_request_rate(identity: IdentityContext, *, read: bool) -> None:
    """A read is what a poll repeats, so it has the wider bucket; a write is every other request, a
    free verb's included. The host is exempt, as from every bucket that meters a stranger. Each
    bucket is this server process's (`_rate_buckets`): N servers over one home grant N times the rate."""
    if identity.host:
        return
    principal = acting_principal(identity).id
    if read and not _consume_rate_token(f"read:{principal}", burst=_READ_BURST, per_s=_READ_PER_S):
        raise RateLimitedError(
            "Too many reads, faster than the dashboard polls; slow down and retry shortly.",
            retry_after_s=1 / _READ_PER_S,
        )
    if not read and not _consume_rate_token(
        f"write:{principal}", burst=_WRITE_BURST, per_s=_WRITE_PER_S
    ):
        raise RateLimitedError(
            "Too many changes in a row; slow down and retry shortly.",
            retry_after_s=1 / _WRITE_PER_S,
        )


def check_launch_quotas(
    *,
    user: User,
    stores: Stores,
    job_registry: JobRegistry,
    holder: CampaignLaunch,
    hop: CycleHop | None,
    launches: int,
) -> None:
    """Runs BEFORE ``JobRegistry.request_slot``, same gate: it counts prior launches, then the
    *launches* asked together — a head-to-head's arms, all admitted or none."""
    asking = "" if launches == 1 else f", and this head-to-head starts {launches} at once"

    # A queued launch counts, or an account queues without bound and the drain order can starve.
    # A scoring pass does not: the limit is on campaigns, and a pass that finds no slot is refused.
    in_flight = len(job_registry.list_launches(user_id=user.user_id))
    if in_flight + launches > user.max_concurrent_cycles:
        raise QuotaExceededError(
            code="quota_exceeded",
            message=(
                f"Concurrent-cycles ceiling reached "
                f"({in_flight}/{user.max_concurrent_cycles}{asking}); "
                f"stop or cancel one before starting another."
            ),
        )

    if _new_campaign(stores, holder, hop):
        today = campaigns_today(stores, job_registry, user.user_id)
        if today + launches > user.max_campaigns_per_day:
            raise QuotaExceededError(
                code="quota_exceeded",
                message=(
                    f"Daily campaigns ceiling reached "
                    f"({today}/{user.max_campaigns_per_day} today{asking}); "
                    f"resets at UTC midnight."
                ),
            )


def campaigns_today(stores: Stores, job_registry: JobRegistry, user_id: str) -> int:
    """The daily quota's count: each campaign minted today by a launch admitted or still in flight
    (`JobRegistry.in_flight`), once however often it ran; a refused, withdrawn or orphaned launch
    spent nothing, and a resume or fork of an older campaign mints none. A deleted one counts."""
    minted: set[str] = set()
    for job in job_registry.list_launched_today(user_id=user_id):
        if not (job.admitted or job_registry.in_flight(job)):
            continue
        on = launch_campaign(job.holder, job.hop)
        campaign = None if on is None else stores.campaigns.load_campaign(on)
        if campaign is None and job_registry.refusal(job.job_id) is not None:
            continue  # refused at its release, past admission: no campaign was minted
        if campaign is None or campaign.created_at[:10] == job.created_at[:10]:
            minted.add(job.job_id if campaign is None else campaign.campaign_id)
    return len(minted)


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
    concurrent_queued: int = Field(
        description="This account's launches waiting for a machine slot. They count against "
        "`max_concurrent_cycles` exactly as running ones do."
    )
    max_concurrent_cycles: int
    max_concurrent_cycles_writable: bool = Field(
        description="Whether this caller may move `max_concurrent_cycles` through "
        "`set-concurrent-cycles`. False for any caller but the host account with the budget capability."
    )
    ceiling: int = Field(description="The machine's `MACHINE_RUN_CAPACITY`.")
    bound: SlotBound | None = Field(
        description="`machine` while `max_concurrent_cycles` is above `ceiling`; null where the "
        "account's own limit is the one that binds."
    )
    campaigns_today: int
    max_campaigns_per_day: int


def quota_status(*, stores: Stores, job_registry: JobRegistry) -> QuotaStatus:
    user = account_or_opening(stores)
    # The launches `max_concurrent_cycles` binds: a scoring pass is not among them.
    launches = job_registry.list_launches(user_id=user.user_id)
    ceiling = settings.MACHINE_RUN_CAPACITY
    return QuotaStatus(
        concurrent_running=sum(j.holds_slot for j in launches),
        concurrent_queued=sum(j.queued for j in launches),
        max_concurrent_cycles=user.max_concurrent_cycles,
        max_concurrent_cycles_writable=concurrent_cycles_writable(stores),
        ceiling=ceiling,
        bound=SlotBound.MACHINE if user.max_concurrent_cycles > ceiling else None,
        campaigns_today=campaigns_today(stores, job_registry, user.user_id),
        max_campaigns_per_day=user.max_campaigns_per_day,
    )


def launch_contended(subject: str) -> RateLimitedError:
    """The ``request_slot``→ADMIT window: retryable, as an exhausted ceiling is not."""
    return RateLimitedError(
        f"Another launch on this account is still being admitted, so {subject} cannot be "
        f"quoted yet. Retry in a moment.",
        retry_after_s=_ADMISSION_WINDOW_S,
        code="launch_contended",
    )


# One admission's slot-to-mark window holds no LLM call, so a second retries past it.
_ADMISSION_WINDOW_S = 1.0


def admitting_before(other: Job, mine: Job | None) -> bool:
    """*other* is still at its gate, its hold unwritten: only one EARLIER than *mine* blocks, or two
    simultaneous launches refuse each other."""
    return not other.admitted and (
        mine is None or (other.created_at, other.job_id) < (mine.created_at, mine.job_id)
    )


def concurrent_cycles_writable(stores: Stores) -> bool:
    return stores.identity.host and has_capability(stores.identity, CAMPAIGN_BUDGET_CAP)


def set_concurrent_cycles(*, stores: Stores, limit: int) -> User:
    """Refused rather than clamped: a limit written lower than asked is a ceiling nobody chose."""
    if not concurrent_cycles_writable(stores):
        raise PayloadInvalidError(
            "This account's concurrent-cycles limit is set by whoever runs this box.",
            code="concurrency_set_by_host",
        )
    ceiling = settings.MACHINE_RUN_CAPACITY
    if limit > ceiling:
        raise PayloadInvalidError(
            f"This machine runs at most {ceiling} campaigns at once, so an account limit of "
            f"{limit} could never bind. That ceiling is MACHINE_RUN_CAPACITY in .env, read when "
            "the process starts: raise it there and restart the server.",
            code="concurrency_above_machine",
            details={"requested": limit, "machine_ceiling": ceiling},
        )
    account_of(stores)
    return stores.users.update(
        lambda user: user.model_copy(update={"max_concurrent_cycles": limit})
    )

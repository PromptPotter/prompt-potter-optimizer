"""What the box tells its operator and the n8n receivers. Every send goes through
``infrastructure/outbound.py``; the admin bot and the health verb call these, so neither spells a duty."""

import asyncio
import enum
import time
from typing import NamedTuple

from promptpotter.application import health
from promptpotter.application.account import trails_since
from promptpotter.application.app_visits import due_digest, mark_told
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.application.views.trail import trail_fields
from promptpotter.config.settings import settings
from promptpotter.infrastructure.outbound import n8n_webhook_headers, notify_operator, post_json
from promptpotter.infrastructure.power import Power, read_power
from promptpotter.infrastructure.producer_lock import minted_producer
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.clock import utcnow_iso

# What the operator hears about the box's power: losing it, running low, getting it back.
_CRITICAL_PERCENT = 15


class PowerLevel(enum.IntEnum):
    """Ordered: a notice is a move to mains, or a move deeper."""

    MAINS = 0
    BATTERY = 1
    CRITICAL = 2


class PowerNotice(NamedTuple):
    text: str
    ring: bool


def _level(power: Power | None) -> PowerLevel:
    if power is None or not power.on_battery:
        return PowerLevel.MAINS
    return PowerLevel.CRITICAL if power.percent <= _CRITICAL_PERCENT else PowerLevel.BATTERY


def power_change(was: PowerLevel) -> tuple[PowerLevel, PowerNotice | None]:
    """The level now, and what to tell about it: a box first read on battery is told at once."""
    power = read_power()
    return _level(power), _notice(was, power)


def _notice(was: PowerLevel, power: Power | None) -> PowerNotice | None:
    now = _level(power)
    if power is None or now == was or PowerLevel.MAINS < now < was:
        return None
    if now == PowerLevel.MAINS:
        return PowerNotice(f"🔌 The box is back on power, battery at {power.percent}%.", ring=False)
    if now == PowerLevel.CRITICAL:
        return PowerNotice(
            f"🪫 The box's battery is at {power.percent}% and it shuts down soon. Plug it in now.", ring=True
        )
    return PowerNotice(f"🔋 The box lost power and runs on battery, {power.percent}%. Plug it in.", ring=True)


_TRAIL_WINDOW_H = 24


def _tell(root: Root, one: health.Checked) -> None:
    if one.change is not None and (said := health.notice(one)) is not None:
        notify_operator(said, ring=one.change.state == "broken", root=root)


def check_and_tell(root: Root) -> list[health.Checked]:
    """Every entry point's health check, each change of state already told. Blocking."""
    checked = asyncio.run(health.check(root))
    for one in checked:
        _tell(root, one)
    return checked


def tell_landed(root: Root, tally: str) -> None:
    """What a landing wrote and dropped, counted (`maintenance/landing.py::Landing.tally`): one
    notice whatever its size, the stamp keeping each line."""
    if tally:
        notify_operator(f"landed the data root: {tally}. `land-data --dry-run` lists each line.", ring=False, root=root)


def tell_shutdown(root: Root, registry: JobRegistry) -> None:
    """The server's runs in flight as it stops, told. A clean exit 0 leaves ``Restart=on-failure``
    quiet; a SIGKILL or OOM never reaches this."""
    own = minted_producer(registry.jobs_dir)
    running = [] if own is None else [j for j in registry.list_running() if j.producer_id == own]
    name = settings.BRAND_SERVICE_NAME
    if not running:
        notify_operator(f"{name} stopped (nothing of its own running).", ring=False, root=root)
        return
    notify_operator(
        f"⚠ {name} stopped with {len(running)} run(s) in flight: "
        f"{', '.join(job.what for job in running)}\nResume from the campaign once it is back up.",
        ring=True,
        root=root,
    )


def tell_poll(root: Root, token: str, refused: str | None) -> None:
    """What the admin bot's poll was answered, told where it changes its channel's standing."""
    _tell(root, health.poll_answered(root, token, refused))


def tell_power(root: Root, was: PowerLevel) -> PowerLevel:
    """The level now; an unheard notice keeps the old one, so it is told again next time."""
    now, notice = power_change(was)
    if notice is not None and notify_operator(notice.text, ring=notice.ring, root=root) != "sent":
        return was
    return now


def tell_visits_digest(root: Root) -> None:
    digest = due_digest(root)
    if digest is not None and notify_operator(digest.text, ring=digest.ring, root=root) == "sent":
        mark_told(root, digest)


def forward_trail_to_briefing(root: Root) -> bool:
    """What every account did in the last day, and the box's health, sent OUT to n8n.

    Sent whole each time: the receiver keeps the newest, so a missed send costs freshness only,
    and a send that stops arriving is itself the box going quiet.
    """
    url = settings.N8N_TRAIL_WEBHOOK_URL.get_secret_value().strip()
    if not url:
        return False
    trails, unreadable = trails_since(root, time.time() - _TRAIL_WINDOW_H * 3600)
    return post_json(
        url,
        {
            "as_of": utcnow_iso(),
            "window_hours": _TRAIL_WINDOW_H,
            "accounts": [{"who": account.who, "lines": trail_fields(account)} for account in trails],
            "unreadable": unreadable,
            # The box's standing, which the receiver prints: an arrival says only that the box talks.
            "verdict": health.verdict(root)._asdict(),
            "health": health.briefing(root),
        },
        what="Trail forward",
        headers=n8n_webhook_headers(),
    )

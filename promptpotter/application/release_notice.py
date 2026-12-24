"""Whether this install's release is still the one to run, read off PyPI once a day per process.

A release yanked with a reason opening `security:` (`potter-release` § A security release) or carrying an
advisory is a security notice; a release later by `config/settings.py::release_order` is newer; a check that
failed, is switched off or has not answered yet is unknown, never current. One GET per URL, carrying nothing
but the version in its path; nothing is written."""

import json
import threading
import time
import urllib.request
from typing import Any, Literal

from promptpotter.config.settings import APP_VERSION, release_order, settings
from promptpotter.domain.said import Said, Tone
from promptpotter.domain.strict_model import FrozenModel
from promptpotter.shared.tls import tls_context

PYPI_PROJECT = "https://pypi.org/pypi/promptpotter"
# The yank reason the release step writes on every affected release.
SECURITY_YANK = "security:"
_TIMEOUT_S = 3.0
_RECHECK_S = 24 * 3600.0

type ReleaseState = Literal["security", "newer", "current", "unknown"]
_TONE: dict[ReleaseState, Tone] = {"security": "danger", "newer": "attention", "current": "success", "unknown": "quiet"}


class ReleaseNotice(FrozenModel):
    state: ReleaseState
    said: Said


def _notice(state: ReleaseState, label: str, sub: str | None = None) -> ReleaseNotice:
    return ReleaseNotice(state=state, said=Said(key="release", tone=_TONE[state], label=label, sub=sub))


def _upgrade_line(version: str) -> str:
    return f"Upgrade: `pip install -U promptpotter=={version}`, then restart the app."


def _advisories(installed: dict[str, Any]) -> list[str]:
    """The ids of the advisories OSV files against this release, a withdrawn one left out."""
    return [str(entry["id"]) for entry in installed.get("vulnerabilities") or [] if not entry.get("withdrawn")]


def read_release(installed: dict[str, Any], latest: dict[str, Any]) -> ReleaseNotice:
    """*installed* is PyPI's JSON for this release, *latest* the project's; both as PyPI serves them."""
    info = installed["info"]
    to = str(latest["info"]["version"])
    reason = str(info.get("yanked_reason") or "")
    yanked_for_security = bool(info.get("yanked")) and reason.startswith(SECURITY_YANK)
    advisories = _advisories(installed)
    if yanked_for_security or advisories:
        why = reason.removeprefix(SECURITY_YANK).strip() if yanked_for_security else ", ".join(advisories)
        return _notice("security", f"v{APP_VERSION} has a security flaw: {why}", _upgrade_line(to))
    if release_order(to) > release_order(str(info["version"])):
        return _notice("newer", f"v{to} is out (this install runs v{APP_VERSION})", _upgrade_line(to))
    if to != info["version"]:
        return _notice("current", f"v{APP_VERSION} is ahead of the latest release, v{to}")
    return _notice("current", f"v{APP_VERSION} is the latest release")


def _fetched(url: str) -> dict[str, Any]:
    with urllib.request.urlopen(url, timeout=_TIMEOUT_S, context=tls_context()) as answer:
        return dict(json.load(answer))


def _checked() -> ReleaseNotice:
    if not settings.RELEASE_CHECK:
        return _notice("unknown", "The release check is off (RELEASE_CHECK)")
    try:
        return read_release(_fetched(f"{PYPI_PROJECT}/{APP_VERSION}/json"), _fetched(f"{PYPI_PROJECT}/json"))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        # A dev checkout's unreleased version answers 404 here, and is unknown as surely.
        return _notice("unknown", f"No release check: {type(exc).__name__}: {exc}")


_held: tuple[float, ReleaseNotice] | None = None
_checking = threading.Lock()


def _due() -> bool:
    return _held is None or time.monotonic() - _held[0] > _RECHECK_S


def refresh_release() -> list[str]:
    """Check again where this process's last answer is a day old or absent, one check at a time: the server's periodic
    step (`maintenance/periodic.py::periodic_sweep`), at its start and each tick, and a read no such step runs beside
    (`held_release`). A failed check is its notice's own unknown, never a step fault."""
    global _held
    with _checking:
        if _due():
            _held = (time.monotonic(), _checked())
    return []


def held_release() -> ReleaseNotice:
    """The last answer, read without waiting on PyPI (`/me`), a check started behind it where one is due: a door that
    runs no periodic step (the stdio MCP server) reads its answer on a later ask, unknown until then."""
    if not settings.RELEASE_CHECK:
        refresh_release()  # asks nobody, so it is answered here
    elif _due() and not _checking.locked():
        threading.Thread(target=refresh_release, name="release check", daemon=True).start()
    return _held[1] if _held is not None else _notice("unknown", "No answer from PyPI yet")


def release_notice() -> ReleaseNotice:
    """A one-shot door's reading (the terminal, an embedded run): checked here, at most once a day."""
    refresh_release()
    return held_release()


def entry_line() -> str | None:
    """What a terminal or a host's log says on entry: a security notice or a newer release, else nothing."""
    notice = release_notice()
    if notice.state not in ("security", "newer"):
        return None
    return f"{notice.said.label}. {notice.said.sub}"

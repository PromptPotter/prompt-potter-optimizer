from __future__ import annotations

import asyncio
import contextlib
import io
import json
import logging
import shlex
import sys
import time
from collections.abc import Callable, Iterable
from typing import Any

import httpx

from promptpotter.application import health, notices
from promptpotter.application.account import blocked_emails, grants
from promptpotter.application.jobs.install_spend import read_install_spend
from promptpotter.application.maintenance.landing import land_at_entry
from promptpotter.application.power_notice import PowerLevel
from promptpotter.application.read_params import PARAMS_FOR_READ
from promptpotter.application.views.render.answers import install_spend
from promptpotter.config.logging import setup_logging
from promptpotter.config.settings import settings
from promptpotter.domain.command_kinds import CommandKind
from promptpotter.infrastructure.outbound import notify_operator
from promptpotter.infrastructure.store.root import Root
from promptpotter.presentation.cli.main import VERBS, Verb, build_parser, verb_handler
from promptpotter.shared.tls import tls_context

logger = logging.getLogger(__name__)

_POLL_TIMEOUT_S = 50
_RETRY_BACKOFF_S = 5


def relayed(verbs: Iterable[Verb]) -> frozenset[str]:
    """The verbs the bot relays, each spelled and answered as the terminal's is: the host-admin
    acts, the reads whose row relays them, and the trail, the host's own cross-account read."""
    return frozenset(
        {
            *(str(k.cli_verb) for k in CommandKind if k.host_administered),
            *(v.name for v in verbs if v.read is not None and PARAMS_FOR_READ[v.read].relayed),
            "trail",
        }
    )


_RELAYED = relayed(VERBS)
_PARSER = build_parser(verb for verb in VERBS if verb.name in _RELAYED)
_TELEGRAM_MAX_CHARS = 4096
_HEALTH_EVERY_S = 1800
_POWER_EVERY_S = 60
_DIGEST_EVERY_S = 600


def parse_command(text: str, passphrase: str | None) -> tuple[str, str] | None:
    body = text.strip()
    if passphrase:
        prefix = passphrase.strip()
        if not body.startswith(prefix):
            return None
        body = body[len(prefix) :].strip()
    if not body.startswith("/"):
        return None
    parts = body.split(maxsplit=1)
    command = parts[0].lstrip("/").lower()
    argument = parts[1].strip() if len(parts) > 1 else ""
    return command, argument


def handle_command(root: Root, command: str, argument: str) -> str:
    """The bot's own reads, else a CLI verb it relays, else what it answers."""
    reads: dict[str, Callable[[], str]] = {
        "blocked": lambda: _blocked(root),
        "grants": lambda: _grants(root),
        "spend": lambda: install_spend(read_install_spend(root.projects_root)),
    }
    if (read := reads.get(command)) is not None:
        return read()
    if command in _RELAYED:
        return _clipped(_relayed(root, command, argument))
    return "Commands: " + " ".join(f"/{name}" for name in sorted({*reads, *_RELAYED}))


def _blocked(root: Root) -> str:
    emails = blocked_emails(root)
    return "Blocked:\n" + ("\n".join(emails) if emails else "(nobody)")


def _relayed(root: Root, verb: str, argument: str) -> str:
    """*verb* run as the terminal runs it, on the CLI's own grammar; its usage on a misspelling."""
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            args = _PARSER.parse_args([verb, *shlex.split(argument)])
    except SystemExit:
        return said.getvalue().strip()
    args.root = root
    result = asyncio.run(verb_handler(verb)(args))
    if args.json_output or result.human is None:
        return json.dumps(result.data, indent=2, default=str)
    return result.human


def _clipped(reply: str) -> str:
    """A reply past Telegram's bound keeps its newest lines."""
    lines = reply.splitlines()
    kept: list[str] = []
    room = _TELEGRAM_MAX_CHARS - len("(99999 earlier lines dropped)\n")
    for line in reversed(lines):
        room -= len(line) + 1
        if room < 0:
            return "\n".join([f"({len(lines) - len(kept)} earlier lines dropped)", *kept[::-1]])
        kept.append(line)
    return reply


def _grants(root: Root) -> str:
    held = grants(root)
    if not held:
        return "Delegations: (none)"
    lines = [
        f"{sub} → by {g.delegated_by or '?'}: {', '.join(sorted(g.capabilities)) or '(none)'}"
        for sub, g in sorted(held.items())
    ]
    return "Delegations:\n" + "\n".join(lines)


class _Duties:
    """What the bot does on its own clock; none waits on a command arriving, or on polling at all."""

    def __init__(self, root: Root) -> None:
        self._root = root
        self._power = PowerLevel.MAINS
        self._roster: tuple[tuple[float, Callable[[], None]], ...] = (
            (_HEALTH_EVERY_S, self._health_and_trail),
            (_POWER_EVERY_S, self._watch_power),
            (_DIGEST_EVERY_S, lambda: notices.tell_visits_digest(root)),
        )
        self._due = [0.0] * len(self._roster)

    def _health_and_trail(self) -> None:
        # Checked first, so the briefing carries what this check just found.
        notices.check_and_tell(self._root)
        notices.forward_trail_to_briefing(self._root)

    def _watch_power(self) -> None:
        self._power = notices.tell_power(self._root, self._power)

    def run_due(self) -> float:
        """Every duty that is due runs; the answer is the seconds until the next one."""
        for index, (every_s, duty) in enumerate(self._roster):
            if time.monotonic() >= self._due[index]:
                self._due[index] = time.monotonic() + every_s
                try:
                    duty()
                except Exception:
                    logger.exception("%s failed; the channel stays up", duty.__name__)
        return max(1.0, min(self._due) - time.monotonic())


def _process_update(
    root: Root, update: dict[str, Any], chat_id: str, passphrase: str | None
) -> None:
    message = update.get("message") or update.get("edited_message")
    if not isinstance(message, dict):
        return
    chat = message.get("chat")
    if not isinstance(chat, dict) or str(chat.get("id")) != chat_id:
        logger.info(
            "Ignoring message from unauthorized chat %s",
            chat.get("id") if isinstance(chat, dict) else "?",
        )
        return
    text = message.get("text")
    if not isinstance(text, str):
        return
    parsed = parse_command(text, passphrase)
    if parsed is None:
        # The text stays out of the log: it carries the passphrase attempt.
        logger.info("Ignoring message (%d chars, gated=%s)", len(text), passphrase is not None)
        return
    command, argument = parsed
    try:
        reply = handle_command(root, command, argument)
    except Exception as exc:
        # The refusal is the reply: an invalid identity file, a bad argument, a crash alike.
        logger.exception("admin command /%s failed", command)
        reply = f"Error: {exc}"
    # A command's answer rings: the operator is waiting on it.
    notify_operator(reply, ring=True, root=root)


def run_bot(root: Root, token: str, chat_id: str, passphrase: str | None) -> None:
    base_url = f"https://api.telegram.org/bot{token}"
    offset: int | None = None
    duties = _Duties(root)
    polling = True
    # The first answer since start holds the channel again, whatever an earlier poll was refused.
    answered = False
    logger.info("Admin bot started (outbound long-poll; no inbound port).")
    with httpx.Client(
        base_url=base_url, timeout=_POLL_TIMEOUT_S + 10, verify=tls_context()
    ) as client:
        while True:
            wait_s = duties.run_due()
            if not polling:
                time.sleep(wait_s)
                continue
            try:
                params: dict[str, Any] = {"timeout": int(min(_POLL_TIMEOUT_S, wait_s))}
                if offset is not None:
                    params["offset"] = offset
                resp = client.get("/getUpdates", params=params)
                if (refused := health.telegram_refusal(resp.status_code)) is not None:
                    # No retry changes it: polling stops, the bot's own duties go on, and the
                    # refusal is its channel's standing, told now and once.
                    logger.error("getUpdates stops: %s", refused)
                    polling = False
                    notices.tell_poll(root, token, refused)
                    continue
                resp.raise_for_status()
                updates = resp.json().get("result", [])
                if not answered:
                    answered = True
                    notices.tell_poll(root, token, None)
            except httpx.HTTPError as blip:
                # The long-poll blocks only on SUCCESS: without the sleep an erroring one spins.
                logger.warning(
                    "getUpdates failed (%s); retrying in %ss",
                    type(blip).__name__,
                    _RETRY_BACKOFF_S,
                )
                time.sleep(_RETRY_BACKOFF_S)
                continue
            for update in updates:
                if not isinstance(update, dict):
                    continue
                offset = int(update["update_id"]) + 1
                try:
                    _process_update(root, update, chat_id, passphrase)
                except Exception:
                    # One handler's raise must not end the operator's only admin channel (decisions.md § 0004).
                    logger.exception("admin command failed; channel stays up")


def main() -> int:
    setup_logging()
    root = land_at_entry(every_treatment=False)
    token = settings.ADMIN_BOT_TELEGRAM_TOKEN.get_secret_value().strip()
    chat_id = settings.ADMIN_BOT_CHAT_ID.strip()
    passphrase = settings.ADMIN_BOT_PASSPHRASE.get_secret_value().strip() or None
    if not token or not chat_id:
        logger.error(
            "ADMIN_BOT_TELEGRAM_TOKEN and ADMIN_BOT_CHAT_ID must be set "
            "(see deploy-linux/README.md § Admin bot)."
        )
        return 1
    try:
        run_bot(root, token, chat_id, passphrase)
    except KeyboardInterrupt:
        logger.info("Admin bot stopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

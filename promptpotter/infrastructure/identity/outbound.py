"""Notices this box sends out. A refusal is a non-2xx body, not an exception: ``post_json`` is the one place that reads
it, so an unheard notice is never reported as heard. Every operator notice is filed with its outcome in the notice log,
whoever it is about, so a skipped or refused one reads back, never a log line alone."""

import json
import logging
import re
from typing import Any, Literal, NamedTuple

import httpx

from promptpotter.config.log_redaction import REDACTED
from promptpotter.config.settings import N8N_WEBHOOK_HEADER, settings
from promptpotter.infrastructure.identity.visit_device import Device
from promptpotter.infrastructure.store.io import append_jsonl
from promptpotter.infrastructure.store.lines import read_rows
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.clock import utcnow_iso
from promptpotter.shared.tls import tls_context

logger = logging.getLogger(__name__)


def n8n_webhook_headers() -> dict[str, str]:
    """What every n8n webhook this box posts to checks: the CRM forward's and the trail's."""
    return {N8N_WEBHOOK_HEADER: settings.N8N_WEBHOOK_SECRET.get_secret_value().strip()}


def post_json(url: str, body: dict[str, Any], *, what: str, headers: dict[str, str] | None = None) -> bool:
    """``True`` only when the receiver took it; never a raise, so a notice cannot fail its caller."""
    try:
        with httpx.Client(timeout=10, verify=tls_context()) as client:
            resp = client.post(url, json=body, headers=headers)
    except httpx.HTTPError:
        logger.warning("%s failed to send", what, exc_info=True)
        return False
    if not resp.is_success:
        logger.warning("%s refused: HTTP %d %s", what, resp.status_code, resp.text[:300])
    return resp.is_success


NoticeOutcome = Literal["sent", "refused", "skipped"]

# The install's notice log: run data (`data_root.py`), neither who an account is nor what the host told the accounts.
NOTICES_FILE = "notices.jsonl"
# An e-mail address, with whatever stands against it.
_ADDRESS = re.compile(r"\S+@\S*\w")


class FiledNotice(NamedTuple):
    at: str
    text: str
    ring: bool
    outcome: NoticeOutcome
    # The account it is about; blank for the box's own (a health change, a landing, a refusal).
    about: str


def filed_notice(line: bytes) -> FiledNotice:
    return FiledNotice(**json.loads(line))


def notify_operator(text: str, *, ring: bool, root: Root, about: str = "") -> NoticeOutcome:
    """Posted best-effort, never a raise, so a notice cannot fail the request behind it; ``skipped``
    where no admin bot is configured, ``refused`` where Telegram did not take it; filed either way,
    without its e-mail addresses: the log outlives an account, which *about* names.

    ``ring`` is the sender's call: an alert sounds, a notice for the record arrives silently.
    """
    token = settings.ADMIN_BOT_TELEGRAM_TOKEN.get_secret_value().strip()
    chat_id = settings.ADMIN_BOT_CHAT_ID.strip()
    outcome: NoticeOutcome = "skipped"
    if token and chat_id:
        sent = post_json(
            f"https://api.telegram.org/bot{token}/sendMessage",
            {"chat_id": chat_id, "text": text, "disable_notification": not ring},
            what="Operator notice",
        )
        outcome = "sent" if sent else "refused"
    notice = FiledNotice(utcnow_iso(), _ADDRESS.sub(REDACTED, text), ring, outcome, about)
    append_jsonl(root.home / NOTICES_FILE, notice._asdict())
    return outcome


def filed_notices(root: Root) -> list[FiledNotice]:
    return read_rows(root.home / NOTICES_FILE, filed_notice)


def forward_new_account_to_crm(
    email: str | None, name: str | None, user_id: str, account_count: int, device: Device | None
) -> bool:
    url = settings.N8N_SIGNUP_WEBHOOK_URL.get_secret_value().strip()
    if not url:
        logger.info("CRM forward skipped (N8N_SIGNUP_WEBHOOK_URL not set): %s", user_id)
        return False
    return post_json(
        url,
        {
            "email": email or "",
            "name": name or "",
            "use_case": "",
            "signup_source": "promptpotter-app",
            "account_count": account_count,
            "device": device or "",
        },
        what=f"CRM forward for {user_id}",
        headers=n8n_webhook_headers(),
    )

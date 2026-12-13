"""What this box answers for, each checked one way: a probe reads held, broken or unverified, and
only a CHANGE of standing (its state or its words) lands on the box's own workspace ledger, and only
a change of state is told. A probe whose fact is configuration is read at every read, never filed."""

import asyncio
import tempfile
from collections.abc import Awaitable, Callable
from functools import partial
from pathlib import Path
from typing import ClassVar, NamedTuple

import httpx

from promptpotter import connectors
from promptpotter.application.account import registered_or_default_identity
from promptpotter.application.datasets.startability import offer_connectors
from promptpotter.application.maintenance.periodic import WARMING
from promptpotter.application.preflight import probe_backend
from promptpotter.application.webapp_bundle import REBUILD, WEBAPP_BUNDLE, webapp_bundle
from promptpotter.config.paths import FOLD_CHECKPOINTS_DIR, source_checkout_root
from promptpotter.config.settings import settings
from promptpotter.connectors.protocol import Connector
from promptpotter.domain.connector import BACKEND_REACHABILITY_INFO
from promptpotter.domain.cycle_line import RecordClasses
from promptpotter.domain.records.workspace import HealthRecord, HealthState, ProbeReading
from promptpotter.infrastructure.identity.accounts import build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.identity.oidc import CodeExchangeError
from promptpotter.infrastructure.ledger import CycleEventLog
from promptpotter.infrastructure.llm.openai_compat import ProviderSpec
from promptpotter.infrastructure.llm.registry import keyed_specs
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.stores import Stores, build_stores
from promptpotter.shared.tls import tls_context


class Probe(NamedTuple):
    name: str
    check: Callable[[], Awaitable[ProbeReading]]
    fix: str
    # Its fact is configuration, read with no outside call: its standing is this read, now, at every read.
    configured: Callable[[], ProbeReading] | None = None


def _backend(connector: Connector, endpoint: str | None) -> Probe:
    async def check() -> ProbeReading:
        # No address is no answer: said on every check, never recorded or told as broken.
        if (unset := connector.unconfigured(endpoint)) is not None:
            return ProbeReading("unverified", unset)
        # Any refusal a launch would get is broken: a missing extra refuses it as surely.
        refused = await probe_backend(connector, endpoint)
        if refused is None:
            return ProbeReading("held", BACKEND_REACHABILITY_INFO["live"].label)
        return ProbeReading("broken", str(refused))

    return Probe(
        f"backend:{connector.name}" + (f":{endpoint}" if endpoint else ""),
        check,
        connector.unconfigured(endpoint) or f"bring {connector.name} up at {connector.base_url(endpoint)}",
    )


def signin_probe(provider: str) -> str:
    return f"signin:{provider}"


# A token endpoint asked to redeem a code nobody issued (RFC 6749 § 5.2, GitHub's own spelling):
# blaming the code means it accepted this server's client, blaming the client means it did not.
_NOBODYS_CODE = "promptpotter-health-probe"
_CLIENT_ACCEPTED = frozenset({"invalid_grant", "bad_verification_code"})
_CLIENT_REFUSED = frozenset(
    {"invalid_client", "unauthorized_client", "incorrect_client_credentials", "redirect_uri_mismatch"}
)


def _signin(provider: str, redeem: Callable[[], Awaitable[object]], oidc: Path) -> Probe:
    async def check() -> ProbeReading:
        try:
            await redeem()
        except CodeExchangeError as answer:
            if answer.error in _CLIENT_REFUSED:
                return ProbeReading("broken", f"{provider} refused this server's client ({answer.error})")
            return ProbeReading("held" if answer.error in _CLIENT_ACCEPTED else "unverified", answer.error)
        except httpx.HTTPError as exc:
            return ProbeReading("unverified", f"unreachable: {type(exc).__name__}")
        return ProbeReading("unverified", "a code nobody issued was redeemed")

    fix = f"set {provider}'s client_id / client_secret in {oidc}, then restart the app"
    return Probe(signin_probe(provider), check, fix)


def _llm_key(provider: str, spec: ProviderSpec, key: str) -> Probe:
    async def check() -> ProbeReading:
        try:
            async with httpx.AsyncClient(timeout=10, verify=tls_context()) as client:
                resp = await client.get(spec.base_url + spec.key_check, headers={"Authorization": f"Bearer {key}"})
        except httpx.HTTPError as exc:
            return ProbeReading("unverified", f"unreachable: {type(exc).__name__}")
        if resp.status_code in (401, 403):
            return ProbeReading("broken", f"{spec.display_name} refused this server's key (HTTP {resp.status_code})")
        return ProbeReading("held" if resp.is_success else "unverified", f"HTTP {resp.status_code}")

    fix = f"set {spec.api_key_attr} in the app's environment file, then restart the app"
    return Probe(f"llm:{provider}", check, fix)


def telegram_refusal(status: int) -> str | None:
    """What a Telegram answer says that no retry changes; None where one may."""
    if status in (401, 403, 404):
        return f"Telegram refused the admin bot's token (HTTP {status})"
    # Telegram holds a bot's messages for ONE reader: a webhook or a second poller takes them.
    return "another poller or a webhook holds the bot" if status == 409 else None


_CHANNEL = "channel:telegram"


def _operator_channel(token: str) -> Probe:
    """The channel every other notice rides: dead, it says nothing, so its health is checked here."""

    async def check() -> ProbeReading:
        try:
            async with httpx.AsyncClient(
                base_url=f"https://api.telegram.org/bot{token}", timeout=10, verify=tls_context()
            ) as client:
                me = await client.get("/getMe")
                if (refused := telegram_refusal(me.status_code)) is not None:
                    return ProbeReading("broken", refused)
                hook = await client.get("/getWebhookInfo")
        except httpx.HTTPError as exc:
            return ProbeReading("unverified", f"unreachable: {type(exc).__name__}")
        if not (me.is_success and hook.is_success):
            return ProbeReading("unverified", f"HTTP {me.status_code} / {hook.status_code}")
        if hook.json().get("result", {}).get("url"):
            return ProbeReading("broken", "a webhook holds the bot, so commands never arrive")
        return ProbeReading("held", f"@{me.json().get('result', {}).get('username', '?')}")

    fix = (
        "give the admin bot a bot of its own, and set its current token (@BotFather, /mybots, "
        "API Token) as ADMIN_BOT_TELEGRAM_TOKEN in the app's .env; restart the app and the admin bot"
    )
    return Probe(_CHANNEL, check, fix)


def _webapp_probe() -> Probe:
    async def check() -> ProbeReading:
        reading = await asyncio.to_thread(webapp_bundle)
        return reading if reading is not None else ProbeReading("unverified", "no webapp/out/ built")

    return Probe(WEBAPP_BUNDLE, check, REBUILD)


def _mcp_door() -> Probe:
    def read() -> ProbeReading:
        # Mounted on every install; a desk serving no MCP client is not broken: said at every read, never told.
        if (host := settings.public_host) is None:
            return ProbeReading("unverified", "no PUBLIC_ORIGIN: the MCP door answers 421 to every host")
        return ProbeReading("held", f"admits {host}")

    fix = "set PUBLIC_ORIGIN in the app's .env (on a box: PUBLIC_HOSTNAME in deploy.config, then update.sh)"
    return Probe("door:mcp", partial(asyncio.to_thread, read), fix, configured=read)


FOLD_CHECKPOINTS = "home:fold-checkpoints"


def _fold_checkpoints(home: Path) -> Probe:
    """A fold's checkpoint is a cache, so a write it is refused stops no append and is said nowhere else
    (`read_model.py::_Frames.write`): a home that takes none folds every file whole at each cold read."""
    kept = home / FOLD_CHECKPOINTS_DIR

    def written() -> ProbeReading:
        try:
            kept.mkdir(parents=True, exist_ok=True)
            tempfile.TemporaryFile(dir=kept, suffix=".pickle").close()
        except OSError as refusal:
            return ProbeReading(
                "broken", f"{kept} takes no write ({type(refusal).__name__}): every cold read folds whole"
            )
        return ProbeReading("held", "takes a write")

    fix = f"make {kept} a directory the app's user writes"
    return Probe(FOLD_CHECKPOINTS, partial(asyncio.to_thread, written), fix)


WARM = "home:warm"


def _warm() -> Probe:
    """The boot warm (`periodic.py::warm`), read off its progress: never `unverified`, which would print a fix at the boot banner."""

    def read() -> ProbeReading:
        if WARMING.faults:
            return ProbeReading("broken", f"the warm pass faulted: {'; '.join(WARMING.faults)}")
        if WARMING.seconds is not None:
            return ProbeReading("held", f"{WARMING.done} accounts warm in {WARMING.seconds:.0f} s")
        return ProbeReading("held", f"warming: {WARMING.done} of {'?' if WARMING.of is None else WARMING.of} accounts")

    return Probe(WARM, partial(asyncio.to_thread, read), "see `promptpotter machine-status`", configured=read)


def probes(root: Root) -> list[Probe]:
    """The roster: every remote backend endpoint the offer reaches, an unaddressed backend included, every configured
    sign-in provider, every LLM key, the operator's channel where one is configured, a checkout's built page, the MCP
    door's admitted host (`door:mcp`), the home's fold checkpoints, and the boot warm (`home:warm`)."""
    paths = IdentityPaths(root.projects_root)
    bundle = build_identity_bundle(paths)
    redeem = {
        provider: partial(client.exchange_code, code=_NOBODYS_CODE, nonce=_NOBODYS_CODE)
        for provider, client in bundle.clients.items()
    }
    reached = offer_connectors(root)
    return [
        *(
            _backend(connector, endpoint)
            for name, connector in connectors.CONNECTORS.table.items()
            if connector.execution == "remote_http" and (reached is None or name in reached)
            for endpoint in connector.probed_endpoints()
        ),
        *(_signin(provider, call, paths.provider_config) for provider, call in redeem.items()),
        *(_llm_key(provider, spec, key) for provider, (spec, key) in keyed_specs().items()),
        *(
            [_operator_channel(token)]
            if (token := settings.ADMIN_BOT_TELEGRAM_TOKEN.get_secret_value().strip())
            else []
        ),
        *([_webapp_probe()] if source_checkout_root() is not None else []),
        _mcp_door(),
        _fold_checkpoints(root.home),
        _warm(),
    ]


class _LastProbes:
    records: ClassVar[RecordClasses] = (HealthRecord,)

    def __init__(self) -> None:
        self._last: dict[str, HealthRecord] = {}

    def feed(self, record: HealthRecord) -> None:
        self._last[record.probe] = record

    def value(self) -> dict[str, HealthRecord]:
        return dict(self._last)


# Joined to the roster where the registries complete (`maintenance/landing.py::complete_registries`).
LEDGER_FOLDS = (_LastProbes,)


def box_stores(root: Root) -> Stores:
    """The box's own tenant: what fails for every account is kept where its host reads."""
    return build_stores(registered_or_default_identity(root), root=root)


def standing(root: Root) -> dict[str, HealthRecord]:
    """Each probe's last read state; no record is a probe never read."""
    return LedgerIndex.of(CycleEventLog.workspace_path(box_stores(root).base_dir)).view(_LastProbes)


class Checked(NamedTuple):
    probe: Probe
    reading: ProbeReading
    # The change this check recorded, or None where the probe stood where it was.
    change: HealthRecord | None
    # The probe's standing before this check; None where it had none, so its first held reading is no news.
    last: HealthRecord | None


def _recorded(root: Root, probe: Probe, reading: ProbeReading, last: HealthRecord | None) -> Checked:
    """*reading* lands on the ledger where its state or its words change *last*, its probe's standing,
    or is its first; `unverified` never does, so what was last read stands, and a configured probe's
    standing is its read, never filed."""
    change: HealthRecord | None = None
    match reading.state:
        case "held" | "broken" as state if probe.configured is None and (
            last is None or (state, reading.said) != (last.state, last.said)
        ):
            change = HealthRecord(probe=probe.name, state=state, said=reading.said, by=reading.by)
            CycleEventLog.open_workspace(box_stores(root).base_dir).append(change)
    return Checked(probe, reading, change, last)


async def _read(probe: Probe, last: HealthRecord | None) -> ProbeReading:
    """What the admin bot's poll was refused stands on its channel until a poll answers again: no
    probe of Telegram sees a second poller, so while one stands no probe second-guesses it."""
    if last is not None and last.state == "broken" and last.by == "poll":
        return ProbeReading("broken", last.said, by="poll")
    return await probe.check()


async def check(root: Root) -> list[Checked]:
    roster = probes(root)
    last = standing(root)
    readings = await asyncio.gather(*(_read(probe, last.get(probe.name)) for probe in roster))
    return [
        _recorded(root, probe, reading, last.get(probe.name)) for probe, reading in zip(roster, readings, strict=True)
    ]


def poll_answered(root: Root, token: str, refused: str | None) -> Checked:
    """The admin bot's poll is its channel's one reader, so what it was answered is the channel's
    standing: a refusal stands until a poll is answered, which holds the channel again."""
    reading = ProbeReading(
        "held" if refused is None else "broken", "polled" if refused is None else f"refused: {refused}", by="poll"
    )
    return _recorded(root, _operator_channel(token), reading, standing(root).get(_CHANNEL))


def notice(checked: Checked) -> str | None:
    """What the operator hears: a change of state, and nothing else; a probe's new words are filed, never told."""
    if checked.change is None or (was := checked.last.state if checked.last else None) == checked.change.state:
        return None
    if checked.change.state == "broken":
        return f"⚠ {checked.probe.name} is BROKEN: {checked.reading.said}\nFix: {checked.probe.fix}"
    return None if was is None else f"✓ {checked.probe.name} works again."


def needs_fix(checked: Checked) -> bool:
    """Broken, or a configured probe unverified: its fix is what makes it hold."""
    state = checked.reading.state
    return state == "broken" or (state == "unverified" and checked.probe.configured is not None)


def row(checked: Checked) -> str:
    said = f"{checked.probe.name}: {checked.reading.state} ({checked.reading.said})"
    return f"{said}; fix: {checked.probe.fix}" if needs_fix(checked) else said


class Verdict(NamedTuple):
    """The box's ONE standing over every probe: no receiver derives its own from a send arriving."""

    state: HealthState
    said: str
    broken: list[str]
    unverified: list[str]


def briefing(root: Root) -> dict[str, dict[str, str | None]]:
    """Every probe's standing, what its read said, since when, and its fix; one never read is unverified,
    and a configured probe's is read now (since unknown)."""
    last = standing(root)
    return {
        probe.name: {
            "state": read.state if read else "unverified",
            "said": read.said if read else None,
            "since": filed.timestamp if filed else None,
            "fix": probe.fix,
        }
        for probe in probes(root)
        for filed in [last.get(probe.name) if probe.configured is None else None]
        for read in [filed if probe.configured is None else probe.configured()]
    }


def verdict(root: Root) -> Verdict:
    """Broken where any probe stands so; unverified where none does and one was never read."""
    rows = briefing(root)
    broken, unverified = (sorted(n for n, row in rows.items() if row["state"] == word) for word in Verdict._fields[2:])
    said = "; ".join(
        f"{word}: {', '.join(names)}" for word, names in (("broken", broken), ("unverified", unverified)) if names
    )
    state: HealthState = "broken" if broken else "unverified" if unverified else "held"
    return Verdict(state, said or "every check holds", broken, unverified)

"""Who reached this app from outside without signing in, and the day's account of them the operator hears.

A row is a fact (what was asked, what answered); scanner, uptime check, bot, person, guesser, unsure
and fetcher are read off the rows at digest time, never written onto them. The digest is written for an operator who is no web
person: people first, a week's trend beside them, everything else named for what it is.
"""

import re
import time
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, NamedTuple

from promptpotter.infrastructure.store.root import Root
from promptpotter.infrastructure.store.visit_records import VisitRecord, visit_record_store
from promptpotter.shared.clock import duration_words, epoch_seconds, utcnow_iso

OUTSIDE_REQUESTS = "requests"
# One row per day told, by its local date: what was said, and that it was.
_DIGESTS = "digests"
_KEEP_DAYS = 90
_DIGEST_HOUR = 7
_WINDOW_S = 24 * 3600
_DAYS_SHOWN = 7
_FIELD_CHARS = 300
# The app's page calls its API as it loads, and every page is re-asked on each load
# (`presentation/api/middleware/headers.py::cache_policy`): a browser that ran one was answered it first.
_PAGE_CALL = "/api/"
# All an uptime check asks, again and again.
_UP_CHECK = "/api/v1/health"
# A sitemap is public by design: guessing at one hunts no weak spot, whatever site the guess imagines.
_SITEMAP = re.compile(r"sitemap[^/]*\.xml", re.IGNORECASE)

# What a scanner hunts, by family, worded for someone who never ran a server; a request matching none is no probe.
_HUNTS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (label, re.compile(pattern, re.IGNORECASE))
    for label, pattern in (
        ("secret config files (.env)", r"\.env\b"),
        ("the server's settings (/proc)", r"/proc/"),
        ("files outside the app (../)", r"\.\./|%2e%2e|\.\.%2f"),
        ("source code history (.git)", r"/\.git\b"),
        ("cloud and SSH keys", r"\.aws|id_rsa|\.ssh/"),
        ("WordPress pages", r"wp-|wordpress"),
        ("PHP pages", r"\.php\b|phpmyadmin"),
        ("a GraphQL endpoint", r"graphql"),
        ("admin panels", r"actuator|/console|/admin\b|/manager/|cgi-bin"),
    )
)
# A user agent naming a bot, a tool or a headless browser; the match is the word that names it
# ("Googlebot", "HeadlessChrome", "curl").
_AGENT = re.compile(
    r"[\w.-]*(?:bot|crawl|spider|slurp|indexer|preview|externalhit|python|curl|wget|go-http|httpx|java/"
    r"|okhttp|scrapy|headless|lightpanda|libwww|axios|node-fetch|zgrab|masscan|nmap|nuclei|n8n)[\w.-]*",
    re.IGNORECASE,
)


def keep_visit(
    root: Root, *, ip: str, country: str, method: str, path: str, query: str, status: int, ua: str, referrer: str
) -> None:
    """A query is kept only where nothing answered: a served one may carry a sign-in code."""
    row = {
        "ip": ip,
        "country": country,
        "method": method,
        "path": path[:_FIELD_CHARS],
        "query": query[:_FIELD_CHARS] if status >= 400 else "",
        "status": status,
        "ua": ua[:_FIELD_CHARS],
        "referrer": referrer[:_FIELD_CHARS],
    }
    visit_record_store(root).keep(OUTSIDE_REQUESTS, VisitRecord(at=utcnow_iso(), row=row))


def _hunted(row: dict[str, Any]) -> list[str]:
    path, query = str(row.get("path", "")), str(row.get("query", ""))
    if _SITEMAP.search(path) and not query:
        return []
    return [label for label, pattern in _HUNTS if pattern.search(f"{path}?{query}")]


@dataclass
class _Address:
    ip: str
    first: float
    last: float
    requests: int = 0
    countries: Counter[str] = field(default_factory=Counter)
    hunts: Counter[str] = field(default_factory=Counter)
    agents: Counter[str] = field(default_factory=Counter)
    paths: set[str] = field(default_factory=set)
    # A probe something answered: the one finding that is not routine.
    answered: list[str] = field(default_factory=list)
    # Refused anything but the API (400 or above); answered a page, a path naming no file (`/`, `/login/`).
    missed: bool = False
    loaded_page: bool = False
    # Sent a referrer with an API call.
    called_referred: bool = False

    @property
    def kind(self) -> str:
        """The first that holds, in this order, names the address."""
        if self.hunts:
            return "scanner"
        if self.paths == {_UP_CHECK} and self.requests > 1:
            return "uptime"
        if self.agents:
            return "bot"
        if self.loaded_page and any(p.startswith(_PAGE_CALL) for p in self.paths):
            return "person"
        if self.missed and not self.loaded_page:
            return "guesser"
        return "unsure" if self.called_referred else "fetcher"

    @property
    def country(self) -> str:
        return self.countries.most_common(1)[0][0]


def _addresses(records: Iterable[VisitRecord]) -> list[_Address]:
    by_ip: dict[str, _Address] = {}
    for record in records:
        at, row = epoch_seconds(record.at) or 0.0, record.row
        ip = str(row.get("ip", ""))
        address = by_ip.setdefault(ip, _Address(ip=ip, first=at, last=at))
        address.first, address.last = min(address.first, at), max(address.last, at)
        address.requests += 1
        address.countries[str(row.get("country") or "?")] += 1
        path, status = str(row.get("path", "")), int(row.get("status", 0))
        address.paths.add(path)
        if path.startswith(_PAGE_CALL):
            address.called_referred |= bool(row.get("referrer"))
        else:
            address.missed |= status >= 400
            address.loaded_page |= status < 400 and "." not in path.rsplit("/", 1)[-1]
        ua = str(row.get("ua", ""))
        named = _AGENT.search(ua)
        if not ua or named:
            address.agents[named.group(0) if named else "no user agent"] += 1
        hunted = _hunted(row)
        address.hunts.update(hunted)
        if hunted and 200 <= status < 300:
            address.answered.append(f"{row.get('path')} ({status})")
    return list(by_ip.values())


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _top(counts: Counter[str], n: int = 3) -> str:
    return ", ".join(f"{name} {count}" for name, count in counts.most_common(n))


class VisitsDigest(NamedTuple):
    # The local date it tells, once.
    day: str
    text: str
    # Rings only where a probe was answered; a refused crawl is routine.
    ring: bool


def _countries(addresses: Iterable[_Address]) -> Counter[str]:
    return Counter(a.country for a in addresses)


def _local(at: float) -> str:
    local = datetime.fromtimestamp(at).astimezone()
    return f"{local:%a} {local.day} {local:%b %H:%M}"


def _trend(days: list[list[VisitRecord]], *, now: float, began: float) -> str:
    """People per day, oldest first; a day that ended before counting began has no number, and
    today, which is counted by the time it is read, always has one."""
    counts = [
        "—"
        if back and now - back * _WINDOW_S <= began
        else str(sum(1 for a in _addresses(days[back]) if a.kind == "person"))
        for back in reversed(range(len(days)))
    ]
    said = f"People per day, oldest to today: {' · '.join(counts)}"
    return f"{said} (counting began {_local(began)})" if began > now - len(days) * _WINDOW_S else said


def _scans(scanners: list[_Address], answered: list[str]) -> list[str]:
    verdict = "SOME GOT AN ANSWER (see top)" if answered else "all blocked"
    lines = [f"· Attack scans, robots trying known weak spots: {len(scanners)}, {verdict}"]
    lines += [
        f"   ↳ {c.ip} ({c.country}): {_plural(c.requests, 'try', 'tries')} in "
        f"{duration_words(c.last - c.first)}, after {', '.join(label for label, _ in c.hunts.most_common(3))}"
        for c in scanners[:5]
    ]
    if len(scanners) > 5:
        lines.append(f"   ↳ and {len(scanners) - 5} more")
    return lines


# Who is not a person but scanners, in the order told, each named by its user agents or else its countries.
_NOT_PEOPLE = (
    ("bot", "Bots that say so (search engines, AI, tools, headless browsers)"),
    ("uptime", "Uptime checks, only asked whether the app is up"),
    ("guesser", "Asked for pages that do not exist and loaded none (sitemap hunters, URL guessers)"),
    ("fetcher", "Never loaded the app in a browser (link previews, checkers, unnamed bots)"),
)


def visits_digest(records: Iterable[VisitRecord], *, day: str, now: float, began: float) -> VisitsDigest:
    """The last day read for its people first, beside a week of them; *records* may reach further
    back. *began* is when the store began counting (`VisitRecordStore.began`), never a record's."""
    days: list[list[VisitRecord]] = [[] for _ in range(_DAYS_SHOWN)]
    for record in records:
        at = epoch_seconds(record.at) or 0.0
        back = int((now - at) // _WINDOW_S)
        if 0 <= back < _DAYS_SHOWN:
            days[back].append(record)
    seen = _addresses(days[0])
    kinds = {k: [a for a in seen if a.kind == k] for k in ("person", "unsure", *(k for k, _ in _NOT_PEOPLE))}
    scanners = sorted((a for a in seen if a.kind == "scanner"), key=lambda a: -a.requests)
    answered = [path for a in scanners for path in a.answered]

    lines = ["👥 Visitors to the app, last 24 h"]
    if answered:
        lines.append(f"⚠ An attack scan got an answer. Check these now: {', '.join(answered[:5])}")
    people = kinds["person"]
    if people:
        reached = sum(1 for a in people if any(p.startswith("/login") for p in a.paths))
        started = sum(1 for a in people if any("/auth/login/" in p for p in a.paths))
        lines.append(
            f"People who visited the page: {len(people)}, from {_top(_countries(people), 4)}. "
            f"{reached} reached the sign-in page, {started} started signing in."
        )
    else:
        lines.append("People who visited the page: none.")
    if unsure := kinds["unsure"]:
        lines.append(
            f"Unsure: {len(unsure)}, from {_top(_countries(unsure), 4)}: called the app's API from a page "
            f"named in the request but never loaded here."
        )
    lines.append(_trend(days, now=now, began=began))

    others = [a for a in seen if a.kind not in ("person", "unsure")]
    if others:
        lines.append(
            f"Not people: {_plural(len(others), 'address', 'addresses')}, "
            f"{_plural(sum(a.requests for a in others), 'request', 'requests')}"
        )
    for kind, said in _NOT_PEOPLE:
        if members := kinds[kind]:
            names = Counter(name for a in members for name in a.agents)
            told = _top(names, 6) if names else f"from {_top(_countries(members), 4)}"
            lines.append(f"· {said}: {len(members)} — {told}")
    if scanners:
        lines += _scans(scanners, answered)
    lines.append("Signed-in users and your own browser are never counted here.")
    return VisitsDigest(day=day, text="\n".join(lines), ring=bool(answered))


def due_digest(root: Root) -> VisitsDigest | None:
    """The day's digest once its hour has passed on this box's clock, if it was not told yet."""
    at = time.time()
    local = datetime.fromtimestamp(at).astimezone()
    day = local.date().isoformat()
    store = visit_record_store(root)
    if local.hour < _DIGEST_HOUR or any(r.row["day"] == day for r in store.kept(_DIGESTS)):
        return None
    return visits_digest(store.kept(OUTSIDE_REQUESTS), day=day, now=at, began=store.began())


def mark_told(root: Root, digest: VisitsDigest) -> None:
    """Kept only once heard, so a refused send is retried; whatever is past retention, in either table, goes with it."""
    store = visit_record_store(root)
    row = {"day": digest.day, "text": digest.text, "rang": digest.ring}
    store.keep(_DIGESTS, VisitRecord(at=utcnow_iso(), row=row))
    before = time.time() - _KEEP_DAYS * 24 * 3600
    for table in (OUTSIDE_REQUESTS, _DIGESTS):
        store.drop_before(table, before)

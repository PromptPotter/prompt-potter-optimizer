"""Who among the app's outside visitors counts as a person, and what the rest are
(`promptpotter/application/app_visits.py`)."""

from promptpotter.application import app_visits
from promptpotter.infrastructure.store.visit_records import VisitRecord

_BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0"
_ME = ("/api/v1/auth/me", 401, "https://app.example.com/")


def _kind(asked: list[tuple[str, int, str]], ua: str) -> str:
    rows = [{"ip": "203.0.113.7", "path": p, "status": s, "referrer": r, "ua": ua, "query": ""} for p, s, r in asked]
    (address,) = app_visits._addresses(VisitRecord(at="2030-01-01T00:00:00Z", row=row) for row in rows)
    return address.kind


def test_a_person_loaded_a_page_that_exists_and_the_page_called_the_api() -> None:
    # (what the address asked as (path, status, referrer), its user agent, what it is)
    for asked, ua, kind in (
        ([("/", 200, ""), _ME], _BROWSER, "person"),
        ([("/login", 307, ""), ("/login/", 200, ""), _ME], _BROWSER, "person"),
        # A guessed sitemap is answered by the app's 404 page, whose script calls the API all the same.
        ([("/de/sitemap.xml", 404, ""), _ME], _BROWSER, "guesser"),
        ([("/wp-sitemap.xml", 404, ""), _ME], _BROWSER, "guesser"),
        # The 404 page's own manifest and icon exist, but no page the guess asked for does.
        ([("/blog/sitemap.xml", 404, ""), ("/manifest.webmanifest", 200, ""), _ME], _BROWSER, "guesser"),
        ([("/robots.txt", 200, "")], _BROWSER, "fetcher"),
        ([("/.env", 404, "")], _BROWSER, "scanner"),
        ([("/", 200, ""), _ME], "Lightpanda/1.0", "bot"),
        ([("/", 200, ""), _ME], _BROWSER.replace("Chrome/", "HeadlessChrome/"), "bot"),
        ([("/api/v1/health", 200, "")] * 3, "n8n", "uptime"),
        ([("/api/v1/health", 200, "")] * 2, "curl/8.14.1", "uptime"),
        # One look at whether the app is up is a crawler's, not a check.
        ([("/api/v1/health", 200, "")], "Mozilla/5.0 (compatible; bingbot/2.0)", "bot"),
        # The API, with a referrer naming a page this address never loaded here.
        ([_ME], _BROWSER, "unsure"),
        ([("/api/v1", 404, "")], _BROWSER, "fetcher"),
        ([("/", 200, "")], _BROWSER, "fetcher"),
    ):
        assert _kind(asked, ua) == kind, f"{asked} as {ua[:24]}: {_kind(asked, ua)}, not {kind}"

from pathlib import Path

from promptpotter.application.views.render.primitives import BOLD, DIM, RESET, YELLOW
from promptpotter.config.settings import ENV_FILE

_GLYPH_PLAIN = ("      .-.", "      | |", "    _/   \\_", "   (  .:@@ )", "   | .:@@@ |", "    \\_____/")
_SHADE = (None, None, None, ".:@@", ".:@@@", None)
_GLYPH_WIDTH = max(len(row) for row in _GLYPH_PLAIN)
_GLYPH_GUTTER = "   "


def _glyph_row(row: str, shade: str | None) -> str:
    """Pad on the PLAIN row first, then wrap in color — padding must never count escape bytes."""
    if shade is None:
        return f"{DIM}{row.ljust(_GLYPH_WIDTH)}{RESET}"
    before, _, after = row.partition(shade)
    after = after.ljust(_GLYPH_WIDTH - len(before) - len(shade))
    return f"{DIM}{before}{RESET}{YELLOW}{shade}{RESET}{DIM}{after}{RESET}"


def _auth_lines(*, auth_open: bool, providers: tuple[str, ...]) -> tuple[str, ...]:
    if auth_open:
        return (
            f"{DIM}Auth: {RESET}{YELLOW}open — no sign-in enforced{RESET}",
            f"{YELLOW}  WARNING: every request runs as the local operator.{RESET}",
            f"{YELLOW}  Do not expose this port beyond localhost.{RESET}",
        )
    if not providers:
        return (
            f"{DIM}Auth: {RESET}{YELLOW}no providers configured{RESET}",
            f"{YELLOW}  WARNING: no sign-in can complete — every request is 401.{RESET}",
            f"{YELLOW}  Alone on your own machine, never on a server others reach: PROMPTPOTTER_AUTH=off in {ENV_FILE}{RESET}",
        )
    return (f"{DIM}Auth: {', '.join(providers)}{RESET}",)


def _encoding_lines(non_utf8: str | None) -> tuple[str, ...]:
    """ASCII only: this prints to the very console whose encoding it reports."""
    if non_utf8 is None:
        return ()
    return (
        f"{DIM}Text: {RESET}{YELLOW}{non_utf8} — not UTF-8{RESET}",
        f"{YELLOW}  WARNING: container-backed campaigns (harbor) refuse to start here.{RESET}",
        f"{YELLOW}  Relaunch with PYTHONUTF8=1 to run them.{RESET}",
    )


def _offer_lines(offer: frozenset[str] | None, faults: list[str]) -> tuple[str, ...]:
    if offer is None:
        return (f"{DIM}Offer: every install dataset (DATASET_OFFER unset){RESET}",)
    return (
        f"{DIM}Offer: {', '.join(sorted(offer))}{RESET}",
        *(f"{YELLOW}  WARNING: {fault}{RESET}" for fault in faults),
    )


def render_server_banner(
    *,
    brand_name: str,
    version: str,
    data_root: Path,
    auth_open: bool,
    providers: tuple[str, ...],
    needs_fix: list[str],
    non_utf8: str | None,
    offer: frozenset[str] | None,
    offer_faults: list[str],
) -> str:
    header_plain = f"Running {brand_name} {version}."
    info_lines = (
        f"{BOLD}{header_plain}{RESET}",
        f"{DIM}{'-' * len(header_plain)}{RESET}",
        f"{DIM}Serving:{RESET}",
        "  Webapp   /",
        "  API      /api/v1",
        "  Docs     /docs",
        "",
        f"{DIM}Data: {data_root}{RESET}",
        *_auth_lines(auth_open=auth_open, providers=providers),
        *(f"{YELLOW}  FIX: {row}{RESET}" for row in needs_fix),
        *_encoding_lines(non_utf8),
        *_offer_lines(offer, offer_faults),
    )
    glyph_lines = [_glyph_row(row, shade) for row, shade in zip(_GLYPH_PLAIN, _SHADE, strict=True)]
    blank_glyph_col = " " * _GLYPH_WIDTH
    rows = [
        f"{glyph_lines[i] if i < len(glyph_lines) else blank_glyph_col}{_GLYPH_GUTTER}{text}"
        for i, text in enumerate(info_lines)
    ]
    return "\n".join(rows)

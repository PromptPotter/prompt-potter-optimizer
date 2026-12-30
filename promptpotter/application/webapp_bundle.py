"""What `/health` says to a page the checkout's API moved past."""

import json

from promptpotter.config.paths import source_checkout_root, webapp_static_root
from promptpotter.domain.said import Said


def stale_page(contract: str) -> Said | None:
    """A checkout serves `webapp/out/` as last built, however old: said where the API it was built against, stamped
    beside it (`webapp/vite.config.ts::BUILD_SOURCE`), is not *contract*, the one served now."""
    served = webapp_static_root()
    if source_checkout_root() is None or not served.is_dir():
        return None
    try:
        built = json.loads((served / "build-source.json").read_text(encoding="utf-8")).get("served_contract")
    except OSError, ValueError, AttributeError:
        built = None
    if built == contract:
        return None
    return Said(
        key="webapp:bundle",
        tone="warn",
        label="This page is out of date",
        sub="the page was built against another API than this checkout's: "
        "run `npm run build` in webapp/, then reload the page.",
    )

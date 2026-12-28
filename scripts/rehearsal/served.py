"""One release's own app over the data root `PROMPTPOTTER_HOME` names, in its offline world: no socket, no spend. Run
under the interpreter and import path of the release it asks (`scripts/rehearse_upgrade.py`), so it names nothing only
one release has."""

import json
import logging
import os
import time
from typing import Any
from urllib.parse import parse_qs, urlsplit

import offline_world

from promptpotter.application.maintenance import landing

landing.entry_root()
world = offline_world.Router.idle()
offline_world.optimizer(world)
# A pass outside a run opens no session, which posts them.
world.backend.terms = ["yes", "no"]
offline_world.held(world)
logging.disable(logging.INFO)

from fastapi.testclient import TestClient  # noqa: E402

from promptpotter.config.settings import TERMS_VERSION, settings  # noqa: E402
from promptpotter.infrastructure.identity.grants import IdentityPaths  # noqa: E402
from promptpotter.infrastructure.identity.oidc import GoogleProviderClient, ProviderIdentity  # noqa: E402
from promptpotter.infrastructure.store.io import write_json  # noqa: E402
from promptpotter.infrastructure.store.root import Root  # noqa: E402
from promptpotter.main import app  # noqa: E402

# A person starts as many over an evening; here they come in one minute.
settings.USER_RATE_BURST = 100
ROOT = Root.from_env()
# Beside the folder: what its accounts hold outside it.
KEPT = ROOT.home.with_suffix(".kept.json")
ORIGIN = "https://testserver"


async def _redeemed(_: object, *, code: str, nonce: str) -> ProviderIdentity:  # noqa: ARG001 -- the client's signature
    """Google, redeeming a code as the person it names."""
    return ProviderIdentity(
        issuer="https://accounts.example", subject=code, email=f"{code}@example.com", provider="google"
    )


GoogleProviderClient.exchange_code = _redeemed  # type: ignore[assignment,method-assign]


def lay_sign_in() -> None:
    google = {"client_id": "c", "client_secret": "s", "redirect_uri": f"{ORIGIN}/callback"}
    write_json(IdentityPaths(ROOT.projects_root).provider_config, {"google": google})


def client(**sent: Any) -> TestClient:
    """One visitor of the app; entered, it runs the app's own start and stop."""
    return TestClient(app, base_url=ORIGIN, **sent)


class RefusedError(RuntimeError):
    pass


class Browser:
    """*who*, signed in through the app's own flow."""

    def __init__(self, who: str) -> None:
        self.who, self.http = who, client()
        started = self.http.get("/api/v1/auth/login/google", follow_redirects=False)
        state = parse_qs(urlsplit(started.headers["location"]).query)["state"][0]
        landed = self.http.get(f"/api/v1/auth/callback/google?state={state}&code={who}", follow_redirects=False)
        self.landed_on = landed.headers.get("location")
        self.user_id: str = self.read("/auth/me")["user_id"]

    def post(self, kind: str, **sent: Any) -> Any:
        """The press's answer; a refusal raises."""
        headers = {"Origin": ORIGIN, "Idempotency-Key": os.urandom(8).hex()}
        answer = self.http.post(f"/api/v1/commands/{kind}", headers=headers, **sent)
        if answer.status_code >= 400:
            raise RefusedError(f"{self.who} {kind}: {answer.status_code} {answer.text[:600]}")
        print(f"{self.who}: {kind} {answer.status_code}", flush=True)
        return answer.json()

    def press(self, kind: str, **body: Any) -> Any:
        return self.post(kind, json=body)

    def read(self, path: str, **query: Any) -> Any:
        answer = self.http.get(f"/api/v1{path}", params=query)
        if answer.status_code >= 400:
            raise RefusedError(f"{self.who} GET {path}: {answer.status_code} {answer.text[:600]}")
        return answer.json()

    def accept(self) -> None:
        self.press("accept-terms", version=TERMS_VERSION)

    def settle(self, wait_s: float = 300) -> None:
        """Until nothing of this account's runs or waits."""
        until = time.monotonic() + wait_s
        while (box := self.read("/machine-status"))["running"] or box["queue"]:
            if time.monotonic() > until:
                raise RefusedError(f"still running after {wait_s}s: {json.dumps(box)[:900]}")
            time.sleep(0.3)

    def campaigns(self) -> dict[str, Any]:
        return {entry["address"]: entry for entry in self.read("/hierarchy")["entries"]}

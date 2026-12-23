"""Interleave an entry's opening of the box with the declared host's first claim, each on a fresh landed home."""
import asyncio, os, sys, tempfile, threading
from pathlib import Path
base = Path(tempfile.mkdtemp(prefix="h1f3-"))
os.environ["PROMPTPOTTER_HOME"] = str(base / "h0")
from promptpotter.application import health
from promptpotter.application.maintenance import landing
from promptpotter.application.maintenance.landing import entry_root, land_at_entry
from promptpotter.application.account import account_of, sign_in, AccountCeilingError
from promptpotter.application.browser_sign_in import claim_box
from promptpotter.config.settings import settings
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import OWNER_COMMAND_CAPABILITIES, IdentityContext, TenantId, UserId, default_identity
settings.HOST_ADMIN_EMAIL = "root@x.com"
from dataclasses import replace
me = IdentityContext(user_id=UserId("root-1"), tenant_id=TenantId("root-1"), email="root@x.com", capabilities=OWNER_COMMAND_CAPABILITIES, host=True)
real = health.box_stores
def fresh(n, recorded):
    os.environ["PROMPTPOTTER_HOME"] = str(base / n); r = entry_root(); land_at_entry(r, every_treatment=False)
    d = build_stores(default_identity(), root=r)
    if recorded: account_of(d)
    return r
def verdict(label, r, first):
    P = r.projects_root
    stands = (P / "default").exists()
    again = claim_box(r, user_id="root-1", email="root@x.com")
    print(f"{label:62} first claim refused={bool(first)} default re-made={stands} next claim: {'ok' if again is None else 'REFUSED both exist' if 'both' in again else again}", flush=True)
for recorded in (True, False):
    # A: the entry read 'no host', then the whole sign-in runs, then the entry makes the directory.
    r = fresh(f"A{recorded}", recorded); said = []
    def signs():
        said.append(claim_box(r, user_id="root-1", email="root@x.com")); sign_in(build_stores(me, root=r), device=None)
    t = threading.Thread(target=signs)
    def slow(root):
        got = real(root); t.start(); t.join(1.0); return got   # the sign-in gets 1 s to finish while the entry holds its answer
    health.box_stores = slow
    try: land_at_entry(r, every_treatment=False)
    finally: health.box_stores = real
    t.join(); verdict(f"A read, claim+sign-in, make (terminal record={recorded})", r, said[0])
    # B: the whole entry runs between the claim and the host's record.
    r = fresh(f"B{recorded}", recorded); first = claim_box(r, user_id="root-1", email="root@x.com")
    land_at_entry(r, every_treatment=False); sign_in(build_stores(me, root=r), device=None)
    verdict(f"B claim, entry, sign-in (terminal record={recorded})", r, first)
settings.MAX_ACCOUNTS = 0
s = build_stores(IdentityContext(user_id=UserId("eve"), tenant_id=TenantId("eve"), email="e@x.com", capabilities=OWNER_COMMAND_CAPABILITIES), root=r)
try: sign_in(s, device=None)
except AccountCeilingError: print("a sign-up refused at the ceiling left projects/eve:", s.base_dir.exists())

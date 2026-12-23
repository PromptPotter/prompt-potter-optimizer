"""Shared by the throwaways: a sign-in driven through `sign_in_oidc`, the one door, on a fresh landed home."""
import os, tempfile
from pathlib import Path
base = Path(tempfile.mkdtemp(prefix="h1f4-"))
os.environ["PROMPTPOTTER_HOME"] = str(base / "h0")
from promptpotter.application import browser_sign_in, health
from promptpotter.application.account import account_of, delete_account
from promptpotter.application.maintenance.landing import entry_root, land_at_entry
from promptpotter.config.settings import settings
from promptpotter.infrastructure.identity.accounts import build_identity_bundle
from promptpotter.infrastructure.identity.grants import IdentityPaths
from promptpotter.infrastructure.identity.oidc import ProviderIdentity
from promptpotter.infrastructure.store.stores import build_stores
from promptpotter.shared.identity import default_identity
settings.HOST_ADMIN_EMAIL = "root@x.com"
def fresh(n, recorded=False):
    os.environ["PROMPTPOTTER_HOME"] = str(base / n); r = entry_root(); land_at_entry(r, every_treatment=False)
    if recorded: account_of(build_stores(default_identity(), root=r))
    return r
def signs(r, who):
    v = ProviderIdentity(issuer="https://i", subject=who, email=f"{who}@x.com", provider="google")
    return browser_sign_in.sign_in_oidc(build_identity_bundle(IdentityPaths(r.projects_root)), v, r, device=None)
def said(got): return (getattr(got, "refusal", None) or f"signed in, opened={got.arrival.opened}") + "".join(f" | rings: {x}" for x in got.rings)
def tree(r): return sorted(f"{p.name}/{'user.json' if (p/'user.json').exists() else '(no record)'}" for p in r.projects_root.iterdir() if p.is_dir() and not p.name.startswith('.'))

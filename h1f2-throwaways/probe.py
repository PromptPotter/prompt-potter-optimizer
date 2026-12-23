"""h1f2 throwaway: each act on a scratch home, printed. Run with a tree's own venv: `python probe.py`."""
import asyncio, os, sys, tempfile, uuid
from pathlib import Path
home = Path(tempfile.mkdtemp(prefix="h1f2-")) / "home"
os.environ["PROMPTPOTTER_HOME"] = str(home)
from promptpotter.application import health
from promptpotter.application.maintenance.landing import entry_root, land_at_entry
from promptpotter.application.account import account_of, delete_account, sign_in
from promptpotter.application.browser_sign_in import claim_box, sign_in_refused
from promptpotter.application.commands.dispatcher import CommandCall, CommandDispatcher
from promptpotter.config.settings import settings
from promptpotter.domain.command_kinds import Door
from promptpotter.domain.command_payloads import SetUserSettingsPayload
from promptpotter.domain.cycle_paths import CycleHop
from promptpotter.infrastructure.store import io
from promptpotter.infrastructure.store.stores import build_stores, inner_tree
from promptpotter.infrastructure.store.user_store import count_accounts
from promptpotter.shared.identity import (OWNER_COMMAND_CAPABILITIES, IdentityContext, TenantId, UserId, default_identity)

def who(uid, email):
    return IdentityContext(user_id=UserId(uid), tenant_id=TenantId(uid), email=email, capabilities=OWNER_COMMAND_CAPABILITIES)
def said(label, act):
    try: got = act(); got = "ok" if got is None else type(got).__name__ if not isinstance(got, (bool, int, str)) else got
    except Exception as e: got = f"{type(e).__name__}: {e}"
    print(f"{label:58} {got}")
settings.MAX_ACCOUNTS = 100
root = entry_root(); P = root.projects_root
print("empty home, before entry: projects/default stands", (P/"default").is_dir())
land_at_entry(root, every_treatment=False)
print("after land_at_entry:      projects/default stands", (P/"default").is_dir(), "| accounts", count_accounts(P))
land_at_entry(root, every_treatment=False)
said("second entry (landed already)", lambda: None)
said("a refused sign-in is filed on the box's trail", lambda: sign_in_refused(root, "google", "probe", "code_exchange_failed"))
settings_call = lambda key: CommandCall(SetUserSettingsPayload(demo_mode_enabled=True), idempotency_key=key, door=Door.API)
said("auth-off host's first command", lambda: asyncio.run(CommandDispatcher(build_stores(default_identity(), root=root)).dispatch(settings_call("h1"))))
print("accounts after the host's first command", count_accounts(P))
# erase
for n, (label, act) in enumerate({
    "take_lock": lambda s: io.take_lock(s.base_dir/".workspace"/"x.lock", wait_s=0).release(),
    "claim_dir": lambda s: io.claim_dir(s.base_dir/"campaigns"/"c1"),
    "ledger append": lambda s: io.append_jsonl(s.base_dir/".workspace"/"x.jsonl", {"a": 1}),
    "account_of": lambda s: account_of(s),
    "keyed retry": lambda s: asyncio.run(CommandDispatcher(s).dispatch(settings_call("k"))),
}.items()):
    uid = f"ada-{n}"; s = build_stores(who(uid, f"{uid}@x.com"), root=root)
    first = sign_in(s, device=None).opened
    asyncio.run(CommandDispatcher(s).dispatch(settings_call("k")))
    delete_account(P, uid, actor="probe"); assert not (P/uid).exists()
    said(f"erased (opened={first}), then {label}", lambda: act(s))
    print(f"{'':58} projects/{uid} re-made: {(P/uid).exists()}")
back = build_stores(who("ada-0", "ada-0@x.com"), root=root); 
if (P/"ada-0").exists(): io.rmtree_robust(P/"ada-0")
print("a returning person's sign-in opens anew:", sign_in(back, device=None).opened)
tenant = build_stores(default_identity(tenant_id="typo"), root=root)
said("--tenant of no account: its first command", lambda: asyncio.run(CommandDispatcher(tenant).dispatch(settings_call("t"))))
print("projects/typo made:", (P/"typo").exists())
# inner
host = build_stores(default_identity(), root=root); hop = CycleHop(campaign_id="outer__000000", cycle_id="cycle_outer")
host.campaigns.mint_cycle(hop); inner_home = io.homed(host.base_dir)[0]/io.INNER_TREES_DIR
tree = inner_tree(host, (hop,)); tree.campaigns.list_campaign_ids()
print("a read through inner_tree: .inner made", inner_home.exists())
if hasattr(io, "make_workspace"): io.make_workspace(tree.base_dir)
ih = CycleHop(campaign_id="innerds__20260101-000000", cycle_id="inner-cycle-0"); tree.campaigns.mint_cycle(ih)
host.campaigns.delete_inner_tree((hop,)); inner_tree(host, (hop,)).campaigns.list_campaign_ids()
print("after delete_inner_tree and a read: tree stands", tree.base_dir.exists())
said("a write in flight into the deleted inner tree", lambda: io.append_jsonl(tree.base_dir/".workspace"/"x.jsonl", {"a": 1}))
print("inner tree re-made:", tree.base_dir.exists())
# host's first sign-in, on a fresh home whose terminal opened nothing but its workspace
from dataclasses import replace
home2 = home.parent/"home2"; os.environ["PROMPTPOTTER_HOME"] = str(home2)
r2 = entry_root(); land_at_entry(r2, every_treatment=False); settings.HOST_ADMIN_EMAIL = "root@x.com"
print("fresh home 2: accounts before", count_accounts(r2.projects_root), "| claim refused:", claim_box(r2, user_id="root-1", email="root@x.com"))
print("host's first sign-in opened:", sign_in(build_stores(who("root-1", "root@x.com"), root=r2), device=None).opened, "| default stands", (r2.projects_root/"default").exists())
land_at_entry(r2, every_treatment=False)
print("next entry after the claim: default re-made", (r2.projects_root/"default").exists(), "| box is", health.box_stores(r2).tenant_id)

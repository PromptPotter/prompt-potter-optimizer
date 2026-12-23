"""Real threads, each parked after its FIRST lock (up to 1 s) until the other holds its own, then both go on."""
import contextlib, threading, time
from common import *
from promptpotter.application import account
from promptpotter.application.jobs import interlock
from promptpotter.application.jobs.registry import JobRegistry
from promptpotter.config.paths import ACCOUNTS_LOCK, jobs_dir
from promptpotter.infrastructure.store import io
from promptpotter.infrastructure.store.io import make_workspace
first, met = {}, None
def took(what):
    me = threading.current_thread().name
    if met is None or me not in met: return
    print(f"   {time.monotonic()-t0:5.2f}s {me} holds {what}", flush=True)
    if me not in first:
        first[me] = what; met[me].set()
        next(e for n, e in met.items() if n != me).wait(1.0)
real_gate, real_take = interlock.AdmissionGate.held, io.take_lock
@contextlib.contextmanager
def gate(self, *, launching):
    outer = self._depth == 0
    with real_gate(self, launching=launching):
        if outer: took("the gate")
        yield
def take(path, *, wait_s):
    got = real_take(path, wait_s=wait_s)
    if got is not None and path.name == ACCOUNTS_LOCK: took("the accounts lock")
    return got
interlock.AdmissionGate.held, io.take_lock = gate, take
def launch(r):  # `quota.py::check_launch_quotas` under `request_jobs`' gate
    from promptpotter.shared.identity import default_identity as d
    s = build_stores(d(tenant_id="new"), root=r); make_workspace(s.base_dir)
    with JobRegistry.attach(s.jobs_dir).admission_gate(launching=True): return "opened " + account_of(s).user_id
for name, act in (("claim", lambda r: said(signs(r, "root"))), ("launch", launch)):
    met = None; r = fresh(f"L{name}", True)
    d = r.projects_root / "default" / "campaigns" / "c1"; d.mkdir(parents=True); (d / "campaign.json").write_text("{}")
    ann = signs(r, "ann").arrival.user.user_id
    print(f"{name} beside delete-account; terminal's campaigns: {build_stores(default_identity(), root=r).campaigns.list_campaign_ids()}")
    met, first, t0 = {"delete": threading.Event(), name: threading.Event()}, {}, time.monotonic()
    def run(n, f):
        try: out = f()
        except BaseException as x: out = f"RAISED {type(x).__name__}: {x}"
        print(f"   {time.monotonic()-t0:5.2f}s {n} ends: {out}", flush=True)
    ts = [threading.Thread(target=run, name=n, args=(n, f)) for n, f in (("delete", lambda: delete_account(r.projects_root, ann, actor="t")), (name, lambda: act(r)))]
    [t.start() for t in ts]; [t.join(30) for t in ts]
    print("   standing:", tree(r), "hung:", [t.name for t in ts if t.is_alive()])

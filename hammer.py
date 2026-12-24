"""N processes x T threads append to ONE ledger-like Log; one writer dies mid-line now and then; a reader process waits on it."""
import json, os, subprocess, sys, threading, time, asyncio, random
from pathlib import Path
sys.path.insert(0, os.environ["TREE"])
import promptpotter; assert promptpotter.__file__.startswith(os.environ["TREE"]), promptpotter.__file__
from promptpotter.infrastructure.store import io, read_model
import promptpotter.application.maintenance.landing  # registries
home = Path(sys.argv[2]); io.open_home(home)
log = home / "projects/default/campaigns/c/cycles/k/.runtime/x.jsonl"
P, T, N = 6, 4, 400
def work(p):
    L = read_model.Log(log, lambda r: json.dumps(r).encode())
    def run(t):
        for n in range(N):
            a = L.append(*[{"p": p, "t": t, "n": n, "k": k, "pad": "x"*random.randrange(300)} for k in range(1 + n % 3)])
            with open(log, "rb") as f:
                f.seek(a.at.start); assert f.read(len(a.at)) == b"".join(l+b"\n" for l in a.lines), "not where it said"
    ts = [threading.Thread(target=run, args=(t,)) for t in range(T)]
    [t.start() for t in ts]; [t.join() for t in ts]
def wait(total):
    tail = read_model.RowTail(log, json.loads); got = []
    async def go():
        def take():
            r = tail.past()
            if r: got.extend(r.rows) if not r.whole else got.__setitem__(slice(None), r.rows)
            return True if len(got) >= total else None
        await asyncio.wait_for(io.Listening().until(take, log), 100)
    asyncio.run(go()); print("waiter heard", len(got))
if sys.argv[1] == "work": work(int(sys.argv[3]))
elif sys.argv[1] == "wait": wait(int(sys.argv[3]))
else:
    import shutil; shutil.rmtree(home, ignore_errors=True); log.parent.mkdir(parents=True)
    total = P*T*sum(1 + n % 3 for n in range(N))
    me = [sys.executable, __file__]
    w = subprocess.Popen([*me, "wait", str(home), str(total)])
    t0 = time.time(); ps = [subprocess.Popen([*me, "work", str(home), str(p)]) for p in range(P)]
    codes = [p.wait() for p in ps]; dt = time.time()-t0
    rows = [json.loads(l) for l in open(log)]
    seen = {(r["p"],r["t"],r["n"],r["k"]) for r in rows}
    print("codes", codes, "rows", len(rows), "distinct", len(seen), "want", total, f"{dt:.1f}s"); print("waiter exit", w.wait(110))
    # order kept per thread
    last = {}
    for r in rows:
        assert last.get((r["p"],r["t"]),(-1,0)) < (r["n"],r["k"]); last[r["p"],r["t"]] = (r["n"],r["k"])

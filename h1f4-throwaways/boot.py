"""A real uvicorn on an empty home; only Google's code exchange is answered here: the code names the person."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path
if sys.argv[1:] == ["serve"]:
    from promptpotter.infrastructure.identity.oidc import GoogleProviderClient, ProviderIdentity
    async def ex(self, *, code, nonce): return ProviderIdentity(issuer="https://i", subject=code, email=f"{code}@x.com", provider="google")
    GoogleProviderClient.exchange_code = ex
    import uvicorn; uvicorn.run("promptpotter.main:app", port=8017, log_level="warning"); sys.exit()
import httpx
home = Path(tempfile.mkdtemp(prefix="h1f4-boot-")); P = home / "projects"
env = {**os.environ, "PROMPTPOTTER_HOME": str(home), "HOST_ADMIN_EMAIL": "root@x.com", "MAX_ACCOUNTS": "2"}
def tree(): return sorted(f"{p.name}/{'user.json' if (p/'user.json').exists() else '(no record)'}" for p in P.iterdir() if p.is_dir() and not p.name.startswith("."))
from promptpotter.infrastructure.identity.grants import IdentityPaths
cfg = IdentityPaths(P).provider_config; cfg.parent.mkdir(parents=True, exist_ok=True)
cfg.write_text(json.dumps({"google": {"client_id": "c", "client_secret": "s", "redirect_uri": "http://127.0.0.1:8017/cb"}}))
srv = subprocess.Popen([sys.executable, "-X", "utf8", __file__, "serve"], env=env)
try:
    for _ in range(80):
        try: h = httpx.get("http://127.0.0.1:8017/health", trust_env=False).status_code; break
        except httpx.TransportError: time.sleep(0.5)
    print("health", h, tree())
    for who in ("root", "ada", "eve", "ada", "root"):
        with httpx.Client(base_url="http://127.0.0.1:8017", trust_env=False) as c:
            prefix = next(p for p in ("/api/v1/auth", "/auth", "/api/auth") if c.get(f"{p}/login/google").status_code == 307)
            loc = c.get(f"{prefix}/login/google").headers["location"]
            state = httpx.URL(loc).params["state"]
            a = c.get(f"{prefix}/callback/google", params={"state": state, "code": who})
            print(who, a.status_code, a.headers["location"], tree())
finally: srv.terminate(); srv.wait()

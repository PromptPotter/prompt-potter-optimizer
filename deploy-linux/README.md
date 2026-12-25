# Linux deploy via Cloudflare Tunnel

End state:
- Linux box runs `uvicorn $APP_MODULE` on `127.0.0.1:8001` under **systemd**
  (auto-restart, survives reboot).
- `cloudflared` runs as another systemd service, exposing it at
  `https://$PUBLIC_HOSTNAME` over Cloudflare's HTTPS edge.
- No open ports on your router, no static IP, free.

## Adopter config (do this first)

Every script reads its values from `deploy.config` (gitignored), falling back
to generic placeholders if it's absent. Copy the example and fill in your own app:

```bash
cd deploy-linux
cp deploy.config.example deploy.config
$EDITOR deploy.config        # set APP_NAME, APP_MODULE, REPO_URL, INSTALL_DIR, DATA_DIR, PUBLIC_HOSTNAME, …
```

Every value can also be overridden inline for a one-off, e.g.
`PUBLIC_HOSTNAME=staging.example.com ./install-tunnel.sh`.

## Running it under your own name

**The brand is data; the identity is code.** Anything a customer reads — names, URLs, legal links —
comes from declarations outside the source tree, and upstream never has to know. The package name,
the CLI verb and the on-disk state tree are identity: renaming them costs you every merge from
upstream afterwards. Four renames, increasingly expensive, and **most forks only ever do the first
two**:

| Tier | You change | Costs you |
|---|---|---|
| 0 | the repo name, and fork-vs-mirror | nothing, if you decide it first |
| 1 | `deploy.config`'s `--- brand ---` block → rebuild | nothing — it is data |
| 2 | `deploy.config`'s hostname/unit block | one re-run of the install scripts |
| 3 | the package, the CLI verb, the `.promptpotter/` state tree | merge conflicts forever, and orphaned campaigns |

Do them in order, and **verify sign-in end to end between 2 and 3** — tier 2 is what breaks the OIDC
round trip, and tier 3 makes that breakage much harder to attribute.

**Tier 1.** The `--- brand ---` block is the ONE declaration: `brand-env.sh` writes the engine's copy
into `.env` and exports the webapp's `VITE_*` twins before the build, on both `bootstrap.sh`
and `update.sh` — so editing the block and re-deploying repaints the install, and an update never
repaints it back. An unset value is never written, so a half-filled block leaves upstream defaults
standing. Three rules the fields encode: **`PUBLISHER_*` is yours, the provider is not** (the
provider names who *powers* it — provenance, the one field with no override);
**`MARKETING_URL=""` drops the login showcase whole**, so a reseller never funnels its paying users
upstream; and **`TERMS_URL` / `PRIVACY_URL` / `IMPRINT_URL` are separate overrides**, because
clearing the marketing URL must not take the consent links down with it. The webapp inlines its half
at build time, so **the rebuild IS the rename** — there is no runtime brand config to drift.

**Swapping the mark is a file swap, not a config key.** The files under `webapp/public/brand/`, and
nothing else refers to them: `mark-pot.png` (login eyebrow, sidebar, running-jobs button,
About-this-unit, the per-surface tab mark) with its large twin `mark-pot-512.png` (the login panel's
background vessel), the `tab-icon-pot-32` ink/bone pair, and `app-icon-pot-512.png`. Three constraints they carry: **the alpha
channel is the mark** — it is masked and painted with `currentColor`, so artwork with the ink baked in
cannot tint; the tab icon is **two files**, because a raster cannot carry the light/dark media query
internally; and the app icon must stay **opaque**, because a launcher composites it onto a ground you do
not control. **Do not wrap the mark in a circle** to make one file survive both themes — the tab pair is
what solves that. `SurfaceFavicon.tsx`'s gold/ink tab grounds have no override yet, so a distributor's tab
still says *which install* this is in our colours. Why each constraint exists →
[`promptpotter-web/BRAND.md`](../../promptpotter-web/BRAND.md) § Replacing the mark.

**Tier 2** is the rest of `deploy.config` — systemd unit, cloudflared tunnel, install dir, public
hostname — which the `deploy-linux/*.sh` scripts read and nothing else (`.env`'s `PUBLIC_ORIGIN` is
written from `PUBLIC_HOSTNAME`). **One file the scripts do not write, and sign-in stays broken until it
moves:** `$DATA_DIR/identity/oidc.json`'s `redirect_uri`, plus the matching redirect URI in the OAuth
provider's console. The failure is silent from the app's side — the provider rejects the callback, so
nothing on the box logs a cause.

**Tier 3** renames the `promptpotter` package, its CLI verb, the `$PROMPTPOTTER_*` variables and the
state tree. The tree is named in one place (`config/paths.py`), so the tier is cheap to *write* and
expensive to *live with*. **Move the tree; never teach the resolver to read both**, and count what
would move first: `ls $DATA_DIR/projects/*/campaigns`.

**Never rename**, at any tier: the **provider** (provenance, not a label) · a block pack's
**`works`** keys (a citation) · **`name:` in
`assets/optimizers/potter/pipeline.yaml`**, which identifies the optimizer pipeline rather than the seller.

*(Written against the live single-tenant install; no second unit has been built from it, so tier 3
in particular has never been walked. Expect the first real adopter to find a gap.)*

## One-time prep (on Cloudflare's side, ~3 min)

Cloudflare must be the authoritative DNS for `$PUBLIC_HOSTNAME`. On the Free plan
that means the **whole parent zone** lives at Cloudflare (a subdomain-only zone is
refused on Free) — add `<your-domain>` as a site and point its nameservers at
Cloudflare. Once the zone shows **Active**, `install-tunnel.sh` creates the
`$PUBLIC_HOSTNAME` CNAME for you via `cloudflared tunnel route dns`.

## Run on the Linux box, in order

```bash
# 0. clone the repo to the path you give as INSTALL_DIR, and work from its deploy-linux/:
#    the scripts read files of the whole checkout
git clone https://github.com/<you>/<your-repo>.git ~/<app>/<your-repo>
cd ~/<app>/<your-repo>/deploy-linux
cp deploy.config.example deploy.config && $EDITOR deploy.config   # if not done already; uncomment DATA_DIR

# 0b. create the data folder, the one place the service may write
source ./deploy.config
sudo install -d -o "$RUN_USER" -g "$(id -gn "$RUN_USER")" -m 700 "$DATA_DIR"

# 1. install deps, build webapp:
./bootstrap.sh
# → seeds .env from .env.example, offers to set GROQ_API_KEY (any other provider key: edit .env),
#   provisions the shared TERMNORM_TOKEN

# 2. install uvicorn as a systemd service (will start on boot)
./install-service.sh

# 3. install + register cloudflared tunnel, route the hostname
./install-tunnel.sh
```

After step 3, `https://$PUBLIC_HOSTNAME` should load the dashboard at the root.

## Backend service (the optimizer needs one)

The optimizer drives a separate backend over `/matches` — clone it as a **git sibling** (not a release zip), then run it on `127.0.0.1:8000`:

```bash
git clone <backend>.git ~/potter/<backend>; cd ~/potter/<backend>/backend-api
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && cp .env.example .env && $EDITOR .env
```
Wrap it in a systemd unit like `install-service.sh` (`ExecStart … uvicorn main:app --host 127.0.0.1 --port 8000`, enabled so a reboot brings it back). Under SELinux the unit runs only off a `bin_t` label on the backend's `.venv/bin`, as `release-tree.sh` labels the app's (`semanage fcontext -a -t bin_t '<backend>/\.venv/bin(/.*)?'`, then `restorecon -RF`), and systemd reads no `EnvironmentFile=` under `$HOME`; otherwise it crash-loops on 203/EXEC. PromptPotter reaches it at `.env`'s `TERMNORM_ENDPOINTS` (`{"local": "http://127.0.0.1:8000"}` on one box; a dataset names another as `pipeline.endpoint`; unset, TermNorm is not configured). Set `BACKEND_DIR` / `BACKEND_SERVICE` in `deploy.config` **before** `./bootstrap.sh`, so bootstrap writes the shared `TERMNORM_TOKEN` into both `.env` files and `update.sh` keeps the backend in lockstep; otherwise copy the token into the backend's `.env` by hand, with `TERMNORM_REQUIRE_AUTH=true`. `update.sh` syncs the backend checkout, reinstalls its requirements and restarts its unit beside the optimizer, so a pushed backend change ships with the ordinary update; its health check presents the app's own `TERMNORM_TOKEN`, so a mismatched token fails the deploy.

## Defaults you can override

Set these in `deploy.config` (or pass on the command line). `deploy.config.example` declares every
key with why it exists — the brand block included; this is the map:

| var | default | meaning |
|---|---|---|
| `APP_NAME` | `myapp` | slug → systemd unit, tunnel name, install-dir, Description |
| `APP_MODULE` | `myapp.main:app` | uvicorn ASGI target |
| `ADMIN_BOT_MODULE` | `myapp.presentation.admin_bot` | admin-bot module (optional) |
| `BOT_ENV_FILE` | unset | the admin bot's own env file, once split; under SELinux it lives in `/etc` |
| `REPO_URL` | `…/CHANGE-ME/your-repo.git` | git clone source — **edit before bootstrap** |
| `INSTALL_DIR` | `$HOME/$APP_NAME/your-repo` | where the repo lands |
| `RUN_USER` | `$USER` | systemd `User=` |
| `DATA_DIR` | unset — **required** | the one directory the service may write, outside `$INSTALL_DIR` |
| `BIND_HOST` | `127.0.0.1` | uvicorn host (don't change unless you also expose LAN) |
| `BIND_PORT` | `8001` | uvicorn port |
| `WEBAPP_DIR` | `webapp` | static frontend dir built by `npm run build` |
| `HEALTH_PATH` | `/api/v1/health` | liveness endpoint the scripts curl |
| `MEMORY_MAX` | empty (no limit) | cgroup `MemoryMax` for the app unit |
| `BACKEND_DIR` / `BACKEND_SERVICE` / `BACKEND_PORT` | empty / empty / `8000` | the co-managed backend; empty skips it |
| `TUNNEL_NAME` | `$APP_NAME` | cloudflared tunnel name |
| `PUBLIC_HOSTNAME` | `app.example.com` | public hostname to route |
| `PUBLIC_ORIGIN` (in `.env`) | `https://$PUBLIC_HOSTNAME`, derived | the MCP door's one host and a CORS origin; `brand-env.sh` writes it |

## What's where after install

| thing | path |
|---|---|
| repo | `$INSTALL_DIR` |
| release tree | `$INSTALL_DIR/releases/<stamp>-<sha12>/` (`venv/`, the scripts that built it); `$INSTALL_DIR/current` names the live one |
| env file (secrets) | `$INSTALL_DIR/.env` — **0600 perms, don't commit**. Seeded by bootstrap; the app, the bot and every CLI read it themselves as `$RUN_USER`, and no unit loads it |
| writable surface | `$DATA_DIR`, required (campaigns, measurements, the run readout): the service cannot rewrite its own source, release or env file |
| uvicorn unit | `/etc/systemd/system/$APP_NAME.service` |
| cloudflared config | `~/.cloudflared/config.yml` + `~/.cloudflared/<UUID>.json` |
| logs (uvicorn) | `journalctl -u $APP_NAME -f` |
| logs (tunnel) | `journalctl -u cloudflared -f` |
| logs (admin bot) | `journalctl -u $APP_NAME-admin-bot -f` |

## Verifying

```bash
# local — uvicorn alive
curl http://127.0.0.1:8001/api/v1/health

# tunnel up
sudo systemctl status cloudflared

# from outside
curl -I https://$PUBLIC_HOSTNAME/api/v1/health
```

## Updating later — one command

```bash
"$INSTALL_DIR/current/deploy-linux/update.sh"            # the tracked branch's tip: a preview's daily deploy
"$INSTALL_DIR/current/deploy-linux/update.sh" v0.8.17    # a release: name its tag, the only way live moves
```

The entry is always the RUNNING release's own copy: the checkout is never reset, so its tracked scripts
stay as old as its last clone, and `$INSTALL_DIR/deploy-linux/` holds only `deploy.config`.

**Live moves only at a release; daily work deploys to a [preview](#a-preview-beside-live).** The new code is
built BESIDE the running one and switched in at the stop, so the running server never reads a byte that
moves under it; keeping daily deploys on the preview still limits live's restarts to releases.

It resolves origin's tip, or the tag, branch or commit you name, builds that commit's release tree
(its venv from `uv.lock`'s pins, its webapp branded as this box, its wheel, by `scripts/build_release.py`),
lands the data root with the services stopped where the landing changes it, switches `current` in one rename and restarts the app,
plus the backend when `BACKEND_DIR` is set. Re-runnable. Worth knowing:

- **The entry hands off.** It takes the target's own `deploy-linux/` out of the object store into the new
  release dir and runs THAT copy, so the landed code's scripts run its landing by construction.
- **It refuses a box whose unit cannot run a verb**: no `DATA_DIR`, no `current`, no box key at `BOX_KEY`,
  a unit that does not run `current`, or an env file systemd loads over `.env`. Before anything moves it
  exits with nothing changed: run `./install-service.sh` (the first run builds the first release from the
  checkout's `HEAD`, and restarts nothing unless that release loads the data root). A box from v0.9.1 has no
  releases and its own `update.sh` has moved its checkout by then: the script says so, and the way to v0.9.2.
- **A restart signals the API alone** (`KillMode=process`): a run is its own process, so one in
  flight finishes and the returning API reads it off its lock. The app's unit is rewritten only by
  `./install-service.sh`.
- **It refuses to land while a run on another landing key is live**: such a run writes ledger shapes
  the landed code may refuse. Before the build, the running release's `deploy-wait` reads the
  target's `promptpotter/infrastructure/landing_key.json` on stdin and, on another key, names every job
  holding spend (`held …`); the script exits with nothing changed. Re-run once that run pauses or ends.
  On `clear <path>` it builds, then takes the deploy lock at that path (`jobs/.deploy.lock`,
  `flock -w 5`; another deploy holding it refuses with nothing changed), asks `deploy-wait` again under
  it, and holds it from the dry run to the start, never across the build: meanwhile every launch that starts its own process is refused (`landing`, "Deploying new
  code") and the queue waits; a live run's own asks are admitted. `lslocks | grep deploy.lock` names
  the holder.
- **A killed deploy wedges nothing**: the kernel drops the lock with its last holder, the script or the
  `land-data` it runs. Before the stop the old API still stands on the old release, untouched; a deploy
  killed after the stop leaves the services stopped, and re-running `update.sh` lands and starts.
- **A refusal changes nothing; what is left is stop → copy → land → switch → start.** The new release's
  `land-data --dry-run` loads every file under the data root (a survivor is pinned in
  `docs/specs/data-root.generated.json`), writing nothing; the API still serving is named, not refused,
  but a job still running or queued refuses a `--reset`. On an `unloadable` line, a file no
  row names, a failed build or a held lock, the script removes the release and exits 1: the old release
  never stopped serving. No data is ever migrated: where run data does not load under the release, or a file
  no row names is in the way, it lands with `--reset` (`update.sh v0.8.19 --reset`), which is refused while a
  run is live.
  - **Every landing drops** each cached reply and banked answer the release cannot read. They were paid for,
    and are bought again when next needed. The dry run's first lines count them with the dollars they state, and
    the script goes on: the copy below is what still holds them.
  - **`--reset` also drops** every account's campaigns, cycles, drafts and command log, and the box log
    (`jobs/box.jsonl`: every job, the queue and today's launch counts, so each account's daily quota starts
    again), and **moves** each file no row names, never deleting one: an account's into its own
    `projects/<account>/.unnamed/<time>/`, any other (`site_records/` among them: hand it to the website's own
    service, `promptpotter-web`, `records/`) into `$DATA_DIR.unnamed/<time>/`. One inside a campaign's folder
    is that campaign's, and goes with its run.
  - **It keeps**, byte for byte, each account's user, terms, API keys, coupon, bills, uploads and own
    datasets, and the box's tokens, grants, blocklist, bulletins and deleted accounts' spent coupons. A dataset
    the release cannot read is named, and starts nothing until it is edited; any other of these that does not
    load refuses, `--reset` or not. The hand edits are under `Upgrading` in the release's own changelog,
    `https://github.com/PromptPotter/prompt-potter-optimizer/blob/<tag or commit>/CHANGELOG.md`: a box holds no
    copy, and the refusal prints the address.
  - From v0.9.1, update to v0.9.2 first: its bills lie in a file only v0.9.2 carries over, so a later release
    refuses it, `--reset` or not. Never move `charges.jsonl` out to pass.

  Last, with the API and the admin bot stopped, the script copies the data root aside where the landing changes
  it, then `land-data` plans again and writes (exit 3: nothing written, the old services start again, exit 1).
  Nothing rolls a landing back but that copy.
- **Every landing that changes the root takes its own copy**, `$DATA_DIR.before-update-<release>`, named for the
  release the root belonged to: the one that landed it, or came up healthy on it since. A release is healthy once
  every health line is green, or once it still answers as the next deploy stops it: a refused provider key keeps the
  exit code red and holds no copy. An older copy goes once a release is healthy and the newer copy's own release had
  been healthy, so two or three can stand, and by the same rule what the way back moved out of the root
  (`$DATA_DIR.before-update.landed-<time>`) and a copy you did not go back to (`$DATA_DIR.before-update.kept-<release>`)
  go. Each is as large as the root unless the filesystem shares the blocks:
  without that room the deploy refuses before it stops anything. Each holds every account's data: remove one by hand
  sooner once you will not go back.
- **The way back is a copy and its release, both or neither.** After a red health line, or a `land-data` that
  crashed (services stopped, exit 3), and at every refusal while the services are stopped, the script prints the one
  command: it stops the services, switches `current` back, moves what landed aside and what the copy holds into the
  root (a mount point too), and starts. What was written since the landing is lost to it, so no run may be in
  flight. Where the root's own release leads back it is the switch of `current` alone, and loses nothing. A deploy
  that finds another one holding the lock prints none: that one stopped the services.
- **A release under `releases/` is deleted by a deploy that goes on to stop the services, and never while a job holds
  spend**: a run reads its release's files to its last round. What stays is `current`'s, the root's owner and each
  copy's. The venv a pre-release box ran from is never deleted by a script: remove it by hand after a healthy deploy.
- **It restarts the admin bot but never rewrites its unit.** A change to that unit — its data root,
  its env file, its box key — needs `./install-admin-bot.sh`; the closing lines name a bot holding no box key.
- **The closing health line polls for up to 30s** (`health.sh::wait_healthy`) rather than probing
  once, since uvicorn takes a few seconds to bind. A red cross there means it really did not come up.
- **`Permission denied`?** The exec bit didn't survive the clone — run `bash update.sh` once.

## A preview beside live

A second instance on the same box tracks the branch you develop on, while live stays on the last release.
It has its own checkout, port, unit, env file and data root, and shares live's tunnel and OAuth client.
The scripts need no change; a second `deploy.config` drives them.

**Its `deploy.config`.** Copy live's and change these values:

```bash
APP_NAME="myapp-preview"                     # unit, box key path
SERVICE_NAME="myapp-preview"
INSTALL_DIR="$HOME/myapp/preview/your-repo"
BIND_PORT="8002"
DATA_DIR=/var/lib/myapp-preview              # never live's: a branch's land-data may reset it
PUBLIC_HOSTNAME="preview.example.com"
BRAND_SHORT_NAME="MyApp Preview"             # the login wordmark says which instance this is
# BACKEND_DIR stays unset: a preview deploy never syncs or restarts the backend, or rewrites its token.
```

**Its `.env`.** Copy live's, then edit it:
- Leave `PUBLIC_ORIGIN` as copied: the preview's first `update.sh` rewrites it from its own `PUBLIC_HOSTNAME`; empty `ALLOWED_ORIGINS`, which names live's other origins.
- Add `MAX_ACCOUNTS=0`, so only `HOST_ADMIN_EMAIL` opens an account.
- Add `MACHINE_RUN_CAPACITY=1`. Run slots, the daily quota and provider rate ceilings are counted per data
  root, so two instances otherwise double-book the machine and the provider key.
- Delete the `ADMIN_BOT_*`, `N8N_*` and `TRACE_VIEWERS` lines, so the preview sends no notices, sign-ups or traces into live's channels.

**Steps.** Run these on the box, in order:

```bash
git clone --branch <your dev branch> "$REPO_URL" "$HOME/myapp/preview/your-repo"
cd "$HOME/myapp/preview/your-repo/deploy-linux"
$EDITOR deploy.config                                         # the values above
install -m 600 "<live's INSTALL_DIR>/.env" ../.env && $EDITOR ../.env   # the edits above
sudo install -d -o "$USER" -g "$USER" -m 700 /var/lib/myapp-preview
install -d -m 700 /var/lib/myapp-preview/identity
( umask 077; python3 -c 'import json, sys
d = json.load(open(sys.argv[1])); d["google"]["redirect_uri"] = sys.argv[2]
json.dump(d, open(sys.argv[3], "w"), indent=2)' \
  "<live's DATA_DIR>/identity/oidc.json" \
  "https://preview.example.com/api/v1/auth/callback/google" \
  /var/lib/myapp-preview/identity/oidc.json )
./bootstrap.sh && ./install-service.sh                        # the EMPTY-workspace warning is expected
```

Then do three things by hand:
1. **OAuth console:** add `https://preview.example.com/api/v1/auth/callback/google` as a redirect URI on
   live's client.
2. **DNS:** add a proxied `CNAME` record named `preview` pointing at `<tunnel-uuid>.cfargotunnel.com`
   (the UUID of the tunnel live runs, from `cloudflared tunnel list`).
3. **Tunnel:** add one ingress rule before the closing `http_status:404` in `/etc/cloudflared/config.yml`,
   then run `sudo systemctl restart cloudflared`:

   ```yaml
     - hostname: preview.example.com
       service: http://127.0.0.1:8002
   ```

   Check it first with `cloudflared tunnel --config <edited copy> ingress validate`. Do **not** run
   `install-tunnel.sh` for the preview: it rewrites the whole file with one hostname and drops live's.

Never run `install-admin-bot.sh` for the preview either: one Telegram token cannot be polled twice.

From then on, `$INSTALL_DIR/current/deploy-linux/update.sh` of the preview deploys the dev branch's tip.

## Security posture

**The trust boundaries and where each is enforced** are
[`docs/operations/access-model.md`](../docs/operations/access-model.md)'s. On the box:

- **Signing up IS the grant.** OIDC provider config at `$DATA_DIR/identity/oidc.json`; what
  bounds a stranger is the host coupon `HOST_COUPON`, and how many there may be `MAX_ACCOUNTS`, not an
  approval queue.
- **`blocklist.json` is the revoke**, re-read on every request — edits are instant, no restart.
- **Set `HOST_ADMIN_EMAIL`** or nothing ever claims this box. Whichever provider verified that
  email, its sign-in is the host's. Unset, the terminal stays on the `default` tenant and the app
  logs a warning.
- **Don't stack Cloudflare Access in front of the OIDC gate** — a double-gate; pick one.
- **Back up the box key apart from the data root.** `install-service.sh` makes `/etc/$APP_NAME/box.key`
  (`BOX_KEY` in `deploy.config`) and hands it to the unit as its credential (`BOX_KEY_FILE=%d/box.key`),
  as `install-admin-bot.sh` hands it to the bot's; every account's held provider keys are sealed under it and
  each deleted account's fingerprint is made by it, so a data-root backup restores neither without it. No new
  account opens without the key, nor under another than the first one opened under, which
  `identity/spent_coupons.json` names; while that file or a sealed key stands, the script makes no new one.
- **Run a verb by hand through `current/deploy-linux/verb.sh <verb> …`**, never `current/venv/bin/python -m promptpotter`: it runs
  as the unit does (its data root, its hardening, the box key as the same credential), so a verb
  reading an account's keys opens them; `update.sh` runs every verb through it.

**The one rule: a control-plane change never has an inbound door open to the internet** — owned by
[`docs/decisions.md` § 0004](../docs/decisions.md#0004--operator-admin-channels). The blocklist edit
happens on the box, which reaches *out* to your phone. An external tool that must drive an admin
action goes behind an edge broker (Cloudflare Access service token) **plus** an app token, never a
bare public route.

### Hardening checklist

Each step is idempotent.

1. **Apply the hardened unit** — `./install-service.sh`, then `systemctl status $APP_NAME` and the
   health curl. A unit that fails to start: first suspects are `ProtectSystem=strict` (add the write
   path to `ReadWritePaths`) and `SystemCallFilter`. `MemoryDenyWriteExecute` is omitted on purpose;
   add it only after a clean smoke test. **systemd ≥ 247** (`ProtectProc`; `bootstrap.sh` checks it):
   a unit file skips a key it does not know, but `update.sh`'s `systemd-run -p` refuses it, so on
   an older systemd every verb of a deploy fails. `@privileged` and `@resources` are denied with
   `EPERM`; on the box, `systemctl show $APP_NAME -p SystemCallFilter --value | grep -cw setpriority`
   prints `0`.
2. **(Optional) cgroup bound** — `MEMORY_MAX="2G"` in `deploy.config`, re-run `install-service.sh`;
   a memory-starved run then dies as a clean cgroup OOM.
3. **Provision the PP↔TermNorm token.** A first install's `bootstrap.sh` generates `TERMNORM_TOKEN`;
   on an installed box it will not re-run (its `REPO_URL` guard exits first), so set the same token
   by hand in both `.env` files, with `TERMNORM_REQUIRE_AUTH=true` on TermNorm's side.
4. **Restart BOTH services** — PromptPotter reads `TERMNORM_TOKEN` once at boot. Verify
   `127.0.0.1:8000/status`: no `Authorization` → **401**, bearer → **200**. PP's reachability probe
   (`connectors/protocol.py::reached`) is unauthenticated and fails only on a refused
   connect.
5. **Confirm TermNorm's IP allowlist** (`backend-api/config/users.json`) lists PP's source IP; a
   remote PP needs its IP added, or `/matches` dropped from `protected_paths`.
6. **Never run TermNorm's dev launcher in prod** — `start-server-py-LLMs.sh` binds `0.0.0.0:8000`.
7. **Verify no surprise listener** — `ss -tlnp` shows only loopback `:8000` / `:8001` and
   cloudflared's outbound; the admin bot adds no port.
8. **The firewall is yours, deliberately not scripted** — ingress is tunnel-only, so a host firewall
   is defense-in-depth with real SSH-lockout risk. Add default-deny-inbound that **preserves SSH** by
   hand.

### Admin bot — blocking, delegating, auditing from Telegram

The only recurring admin action is taking access away. The bot long-polls Telegram (outbound only)
and is a courtesy control, not a boundary: a blocked person can sign up again from another address,
and the spend ceiling is what bounds a stranger.

**Setup.** Create a bot via [@BotFather](https://t.me/BotFather) for this box alone: Telegram hands a
bot's messages to ONE reader, so a bot that n8n or anything else also receives on (a webhook, a
second poller) leaves the admin bot deaf, and `channel:telegram` reads broken. Read your
`message.chat.id` off `getUpdates`, put the keys in the env file, then `./install-admin-bot.sh`.
Every key is a `Settings` field read from the environment or the install's `.env`
(`config/paths.py::env_file_path`).

```bash
ADMIN_BOT_TELEGRAM_TOKEN=123456:AA...           # from BotFather
ADMIN_BOT_CHAT_ID=987654321                      # your numeric chat id
ADMIN_BOT_PASSPHRASE=optional-extra-word         # optional 2nd factor
HOST_ADMIN_EMAIL=you@example.com                 # who may claim this box
```

- **`ADMIN_BOT_PASSPHRASE` belongs in the BOT's file** once `BOT_ENV_FILE` is split: a copy in the
  API's environment turns a read of that process into command authority.
- **Token and chat id live in the APP's file only** — the API sends on the same bot, and the bot
  reads the app's file itself, its own file's keys over it, so one edit reaches both. A copy in the bot's file is a
  second home: a re-issued token pasted into one leaves the other refused. `install-admin-bot.sh`
  warns.

**What it tells you, and how loud.** It rings for what wants you now: a health probe turning broken,
a new account (`/block-email` it or not), a sign-up refused at `MAX_ACCOUNTS`, the server stopping
runs it was serving, the box losing power or its battery reaching 15%. It is silent for the record:
a probe working again, a stop with nothing of its own running (a detached run continues,
unannounced), power back, the daily outside-visits digest. The
bot keeps its own clock whether or not commands can arrive: health and the briefing feed every 30
minutes, power every minute on a machine with a battery, the digest once a day after 07:00 box time.

**Outside visits.** Every request reaching the app from a public address without a session is kept
in `app_visits/requests.jsonl` (`presentation/api/middleware/visits.py`; the query only where
nothing answered, so a served sign-in code is never written), for 90 days. The digest
(`application/app_visits.py`) puts people first: an address counts as a person only when it
loaded a page of the app that exists (a path naming no file, so never the manifest or an icon) and
that page called the API. Every page is re-asked on each load, so a browser always asks for the
page first, and a link preview, an unnamed bot, or a guess answered by the 404 page does not count.
An address that called the API naming a page in the request it never loaded here is "unsure". Beside them stand people per day for the last week (no number for
a day before `app_visits/began.jsonl` says counting began; today always has one), then everything
else: bots that name themselves (headless browsers too), uptime checks that ask only
`/api/v1/health`, again and again, guessers that asked for pages that do not exist and loaded none
(sitemap hunters), fetchers that never loaded the app in a browser, and attack scans with what they were
after (a sitemap guess is never one). It is kept by date in `app_visits/digests.jsonl`, 90 days like the requests, and rings
only when a scan's request was answered.

**Your own browser is never a visitor.** Signing in as `HOST_ADMIN_EMAIL` leaves a `pp-self` cookie
on the parent domain (`app.example.com` → `example.com`). This app's record skips that browser
signed out, and the public site flags its visits `self`, so the morning briefing never counts you.
`?self=1` on any site page marks a browser that never signs in; `?self=0` takes the mark off.

A write is the terminal's verb of the same name, run on the terminal's own grammar
(each kind `domain/command_kinds.py::CommandKind.host_administered`; quote a text holding spaces): a misspelling answers that verb's
usage, and any other message the list of commands.

| You send | Effect |
|---|---|
| `/block-email <email>` · `/unblock-email <email>` · `/blocked` | Withdraw access (every command refused from the next request), give it back, list. |
| `/grant-delegation <sub_user_id> step,create` · `/revoke-delegation <sub_user_id>` · `/grants` | Delegate an attenuated sub-principal into your workspace, remove it, list. The id is the delegate's own account modal's (`/auth/me`). |
| `/set-coupon <user_id> --max-usd <usd\|unbounded> --max-tokens <n\|unbounded> [--afresh]` | Set that account's coupon; `--afresh` starts its draw now, so nothing charged before counts. The bill is never moved. |
| `/delete-account <user_id>` | Delete that account: its tree (campaigns, keys, bill), tokens, grants, sign-ins and bulletin dismissals. Refused for the host's and while it runs anything. If it used the free allowance, one row stays in `identity/spent_coupons.json`: a scrambled fingerprint of the account and how much of the allowance it used, which the next account on that sign-in opens on. A limit you set goes with the account: the next one has this server's standard allowance. The row names nobody; taking it out (leave the file's `key_id`) refills that sign-in's allowance. To leave none for one account, send `/set-coupon <user_id> … --afresh` before you delete it. The notices, the job log, your own command log (`projects/<your id>/.workspace/commands.jsonl`), the record of delegations and blocks (`identity/grants_audit.jsonl`, `identity/blocklist.json`, `identity/blocklist_audit.jsonl`), the app's journal and, where `N8N_SIGNUP_WEBHOOK_URL` is set, your CRM can still name the account. Copies `update.sh` took of the data root may still hold its files, until later updates remove them: `sudo find $DATA_DIR.before-update* -type d -name <user_id> -prune -exec rm -rf {} +` takes the files out now (an account that deletes itself sends you that line filled in), and what else names it in a copy goes with that copy. |
| `/trail <email>` · `/trail` | What that account did, oldest first, across every workspace it owns or acts in, with each notice about it and whether it reached you; bare, the host's own and every notice about no account (a refused sign-up, a health change, a landing), each `sent`, `refused` or `skipped`, its e-mail addresses blanked (`notices.jsonl`, `promptpotter/infrastructure/outbound.py::notify_operator`). |
| `/spend` | Every account's spend and output. |
| `/post-bulletin [--pops-up] "<text>"` · `/bulletins` · `/withdraw-bulletin <id>` | Post a bulletin to every account (`--pops-up` opens it on every page load until each account dismisses it), list what stands with each id, take one back. |

With a passphrase set, prefix **every** message with it (`my-word /block-email alice@example.com`). A
refused message and a lost one look identical in Telegram; `journalctl -u $APP_NAME-admin-bot`
tells them apart. Changes are audited to `blocklist_audit.jsonl` / `grants_audit.jsonl` in
`$DATA_DIR/identity/`.

### Optional outbound feeds

Every n8n webhook the app calls checks one secret, `N8N_WEBHOOK_SECRET`, sent as
`X-Webhook-Secret`: set it in the app's file only (the bot reads that file too), and give the
webhooks one n8n Header Auth credential with that name and value.

- **New accounts into your CRM** — `N8N_SIGNUP_WEBHOOK_URL`; the app POSTs the new account's
  contact fields on its first `/auth/me`, best-effort (`promptpotter/infrastructure/outbound.py::forward_new_account_to_crm`).
  Copy the path from the workflow's webhook node, not its file name; a `POST`-only webhook answers
  *"not registered"* to a browser GET, so confirm with the receiver's own API.
- **What accounts did, into your morning briefing** — `N8N_TRAIL_WEBHOOK_URL` in the **bot's**
  file; every half hour the bot POSTs the last 24 h of `/trail` lines plus the box's health
  (`promptpotter/application/notices.py::forward_trail_to_briefing`). Each send is the whole window, so an offline box
  shows as an old `as_of`. Its `verdict` is the box's one standing over every probe (`state`: `held`,
  `broken` or `unverified`; the names under `broken` and `unverified`; `said`, the line to print; each
  probe's own `state`, `said`, `since` and `fix` stand under `health`): a
  receiver prints it, and reads an arrival as the box talking, never as the box well. `/api/v1/health`
  serves the same word as `status`, as last checked. The briefing cannot ask — that would be an inbound cross-tenant read.
- **Your own runs' traces, to Langfuse or MLflow** — `TRACE_VIEWERS` in the app's file names the viewers; unset,
  nothing leaves, whatever keys the file holds ([observability](../docs/operations/observability.md)). Their
  clients come with the next release built after it is set: run `update.sh` once.
- **The box's health** — `promptpotter health` runs every probe (`application/health.py::probes`:
  remote backends, each sign-in provider's view of `oidc.json`, each LLM key, and the operator
  channel itself, `channel:telegram`, broken on a refused token or a webhook holding the bot, which
  no notice can report; what the admin bot's own poll was refused, a second poller included, stands
  as the channel's state until a poll is answered); a state change is
  recorded on the box's workspace ledger and told to the bot's chat. It runs at app start, before
  each briefing, and in `update.sh`, where a broken probe fails the deploy.

Your website's own records (visits, sign-ups, newsletter, messages) are not this app's: the site
keeps them in its own small service beside it (`promptpotter-web` repo, `records/`).

### Secret hygiene

- `.env` is `chmod 600` and never committed.
- The app holds the data root closed to group and others whoever launches it
  (`store/private_root.py::hold_private`), and every verb `update.sh` runs on it runs
  under the units' own environment and hardening block (`hardening.sh::unit_hardening`); the build's `offer-extras`
  reads `.env` alone, over an empty root.
- A leaked `ADMIN_BOT_TELEGRAM_TOKEN`: re-issue via @BotFather, paste it into the app's `.env`,
  restart both units.

## Uninstall

```bash
sudo systemctl disable --now $APP_NAME
sudo rm /etc/systemd/system/$APP_NAME.service
sudo cloudflared service uninstall
cloudflared tunnel delete $TUNNEL_NAME
rm -rf $INSTALL_DIR ~/.cloudflared
```

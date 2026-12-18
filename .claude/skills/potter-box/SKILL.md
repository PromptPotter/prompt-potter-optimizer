---
name: potter-box
description: >-
  Operating the self-hosted Linux box that serves the PromptPotter API/webapp and the TermNorm
  backend. Use on the linux / fedora box, the server, "start termnorm", "termnorm isn't reachable",
  restarting the app, the box's .env, what runs in production, or a local change that must reach
  the deployed instance. Reading the box is free; pulling, starting, restarting or editing asks.
compatibility: OpenSSH client with a `potter-box` Host alias in `~/.ssh/config`; a Wayland desktop session for TermNorm's log window.
---

# potter-box

`ssh potter-box` — hostname, user, key and Tailscale address live in `~/.ssh/config`, never in the repo.
Verify with `ssh -o BatchMode=yes potter-box "echo OK; hostname"`.

**Reading the box is free; changing it asks** — anything that pulls, starts, restarts or edits, in either
autonomy mode. `sudo` needs a password: hand privileged commands (`systemctl restart|stop|start`, anything
under `/etc`) to the operator. Unaided reads: `systemctl status|show <unit>`, `journalctl` for your own
units, `ss -tlnp`.

## The app service

`promptpotter.service` runs the FastAPI app and the built webapp. **Its environment is the checkout's
`<install-dir>/.env`**, which the app, the admin bot and every CLI read themselves
(`config/paths.py::env_file_path`); no unit loads it (`0600`, the login user's — back it up before an edit).
The admin bot's process also loads `/etc/promptpotter-admin-bot.env` (`BOT_ENV_FILE`), over it. Read names
or a value's hash, never a value. An edit lands only when the operator restarts the service.

**Before calling a deployed behaviour broken, check the code the box runs** (`readlink "$INSTALL_DIR/current"`:
the release tree the unit runs; the checkout beside it is the object store, never reset). **`update.sh`
builds the target's release beside the live one and switches `current` at the stop**: a refusal changes nothing.

**A verb on the box runs through `deploy-linux/verb.sh`** (as the unit runs: its data root, env file and box key;
`sudo`, so the operator's). A bare `venv/bin/python -m promptpotter` from a login shell reads a data root the service
never uses; unaided, read `<data root>/jobs/box.jsonl` and a cycle's `readout.log` instead.

**Live moves only at a release** (`/potter-release` step 4: the release branch, then its tag). Daily work deploys to the
**preview**, a second instance that tracks `release/next`:
- unit `promptpotter-preview`, serving `127.0.0.1:8002` at `https://preview.promptpotter.com`;
- its own checkout, `.env` and data root `/var/lib/promptpotter-preview`;
- only the host signs in (`MAX_ACCOUNTS=0`), on live's provider key, with run slots of its own (`MACHINE_RUN_CAPACITY` in
  its `.env`: the README sets 1; the operator may raise it to test, so check it before expecting a launch to queue).

How a preview is set up and what it must never share: [`deploy-linux/README.md`](../../../deploy-linux/README.md)
§ A preview beside live.

```bash
ssh -t potter-box '~/potter/preview/prompt-potter-optimizer/current/deploy-linux/update.sh'    # preview: release/next's tip
ssh -t potter-box '~/potter/prompt-potter-optimizer/current/deploy-linux/update.sh v0.8.17'    # live: a release branch or tag, never a bare update.sh
```

## TermNorm is `termnorm.service`; its log stays in a window on the box's own display

TermNorm runs as `termnorm.service` on `127.0.0.1:8000`, started at boot and restarted on a crash; nothing off
the box reaches it (the firewall holds no `8000`). Its live log is a window on the box's display, opened at every
login, so whoever is at the box sees it run; it outlives a restart of the unit, and closing it stops nothing.

```bash
ssh potter-box 'bash -s' < .claude/skills/potter-box/open-termnorm.sh   # the log window back where none is open; reports unit and commit
ssh -t potter-box sudo systemctl restart termnorm                         # the operator's: a restart, a new checkout taking effect
```

- **Never the launcher** (`start-server-py-LLMs.sh`): it binds `0.0.0.0:8000` and does not come back after a reboot.
- **A live deploy carries TermNorm** (`BACKEND_DIR` / `BACKEND_SERVICE` in live's `deploy.config`): `update.sh`
  mirrors its checkout to its tracked tip, reinstalls its requirements and restarts the unit; the preview never
  touches it. Between deploys, new TermNorm code is a pull of the checkout, then the restart.
- **The unit runs off a `bin_t` label on `backend-api/.venv/bin`** (as `release-tree.sh` labels the app's venv): a
  venv rebuilt by hand needs `sudo restorecon -RF` on it, or the unit crash-loops on 203/EXEC.
- **401 is the gate working**, `/health` included: send `Authorization: Bearer $TERMNORM_TOKEN` from the backend's `.env`.

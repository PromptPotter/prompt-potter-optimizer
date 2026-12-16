#!/usr/bin/env bash
# Installs uvicorn as a systemd service that auto-starts on boot.
# Idempotent: re-running just refreshes the unit and restarts.
set -euo pipefail

# --- config + knobs -----------------------------------------------------
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ -f "$HERE/deploy.config" ]] && source "$HERE/deploy.config"
source "$HERE/health.sh"
source "$HERE/hardening.sh"
source "$HERE/brand-env.sh"
source "$HERE/uv.sh"
source "$HERE/verb.sh"
source "$HERE/release-tree.sh"
APP_NAME="${APP_NAME:-myapp}"
SERVICE_NAME="${SERVICE_NAME:-$APP_NAME}"
APP_MODULE="${APP_MODULE:-myapp.main:app}"
INSTALL_DIR="${INSTALL_DIR:-$HOME/$APP_NAME/your-repo}"
RUN_USER="${RUN_USER:-$USER}"
BIND_HOST="${BIND_HOST:-127.0.0.1}"
BIND_PORT="${BIND_PORT:-8001}"
HEALTH_PATH="${HEALTH_PATH:-/api/v1/health}"
# Optional cgroup memory ceiling (e.g. "2G"). Empty = no limit. A bound turns the
# pp-self memory-starvation failure into a clean cgroup OOM instead of a silent OS kill.
MEMORY_MAX="${MEMORY_MAX:-}"
# The ONE env file, the checkout's, which the unit names (`PROMPTPOTTER_ENV_FILE`, `config/paths.py::env_file_path`)
# and the app reads itself, as $RUN_USER, as does every CLI the login user runs. No unit loads it, so systemd
# (as root, and under SELinux denied a file under $HOME) never reads it, and no second copy can drift.
ENV_FILE="$INSTALL_DIR/.env"
# The ONE directory the service may write, REQUIRED: the checkout and every release are read-only to the
# unit, and the data root (`PROMPTPOTTER_HOME`) and the working directory are it. `PROMPTPOTTER_HOME` IS
# the data root (`config/paths.py::user_data_root` returns it verbatim), so the tree that lived at
# `$INSTALL_DIR/.promptpotter/` moves to `$DATA_DIR` ITSELF, its CONTENTS: nesting it one level deeper
# (`$DATA_DIR/.promptpotter/`) starts an empty workspace that looks exactly like a healthy first boot:
#     sudo systemctl stop $SERVICE_NAME
#     sudo mkdir -p /var/lib/$APP_NAME && sudo chown $RUN_USER: /var/lib/$APP_NAME
#     mv $INSTALL_DIR/.promptpotter/* $INSTALL_DIR/.promptpotter/.[!.]* /var/lib/$APP_NAME/
#     mv $INSTALL_DIR/logs /var/lib/$APP_NAME/   # the run readout is CWD-relative
#     # then set DATA_DIR=/var/lib/<app> in deploy.config and re-run this script
DATA_DIR="${DATA_DIR:-}"
# The box key every account's held provider keys are sealed under (`identity/sealing.py`): off the
# data root, which a backup carries, and handed to the unit as its systemd credential.
BOX_KEY="${BOX_KEY:-/etc/$SERVICE_NAME/box.key}"
# ------------------------------------------------------------------------

ok()   { printf '  \033[1;32m✓\033[0m %s\n' "$*"; }
say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!! \033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31mxx \033[0m %s\n' "$*" >&2; exit 1; }

[[ -f "$ENV_FILE" ]] || die "no env file at $ENV_FILE — run bootstrap.sh first"
[[ -n "$DATA_DIR" ]] || die "DATA_DIR unset — the release layout needs a data root outside $INSTALL_DIR: set DATA_DIR in deploy.config (see the note at the top of this script)"

[[ -d "$DATA_DIR" ]] || die "DATA_DIR=$DATA_DIR does not exist — create it and move .promptpotter/ + logs/ into it first (see the DATA_DIR note in this script)"
case "$DATA_DIR" in
    # A DATA_DIR inside the checkout would re-grant write access to the code it exists to
    # protect, and would do it silently — the unit would look hardened and not be.
    "$INSTALL_DIR"|"$INSTALL_DIR"/*) die "DATA_DIR=$DATA_DIR is inside INSTALL_DIR=$INSTALL_DIR — it must be outside, or the service can still rewrite its own code and .env" ;;
esac
# `projects/` is the marker, because DATA_DIR *is* the data root — a `.promptpotter/` found
# under it means the contents were moved one level too deep, which is the move's one
# silent failure: the service comes up healthy on an empty workspace and the campaign list
# is simply blank.
if [[ -d "$DATA_DIR/.promptpotter" ]]; then
    die "$DATA_DIR/.promptpotter exists — the tree was moved one level too deep. PROMPTPOTTER_HOME *is* the data root, so move its CONTENTS up: mv $DATA_DIR/.promptpotter/* $DATA_DIR/.promptpotter/.[!.]* $DATA_DIR/"
fi
[[ -d "$DATA_DIR/projects" ]] || warn "no projects/ under $DATA_DIR — the service will start on an EMPTY workspace. If this box has campaigns, stop here and move the CONTENTS of $INSTALL_DIR/.promptpotter into $DATA_DIR first."
say "hardened write surface: $DATA_DIR (checkout, releases and .env read-only to the service)"

# Made only where no account holds a sealed key: a lost key is restored from its backup, never made
# anew, or every account's keys stay sealed under the lost one.
if ! sudo test -f "$BOX_KEY"; then
    grep -qs '"tag"' "$DATA_DIR"/projects/*/api_keys.json \
        && die "no box key at $BOX_KEY while accounts hold keys sealed under one — restore it from its backup"
    say "making the box key at $BOX_KEY — back it up apart from the data root"
    sudo install -d -m 700 "$(dirname "$BOX_KEY")"
    sudo sh -c "umask 077 && head -c 32 /dev/urandom > '$BOX_KEY'"
fi

# --- the release tree: built beside the live code, switched in whole ------
# SELinux (Fedora/RHEL enforcing): a venv under $HOME is user_home_t and a confined service cannot exec it
# (203/EXEC, a silent crash-loop). Persist bin_t on every release's venv/bin; each build applies it. A no-op
# where SELinux is off/absent.
if command -v getenforce >/dev/null 2>&1 && [[ "$(getenforce)" == "Enforcing" ]]; then
    command -v semanage >/dev/null 2>&1 || sudo dnf install -y policycoreutils-python-utils
    sudo semanage fcontext -a -t bin_t "$RELEASES_DIR/[^/]+/venv/bin(/.*)?" 2>/dev/null \
        || sudo semanage fcontext -m -t bin_t "$RELEASES_DIR/[^/]+/venv/bin(/.*)?"
fi
# A box without `current` is the migration: its first release is the code the checkout holds TODAY (the
# first release changes the layout and nothing else; update.sh lands a target under the deploy lock).
# The old unit keeps serving until the one restart below, and a failed build leaves it untouched.
if [[ ! -e "$CURRENT" ]]; then
    first="$(git -C "$INSTALL_DIR" rev-parse HEAD)"
    say "no release yet: building the checkout's $first beside the running code"
    release="$(release_dir_for "$first")"
    build_release "$first" "$release" || die "the first release did not build — the unit is untouched"
    "$release/venv/bin/python" -m promptpotter --help >/dev/null && "$release/venv/bin/python" -c "import uvicorn" \
        || { rm -rf "$release"; die "the first release does not run — the unit is untouched"; }
    switch_current "$release"
fi

UNIT_FILE=/etc/systemd/system/$SERVICE_NAME.service
say "writing $UNIT_FILE (user=$RUN_USER, bind=$BIND_HOST:$BIND_PORT)"

[[ ! -f "$UNIT_FILE" ]] || sudo cp -p "$UNIT_FILE" "$UNIT_FILE.prev"
sudo tee "$UNIT_FILE" >/dev/null <<EOF
[Unit]
Description=$APP_NAME (FastAPI + static webapp)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$RUN_USER
WorkingDirectory=$DATA_DIR
Environment=PROMPTPOTTER_HOME=$DATA_DIR
Environment=PROMPTPOTTER_ENV_FILE=$ENV_FILE
# Root-owned at its source; systemd hands the service its own read-only copy under %d.
LoadCredential=box.key:$BOX_KEY
Environment=BOX_KEY_FILE=%d/box.key
# A benchmark's first fetch caches under HF_HOME; ProtectHome=read-only shuts ~/.cache.
Environment=HF_HOME=$DATA_DIR/.cache/huggingface
ExecStart=$CURRENT/venv/bin/python -m uvicorn $APP_MODULE \\
    --host $BIND_HOST --port $BIND_PORT --workers 1 --proxy-headers \\
    --forwarded-allow-ips=127.0.0.1
Restart=on-failure
RestartSec=3s
# A run is its job's own process (application/worker.py::work), so a restart of the API signals the API
# alone: a paid run in flight finishes and is judged by its own lock when the API returns.
KillMode=process
$(unit_hardening "$DATA_DIR")
${MEMORY_MAX:+MemoryMax=$MEMORY_MAX}
# If the service fails to start after tightening, the usual first suspects are
# ProtectSystem=strict (add the offending write path to ReadWritePaths) or the
# SystemCallFilter (check: journalctl -u $SERVICE_NAME -e | grep -i 'signal\|syscall').

[Install]
WantedBy=multi-user.target
EOF

say "reloading systemd, enabling + starting $SERVICE_NAME.service"
sudo systemctl daemon-reload
sudo systemctl enable "$SERVICE_NAME.service"
sudo systemctl restart "$SERVICE_NAME.service"

# A drop-in outranks the unit written above, so re-running this script cannot undo one. Ask systemd
# whether it loads an env file at all: one in force is a second source, over $ENV_FILE's keys.
IN_FORCE="$(systemctl show "$SERVICE_NAME" -p EnvironmentFiles --value)"
[[ -z "$IN_FORCE" ]] || warn "systemd loads '$IN_FORCE' over $ENV_FILE — a drop-in under /etc/systemd/system/$SERVICE_NAME.service.d/ is a second env source. Move its keys into $ENV_FILE and delete the drop-in."

if wait_healthy "http://$BIND_HOST:$BIND_PORT$HEALTH_PATH"; then
    say "service is up: http://$BIND_HOST:$BIND_PORT$HEALTH_PATH"
else
    die "service started but health check failed — see: journalctl -u $SERVICE_NAME -e
   back to the previous unit: sudo cp $UNIT_FILE.prev $UNIT_FILE && sudo systemctl daemon-reload && sudo systemctl restart $SERVICE_NAME"
fi

printf '\n\033[1;32muvicorn service installed.\033[0m\n\n'
cat <<EOF
useful commands:
  systemctl status $SERVICE_NAME        # is it running?
  journalctl -u $SERVICE_NAME -f        # live logs
  $CURRENT/deploy-linux/update.sh <tag>  # a deploy: builds beside, switches at the stop

next step:
  ./install-tunnel.sh
EOF

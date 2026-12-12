#!/usr/bin/env bash
# update.sh — the only command you run after a change. Idempotent: pulls latest,
# refreshes deps, rebuilds the webapp, and restarts the app (+ its backend, if
# configured). Force-matches origin, so it never stalls on a diverged box —
# tracked files mirror the remote; .env / runtime data are gitignored and survive.
#
#   ./update.sh                    # the tracked branch's tip
#   ./update.sh v0.8.17            # a tag, branch or commit on origin — a release deploy names its tag
#   ./update.sh v0.8.17 --reset    # and drop ALL run data: every campaign, cycle and draft of every
#                                  # account, and every file no data-root row names
#
# Exits 0 landed and healthy; 1 not landed (the old code runs again) or a service down after a
# landing; 3 stuck — a roll-back that failed, or a landing that may have written part of the data
# root — with the commit the checkout is really on printed.
set -euo pipefail
REF=""
RESET=""
for arg in "$@"; do
  if [[ "$arg" == --reset ]]; then RESET=1; else REF="$arg"; fi
done

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# deploy.config, the unit's names, checkout, data root and box key, and `as_unit`: every verb's door.
source "$HERE/verb.sh"
BOT_SERVICE_NAME="${BOT_SERVICE_NAME:-$SERVICE_NAME-admin-bot}"
WEBAPP_DIR="${WEBAPP_DIR:-webapp}"
BIND_PORT="${BIND_PORT:-8001}"
HEALTH_PATH="${HEALTH_PATH:-/api/v1/health}"
BACKEND_DIR="${BACKEND_DIR:-}"
BACKEND_SERVICE="${BACKEND_SERVICE:-}"
BACKEND_PORT="${BACKEND_PORT:-8000}"
# The ONE env file, which the app and every verb read themselves (install-service.sh).
ENV_FILE="$INSTALL_DIR/.env"

# set_env_kv + the brand fan-out, shared with bootstrap.sh.
source "$HERE/brand-env.sh"
# wait_healthy — shared with every other script that starts something.
source "$HERE/health.sh"
source "$HERE/uv.sh"

say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
ok()   { printf '  \033[1;32m✓\033[0m %s\n' "$*"; }
bad()  { printf '  \033[1;31m✗\033[0m %s\n' "$*"; }
# The commit $2 names on origin after the fetch; a branch or tag name is origin's copy, never the box's.
resolve_ref() {
  if [[ -z "$2" ]]; then git -C "$1" rev-parse --verify --quiet '@{u}^{commit}'; return; fi
  git -C "$1" rev-parse --verify --quiet "refs/remotes/origin/$2^{commit}" \
    || git -C "$1" rev-parse --verify --quiet "refs/tags/$2^{commit}" \
    || git -C "$1" rev-parse --verify --quiet "$2^{commit}"
}
# Fetch and print the ONE commit of origin $2 names: a deploy that cannot name its commit cannot be checked.
# `--force` takes a tag origin moved; without it git keeps the box's copy and the deploy lands that.
fetch_target() {
  git -C "$1" fetch --quiet --tags --force origin || { bad "the fetch from origin failed" >&2; exit 1; }
  resolve_ref "$1" "$2" || { bad "'$2' names nothing on origin — a tag, a branch or a commit" >&2; exit 1; }
}
# Mirror commit $2 and say which.
checkout() {
  git -C "$1" reset --hard --quiet "$2"
  ok "$(basename "$1") at $(git -C "$1" describe --tags --always) ($(git -C "$1" rev-parse --short HEAD))"
}
has_bot() { systemctl cat "$BOT_SERVICE_NAME.service" >/dev/null 2>&1; }
# The admin bot is a SEPARATE unit running the SAME checkout, so a sync that touched its code leaves
# it on the old one until something restarts it. Silent, because a bot still answering /blocked
# looks healthy. Skipped where it was never installed.
start_services() {
  # The deploy lock drops first: the API it starts admits launches at once.
  if [[ -n "${DEPLOY_LOCK_FD:-}" ]]; then exec {DEPLOY_LOCK_FD}>&-; unset DEPLOY_LOCK_FD; fi
  sudo systemctl restart "$SERVICE_NAME" || return 1
  if has_bot; then sudo systemctl restart "$BOT_SERVICE_NAME" || return 1; fi
}
# The running code's `deploy-wait` on the target key file $1: on `clear <lock>` sets deploy_lock, else not landed.
deploy_wait() {
  local out
  if ! out="$(printf '%s' "$1" | as_unit deploy-wait)"; then
    printf '%s\n' "$out"
    bad "landing check crashed — nothing changed"
    exit 1
  fi
  if [[ "$out" != "clear "* ]]; then
    printf '%s\n' "$out"
    bad "not landed: a live run holds spend and this landing moves the data's shapes — nothing changed; re-run once it pauses or ends"
    exit 1
  fi
  deploy_lock="${out#clear }"
}
build_webapp() {
  if [[ -f "$ENV_FILE" ]]; then brand_write_env "$ENV_FILE" || return 1; fi
  brand_export_webapp || return 1
  if [[ -d "$INSTALL_DIR/$WEBAPP_DIR" ]]; then
    ( cd "$INSTALL_DIR/$WEBAPP_DIR" && npm ci --silent && npm run build ) || return 1
  fi
}

# --- preflight: refuse the placeholder fallback -----------------------------
# Without deploy.config, INSTALL_DIR defaults to a generic placeholder that
# doesn't exist — fail with the fix instead of a cryptic `git -C` error.
if [[ ! -f "$HERE/deploy.config" ]]; then
  bad "no deploy.config — create it first:"
  echo "    cp $HERE/deploy.config.example $HERE/deploy.config && \$EDITOR $HERE/deploy.config"
  exit 1
fi
[[ -d "$INSTALL_DIR" ]] || { bad "INSTALL_DIR not found: $INSTALL_DIR — fix INSTALL_DIR in $HERE/deploy.config"; exit 1; }
# What a verb under the unit needs, which only `install-service.sh` makes: the box key the unit hands
# as its credential, and no env file systemd loads over $ENV_FILE.
provisioned() {
  local in_force
  sudo test -f "$BOX_KEY" || { bad "no box key at $BOX_KEY"; return 1; }
  grep -q '^LoadCredential=box\.key:' <<< "$(systemctl cat "$SERVICE_NAME.service" 2>/dev/null)" \
    || { bad "the $SERVICE_NAME unit hands no box key"; return 1; }
  in_force="$(systemctl show "$SERVICE_NAME" -p EnvironmentFiles --value)"
  [[ -z "$in_force" ]] || { bad "systemd loads '$in_force' over $ENV_FILE"; return 1; }
}
if [[ -z "${UPDATE_REEXECED:-}" ]] && ! provisioned; then
  bad "not landed: run ./install-service.sh first (README § Updating later) — nothing changed"
  exit 1
fi

# --- app: sync → deps → webapp → restart ------------------------------------
say "app: $INSTALL_DIR"
# Every script this one runs from: a checkout that changes any of them re-execs, so the landed code's
# door (`verb.sh::as_unit`) and checks run its landing, never the copies read before the checkout.
self_sha() { cat "$HERE"/{update,verb,hardening,health,uv,brand-env}.sh 2>/dev/null | sha256sum | cut -d' ' -f1; }
self_before="$(self_sha)"
# The re-exec'd copy below runs on a checkout this block already landed.
if [[ -z "${UPDATE_REEXECED:-}" ]]; then
  target="$(fetch_target "$INSTALL_DIR" "$REF")"
  # A run is its own process and outlives the restart (`KillMode=process`), so the landed code would
  # read the ledger shapes an older producer still writes: the RUNNING code says, off the target's key.
  target_key="$(git -C "$INSTALL_DIR" show "$target:promptpotter/infrastructure/landing_key.json" 2>/dev/null)" \
    || { bad "not landed: $target ships no promptpotter/infrastructure/landing_key.json — nothing changed"; exit 1; }
  # 1. Whether a live run holds spend on another key; `clear` names the deploy lock.
  deploy_wait "$target_key"
  # 2. The deploy lock, held to the restart: the kernel drops it with its last holder.
  exec 9>>"$deploy_lock"
  command -v flock >/dev/null || { bad "not landed: no flock(1) on this box (util-linux) — nothing changed"; exit 1; }
  flock -w 5 9 || { bad "not landed: another deploy holds $deploy_lock — nothing changed"; exit 1; }
  DEPLOY_LOCK_FD=9
  # 3. Asked again under the lock, the answer binds: no machine launch is admitted while it is held.
  deploy_wait "$target_key"
  # 4. Every child inherits the lock on purpose: a killed deploy is in flight until its last child ends.
  checkout "$INSTALL_DIR" "$target"
  # The checkout can replace THIS script, and bash keeps reading the descriptor it already opened —
  # so the rest of the run would be the old copy. Re-exec the new copy once, guarded against a loop.
  if [[ -n "$self_before" && "$(self_sha)" != "$self_before" ]]; then
    ok "the deploy scripts changed in this checkout — re-running the new copy"
    # The new copy inherits the lock and its descriptor's number.
    export UPDATE_REEXECED=1 DEPLOY_LOCK_FD
    exec bash "$HERE/update.sh" "$@"
  fi
fi
# Install the exact pinned graph from uv.lock — same source of truth as CI. Two syncs: the first
# `--inexact`, removing nothing, only so the synced code can run; the second exact, once the datasets
# this box offers (DATASET_OFFER) have named the extras their fetch needs.
ensure_uv
( cd "$INSTALL_DIR" && "$UV" sync --frozen --inexact --extra all )
# A box that can go neither back nor on: it is wherever this says, its services stopped.
stuck() {
  bad "stuck: $1"
  bad "checkout at $(git -C "$INSTALL_DIR" rev-parse HEAD 2>/dev/null || echo 'no readable HEAD'); services stopped"
  exit 3
}
# Puts back the commit the checkout left in ORIG_HEAD and starts it. Called after `||`, where
# `set -e` is off for the whole body, so every step is checked here. Never once `land-data` may have
# written: the old code would run on what the landing code wrote.
roll_back() {
  [[ -z "${DATA_TOUCHED:-}" ]] || stuck "$1, after the data root was written"
  bad "not landed: $1"
  local from
  from="$(git -C "$INSTALL_DIR" rev-parse --verify ORIG_HEAD)" || stuck "ORIG_HEAD names no commit"
  git -C "$INSTALL_DIR" reset --hard --quiet "$from" || stuck "the checkout of $from failed"
  ( cd "$INSTALL_DIR" && "$UV" sync --frozen --inexact --extra all ) || stuck "the sync of $from failed"
  if [[ -n "${WEBAPP_TOUCHED:-}" ]]; then build_webapp || stuck "the webapp build of $from failed"; fi
  start_services || stuck "the services on $from did not start"
  ok "back on $(git -C "$INSTALL_DIR" describe --tags --always)"
  exit 1
}
# The landed code's own needs, which the copy run before the checkout could not know.
if [[ -n "${UPDATE_REEXECED:-}" ]] && ! provisioned; then
  roll_back "this code needs its own unit: run its install-service.sh first (README § Updating later)"
fi
# The landed code says, writing nothing, whether it can land the data root: every file
# proven to load. A refusal puts the old code back before the build.
if ! dry_out="$(as_unit land-data --dry-run ${RESET:+--reset})"; then
  printf '%s\n' "$dry_out"
  roll_back "the data root does not land under this code"
fi
printf '%s\n' "$dry_out"
# DATASET_OFFER is read from the env file, as the unit reads it. The verb refuses a name naming no dataset,
# before the exact sync drops what that name's extras were.
offer_out="$(as_unit offer-extras)" || roll_back "DATASET_OFFER names what this code cannot offer"
offer_extras=()
for extra in $offer_out; do offer_extras+=(--extra "$extra"); done
( cd "$INSTALL_DIR" && "$UV" sync --frozen --extra all "${offer_extras[@]}" ) || roll_back "the exact sync failed"
ok "synced; offered datasets' extras: ${offer_extras[*]:-none}"
# A dep rebuild relabels new .venv files user_home_t; re-apply the persisted
# bin_t rule (set by install-service.sh) so systemd can still exec them under
# SELinux enforcing — otherwise the service silently 203/EXEC crash-loops.
if command -v getenforce >/dev/null 2>&1 && [[ "$(getenforce)" == "Enforcing" ]]; then
  sudo restorecon -RF "$INSTALL_DIR/.venv/bin" || roll_back "restorecon failed"
fi
# Brand rides every update: a sync overwrites tracked files, and the webapp bakes
# VITE_* in at build time — so skipping this would silently repaint the
# install upstream at the next deploy.
WEBAPP_TOUCHED=1
build_webapp || roll_back "the webapp build failed"
# The data root lands last of all, with nothing writing it: a run is its own process and stays up,
# and `--reset` refuses while one is live. It plans again and writes only what it proved; exit 3 is
# that refusal, with nothing written (`presentation/cli/commands/writes.py::REFUSED`), exit 4 one past its steps.
sudo systemctl stop "$SERVICE_NAME"
if has_bot; then sudo systemctl stop "$BOT_SERVICE_NAME"; fi
land_rc=0
land_out="$(as_unit land-data ${RESET:+--reset})" || land_rc=$?
printf '%s\n' "$land_out"
(( land_rc != 3 )) || roll_back "the data root no longer lands; nothing was written"
DATA_TOUCHED=1
(( land_rc == 0 )) || stuck "land-data exited $land_rc (4: refused past its steps, 1: crashed) and may have written part of its landing"
start_services || bad "the services did not start on the landed code"

# --- backend (optional): sync → deps → restart ------------------------------
if [[ -n "$BACKEND_DIR" ]]; then
  say "backend: $BACKEND_DIR"
  # REF names a commit of THIS repo; the backend rides its own tracked tip.
  checkout "$BACKEND_DIR" "$(fetch_target "$BACKEND_DIR" "")"
  [[ -x "$BACKEND_DIR/.venv/bin/pip" ]] && "$BACKEND_DIR/.venv/bin/pip" install -q -r "$BACKEND_DIR/requirements.txt"
  [[ -n "$BACKEND_SERVICE" ]] && sudo systemctl restart "$BACKEND_SERVICE"
fi

# --- health -----------------------------------------------------------------
# These decide the EXIT CODE, and they are the only things that do. `bad` only prints, so
# until this counter existed the script ended 0 while announcing `✗ app down` — a deploy that left
# the service dead reported success to whoever ran it and to anything reading `$?`.
say "health"
down=0
if wait_healthy "http://127.0.0.1:$BIND_PORT$HEALTH_PATH"; then ok "app up ($BIND_PORT)"; else bad "app down — journalctl -u $SERVICE_NAME -e"; down=1; fi
# The bot has no port to probe — outbound-only is the charter — so `is-active` IS its health.
if systemctl cat "$BOT_SERVICE_NAME.service" >/dev/null 2>&1; then
  if systemctl is-active --quiet "$BOT_SERVICE_NAME"; then ok "admin bot up"; else bad "admin bot down — journalctl -u $BOT_SERVICE_NAME -e"; down=1; fi
fi
# Everything the box answers for that /health cannot see (a backend, a sign-in provider's view of
# oidc.json): the verb exits 1 on a broken one, and records and tells it as the bot would.
health_out="$(as_unit health)" || down=1
while read -r state row; do
  if [[ "$state" == held ]]; then ok "$row"; elif [[ -n "$state" ]]; then bad "$row"; fi
done <<< "$health_out"
if [[ -n "$BACKEND_DIR" ]]; then
  if wait_healthy "http://127.0.0.1:$BACKEND_PORT/status"; then ok "backend up ($BACKEND_PORT)"; else bad "backend down — journalctl -u ${BACKEND_SERVICE:-?} -e"; down=1; fi
fi
exit "$down"

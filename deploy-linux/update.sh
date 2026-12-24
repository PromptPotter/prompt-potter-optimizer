#!/usr/bin/env bash
# update.sh — the only command you run after a change, as `$INSTALL_DIR/current/deploy-linux/update.sh`:
# the RUNNING release's copy. Idempotent: builds the target's release tree BESIDE the live one (its venv,
# its webapp, its wheel), copies the data root aside and lands it with the services stopped, switches
# `current` in one rename, and starts the app (+ its backend, if configured). The checkout is never reset and
# the running server's tree never moves: a refusal anywhere before the stop changes nothing.
#
#   update.sh                    # the tracked branch's tip
#   update.sh v0.8.17            # a tag, branch or commit on origin — a release deploy names its tag
#   update.sh v0.8.17 --reset    # and drop ALL run data: every campaign, cycle and draft of every
#                                # account, the queue and today's launch counts, and move each file no
#                                # data-root row names into `<data root>.unnamed/`
#
# With or without --reset, a landing drops each cached reply and banked answer the new code cannot read (paid
# for, and bought again when next needed): `land-data --dry-run` counts them, with their dollars, first.
# Accounts, terms, API keys, tokens, grants, coupons, bills, uploads and own datasets stay, byte for byte; a
# dataset the new code cannot read stays too, and starts nothing until it is edited.
#
# Two roles, one file. The ENTRY (this copy) fetches, takes the target's own scripts out of the object
# store into the new release dir, and hands off to them, so the landed code's script runs the rest by
# construction. The HANDED copy builds, then holds the deploy lock for the landing alone.
#
# Exits 0 landed and healthy; 1 not landed (the old code runs, nothing changed) or a service down after a
# landing; 3 stuck — a landing that may have written part of the data root, services stopped, with the
# way back printed.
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
source "$HERE/release-tree.sh"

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
# The backend is ANOTHER repo's checkout, mirrored to its tracked tip (never this repo's tree).
mirror_backend() {
  git -C "$1" reset --hard --quiet "$2"
  ok "$(basename "$1") at $(git -C "$1" describe --tags --always) ($(git -C "$1" rev-parse --short HEAD))"
}
has_bot() { systemctl cat "$BOT_SERVICE_NAME.service" >/dev/null 2>&1; }
# The admin bot is a SEPARATE unit running the SAME release, so a switch leaves it on the old code until
# something restarts it. Silent, because a bot still answering /blocked looks healthy. Skipped where it
# was never installed.
start_services() {
  # The deploy lock drops first: the API it starts admits launches at once.
  if [[ -n "${DEPLOY_LOCK_FD:-}" ]]; then exec {DEPLOY_LOCK_FD}>&-; unset DEPLOY_LOCK_FD; fi
  sudo systemctl restart "$SERVICE_NAME" || return 1
  if has_bot; then sudo systemctl restart "$BOT_SERVICE_NAME" || return 1; fi
}
# The running code's word before the landing, on the target key file $1: on a yes sets deploy_lock (empty
# where the running code holds none), else not landed. Which question it answers is its own verb table's.
deploy_wait() {
  local out
  if [[ -z "${ASKED_VERB:-}" ]]; then
    out="$(as_unit --help)" || { printf '%s\n' "$out"; bad "the running release did not list its verbs — nothing changed"; exit 1; }
    if grep -qE '[{,]deploy-wait[,}]' <<< "$out"; then ASKED_VERB=deploy-wait
    elif grep -qE '[{,]close-admission[,}]' <<< "$out"; then ASKED_VERB=close-admission
    else bad "not landed: the running release answers neither deploy-wait nor close-admission — nothing changed"; exit 1
    fi
  fi
  if [[ "$ASKED_VERB" == close-admission ]]; then close_admission; return; fi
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
# A running 0.9.1 predates the deploy lock and asks in its own words: `close-admission` on $target admits only
# processes running it (its `jobs/.landing`) and answers `closed`, or `held` per live run on other code. The
# word `.landing` held before is put back on any exit that lands nothing (`reopen_admission`, the EXIT trap).
close_admission() {
  local out
  [[ -n "${ADMITTED+set}" ]] || ADMITTED="$(cat "$DATA_DIR/jobs/.landing" 2>/dev/null || true)"
  if ! out="$(as_unit close-admission "$target")"; then
    printf '%s\n' "$out"
    bad "landing check crashed — nothing changed"
    exit 1
  fi
  if [[ "$out" != closed* ]]; then
    printf '%s\n' "$out"
    bad "not landed: a live run is on other code — nothing changed; re-run once it pauses or ends"
    exit 1
  fi
  deploy_lock=""
}
reopen_admission() {
  [[ -n "${ADMITTED+set}" ]] || return 0
  as_unit close-admission "$ADMITTED" >/dev/null || bad "admission stays closed: run verb.sh close-admission '$ADMITTED'"
}
# No landing rolls back, so the data root's copy from before it is the way back: beside the root, on its volume.
# It stands as `.landing` until `current` has switched, then replaces the one the update before left.
COPY="$DATA_ROOT.before-update"
# Taken with the services stopped. One that stands as `.landing` already is from before a landing that never
# finished: the root may hold part of that landing, so the copy is kept and none is taken.
copy_root() {
  local said faults rc=0
  if sudo test -d "$COPY.landing"; then
    ok "the copy from before the unfinished landing is kept: $COPY.landing"
    return
  fi
  sudo rm -rf "$COPY.new"
  # A run in flight on this landing key goes on writing: a temporary of its gone since `cp` listed it is no fault.
  said="$(sudo env LC_ALL=C cp -a --reflink=auto "$DATA_ROOT/." "$COPY.new" 2>&1)" || rc=$?
  faults="$(grep -vE '^cp: cannot (stat|open|access) .*: No such file or directory$' <<< "$said" || true)"
  if (( rc != 0 )) && [[ $rc != 1 || -z "$said" || -n "$faults" ]] \
    || ! sudo sync -f "$COPY.new" || ! sudo mv -T "$COPY.new" "$COPY.landing"; then
    printf '%s\n' "$said"
    sudo rm -rf "$COPY.new"
    return 1
  fi
  ok "the data root as it stands is copied to $COPY.landing"
}
# Moves what directory $1 holds into $2 and leaves $1 standing: a data root that is a mount point cannot be renamed.
moved_into() { echo "sudo find $1 -mindepth 1 -maxdepth 1 -exec mv -t $2 {} +"; }
# The way back whole, as one command: what copy $1 holds in the root's place, then release $2, which wrote it.
way_back() {
  local units="$SERVICE_NAME" landed="$DATA_ROOT.landed-$(basename "$release")"
  if has_bot; then units="$SERVICE_NAME $BOT_SERVICE_NAME"; fi
  bad "the way back to $(basename "$2") puts the data root back as it stood before this landing and loses what was"
  bad "written since (what landed stays beside it). With no run in flight:"
  bad "  sudo systemctl stop $units && sudo mkdir -m 700 $landed && $(moved_into "$DATA_ROOT" "$landed") && $(moved_into "$1" "$DATA_ROOT") && sudo rmdir $1 && ln -sfn $2 $INSTALL_DIR/current.new && mv -T $INSTALL_DIR/current.new $CURRENT$(selinux_enforcing && echo " && sudo restorecon $CURRENT") && sudo systemctl start $units"
}
# Every release but `current`'s, $NEW_RELEASE and the newest besides: the one `current` replaced stays, a
# paid run in flight keeps executing from it (`KillMode=process`) and the way back starts it.
prune_releases() {
  local live dir kept=0
  live="$(readlink -f "$CURRENT")"
  while IFS= read -r dir; do
    [[ "$dir" == "$live" || "$dir" == "${NEW_RELEASE:-}" ]] && continue
    if (( kept == 0 )); then kept=1; else rm -rf "$dir"; fi
  done < <(find "$RELEASES_DIR" -mindepth 1 -maxdepth 1 -type d | sort -r)
}

# --- preflight: refuse the placeholder fallback -----------------------------
# Without deploy.config, INSTALL_DIR defaults to a generic placeholder that
# doesn't exist — fail with the fix instead of a cryptic `git -C` error.
if [[ ! -e "$HERE/deploy.config" ]]; then
  bad "no deploy.config — create it first:"
  echo "    cp $HERE/deploy.config.example $HERE/deploy.config && \$EDITOR $HERE/deploy.config"
  exit 1
fi
[[ -d "$INSTALL_DIR" ]] || { bad "INSTALL_DIR not found: $INSTALL_DIR — fix INSTALL_DIR in $HERE/deploy.config"; exit 1; }
# What a verb under the unit needs, which only `install-service.sh` makes: the release layout, the box key
# the unit hands as its credential, and no env file systemd loads over $ENV_FILE.
provisioned() {
  local in_force
  [[ -n "$DATA_DIR" ]] || { bad "DATA_DIR unset: the release layout needs a data root outside $INSTALL_DIR"; return 1; }
  [[ -x "$CURRENT/venv/bin/python" ]] || { bad "no release at $CURRENT"; return 1; }
  sudo test -f "$BOX_KEY" || { bad "no box key at $BOX_KEY"; return 1; }
  grep -q '^LoadCredential=box\.key:' <<< "$(systemctl cat "$SERVICE_NAME.service" 2>/dev/null)" \
    || { bad "the $SERVICE_NAME unit hands no box key"; return 1; }
  grep -q '^ExecStart=.*/current/venv/' <<< "$(systemctl cat "$SERVICE_NAME.service" 2>/dev/null)" \
    || { bad "the $SERVICE_NAME unit does not run $CURRENT"; return 1; }
  in_force="$(systemctl show "$SERVICE_NAME" -p EnvironmentFiles --value)"
  [[ -z "$in_force" ]] || { bad "systemd loads '$in_force' over $ENV_FILE"; return 1; }
}

# --- entry: fetch, take the target's own scripts, hand off ------------------
if [[ -z "${UPDATE_HANDED:-}" ]]; then
  if ! provisioned; then
    bad "not landed: run ./install-service.sh first (README § Updating later) — nothing changed"
    exit 1
  fi
  say "app: $INSTALL_DIR"
  target="$(fetch_target "$INSTALL_DIR" "$REF")"
  release="$(release_dir_for "$target")"
  trap 'rm -rf "$release"' EXIT
  seed_release "$target" "$release" || { bad "not landed: $target carries no deploy-linux/ — nothing changed"; exit 1; }
  trap - EXIT
  export UPDATE_HANDED=1 TARGET="$target" NEW_RELEASE="$release"
  exec bash "$release/deploy-linux/update.sh" "$@"
fi

# --- handed copy: build beside, land under the lock, switch at the stop -----
target="$TARGET"
release="$NEW_RELEASE"
previous="$(readlink -f "$CURRENT")"
# Until the switch the release is a build that never ran: any exit but a stuck landing removes it.
trap 'reopen_admission; rm -rf "$release"' EXIT
# A run is its own process and outlives the restart (`KillMode=process`), so the landed code would
# read the ledger shapes an older producer still writes: the RUNNING code says, off the target's key.
target_key="$(git -C "$INSTALL_DIR" show "$target:promptpotter/infrastructure/landing_key.json" 2>/dev/null)" \
  || { bad "not landed: $target ships no promptpotter/infrastructure/landing_key.json — nothing changed"; exit 1; }
# A copy an unfinished landing left stands for the root only while nothing served that root since.
if sudo test -d "$COPY.landing" && systemctl is-active --quiet "$SERVICE_NAME"; then
  bad "not landed: an earlier landing never finished, and $SERVICE_NAME has run on its data root since — nothing changed"
  way_back "$COPY.landing" "$previous"
  bad "or keep the root as it is: sudo mv -T $COPY.landing $DATA_ROOT.kept-$(basename "$release"), and re-run"
  exit 1
fi
# 1. Whether a live run holds spend on another key, asked before the build (a cheap early refusal).
deploy_wait "$target_key"
# 2. The build: minutes, OUTSIDE the lock, in a scratch dir and the release dir alone.
prune_releases
say "build: $(basename "$release")"
build_release "$target" "$release" || { bad "not landed: the release did not build — nothing changed"; exit 1; }
# 3. The deploy lock for the landing alone, held to the start: the kernel drops it with its last holder.
if [[ -n "$deploy_lock" ]]; then
  command -v flock >/dev/null || { bad "not landed: no flock(1) on this box (util-linux) — nothing changed"; exit 1; }
  exec 9>>"$deploy_lock"
  flock -w 5 9 || { bad "not landed: another deploy holds $deploy_lock — nothing changed"; exit 1; }
  DEPLOY_LOCK_FD=9
fi
# Asked again under the lock, the answer binds: no machine launch is admitted while it is held.
deploy_wait "$target_key"
# 4. The new code says, writing nothing, whether it can land the data root: every file proven to load.
if ! dry_out="$(RELEASE="$release" as_unit land-data --dry-run ${RESET:+--reset})"; then
  printf '%s\n' "$dry_out"
  bad "not landed: the data root does not land under this code — nothing changed"
  exit 1
fi
printf '%s\n' "$dry_out"
# 5. The data root is copied aside, then lands, with no service writing it: a run is its own process and stays
# up, and `--reset` refuses while one is live. It plans again and writes only what it proved; exit 3 is that
# refusal, with nothing written (`presentation/cli/commands/writes.py::REFUSED`).
sudo systemctl stop "$SERVICE_NAME"
if has_bot; then sudo systemctl stop "$BOT_SERVICE_NAME"; fi
kept=""
if sudo test -d "$COPY.landing"; then kept=1; fi
if ! copy_root; then
  bad "not landed: the data root could not be copied to $COPY.new — nothing changed"
  start_services || bad "the services did not start on $previous"
  exit 1
fi
land_rc=0
land_out="$(RELEASE="$release" as_unit land-data ${RESET:+--reset})" || land_rc=$?
printf '%s\n' "$land_out"
if (( land_rc == 3 )) && [[ -z "$kept" ]]; then
  bad "not landed: the data root no longer lands; nothing was written"
  sudo rm -rf "$COPY.landing"
  start_services || bad "the services did not start on $previous"
  exit 1
fi
# Past here an exit leaves the services stopped and the copy as `.landing`, which a re-run keeps.
stuck() {
  trap - EXIT
  bad "stuck: $1; services stopped; the release landing it is $release (current is still $previous)"
  way_back "$COPY.landing" "$previous"
  exit 3
}
if (( land_rc != 0 )); then stuck "land-data exited $land_rc and the data root may hold part of a landing"; fi
# 6. The only `.env` write of a deploy (idempotent, services stopped), then the one rename, then the start.
brand_write_env "$ENV_FILE" || stuck "the brand block refused after the data root landed"
switch_current "$release" || stuck "current did not switch after the data root landed"
trap - EXIT
NEW_RELEASE="$release"
ok "current -> $(basename "$release")"
sudo rm -rf "$COPY" && sudo mv -T "$COPY.landing" "$COPY" || COPY="$COPY.landing"
ok "the data root from before this landing: $COPY"
down=0
start_services || { bad "the services did not start on the landed code"; down=1; }

# --- backend (optional): sync → deps → restart ------------------------------
if [[ -n "$BACKEND_DIR" ]]; then
  say "backend: $BACKEND_DIR"
  # REF names a commit of THIS repo; the backend rides its own tracked tip.
  mirror_backend "$BACKEND_DIR" "$(fetch_target "$BACKEND_DIR" "")"
  [[ -x "$BACKEND_DIR/.venv/bin/pip" ]] && "$BACKEND_DIR/.venv/bin/pip" install -q -r "$BACKEND_DIR/requirements.txt"
  [[ -n "$BACKEND_SERVICE" ]] && sudo systemctl restart "$BACKEND_SERVICE"
fi

# --- health -----------------------------------------------------------------
# These decide the EXIT CODE, and they are the only things that do. `bad` only prints, so
# until this counter existed the script ended 0 while announcing `✗ app down` — a deploy that left
# the service dead reported success to whoever ran it and to anything reading `$?`.
say "health"
if wait_healthy "http://127.0.0.1:$BIND_PORT$HEALTH_PATH"; then ok "app up ($BIND_PORT)"; else bad "app down — journalctl -u $SERVICE_NAME -e"; down=1; fi
# The bot has no port to probe — outbound-only is the charter — so `is-active` IS its health.
if systemctl cat "$BOT_SERVICE_NAME.service" >/dev/null 2>&1; then
  if systemctl is-active --quiet "$BOT_SERVICE_NAME"; then ok "admin bot up"; else bad "admin bot down — journalctl -u $BOT_SERVICE_NAME -e"; down=1; fi
fi
# The backend, before the verb below reads it: one still binding would be told broken, then fine. It
# answers the app's own token, so up means the app gets in, not only that something listens.
if [[ -n "$BACKEND_DIR" ]]; then
  if wait_healthy "http://127.0.0.1:$BACKEND_PORT/status" 30 "Authorization: Bearer $(read_env_kv "$ENV_FILE" TERMNORM_TOKEN)"; then
    ok "backend up ($BACKEND_PORT), the app's token admitted"
  else
    bad "backend down or refusing the app's token — journalctl -u ${BACKEND_SERVICE:-?} -e"; down=1
  fi
fi
# Everything the box answers for that /health cannot see (a backend, a sign-in provider's view of
# oidc.json): the verb exits 1 on a broken one, and records and tells it as the bot would.
health_out="$(as_unit health)" || down=1
while read -r state row; do
  if [[ "$state" == held ]]; then ok "$row"; elif [[ -n "$state" ]]; then bad "$row"; fi
done <<< "$health_out"
if (( down == 0 )); then
  prune_releases
else
  way_back "$COPY" "$previous"
fi
exit "$down"

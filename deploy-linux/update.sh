#!/usr/bin/env bash
# update.sh — the only command you run after a change, as `$INSTALL_DIR/current/deploy-linux/update.sh`:
# the RUNNING release's copy. Idempotent: builds the target's release tree BESIDE the live one (its venv,
# its webapp, its wheel), copies the data root aside and lands it with the services stopped (where the landing
# changes it), switches `current` in one rename, and starts the app (+ its backend, if configured). The checkout
# is never reset and the running server's tree never moves: a refusal anywhere before the stop changes nothing.
#
#   update.sh                    # the tracked branch's tip
#   update.sh v0.8.17            # a tag, branch or commit on origin — a release deploy names its tag
#   update.sh v0.8.17 --reset    # and drop ALL run data: every campaign, cycle and draft of every
#                                # account, the queue and today's launch counts, and set aside each file
#                                # no data-root row names (`maintenance/landing.py::_aside`)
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
# landing; 3 the services stopped, by this landing or one before it. The way back is printed wherever they are down.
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
# The admin bot is a SEPARATE unit running the SAME release: unrestarted, it stays on the old code and still
# looks healthy. Skipped where it was never installed.
start_services() {
  # The deploy lock drops first: the API it starts admits launches at once.
  exec 9>&-
  sudo systemctl restart "$SERVICE_NAME" || return 1
  if has_bot; then sudo systemctl restart "$BOT_SERVICE_NAME" || return 1; fi
}
# The running code's word before the landing, on the target key file $1: on a yes sets deploy_lock, else not landed.
deploy_wait() {
  local out
  if ! out="$(printf '%s' "$1" | as_unit deploy-wait)"; then
    printf '%s\n' "$out"
    refuse "the landing check crashed"
  fi
  if [[ "$out" != "clear "* ]]; then
    printf '%s\n' "$out"
    refuse "a live run holds spend and this landing moves the data's shapes (re-run once it pauses or ends)"
  fi
  deploy_lock="${out#clear }"
}
# Whether everything the box answers for is up, a line each.
healthy() {
  local down=0 health_out state row
  say "health"
  if wait_healthy "http://127.0.0.1:$BIND_PORT$HEALTH_PATH"; then ok "app up ($BIND_PORT)"; else bad "app down — journalctl -u $SERVICE_NAME -e"; down=1; fi
  # The bot has no port to probe — outbound-only is the charter — so `is-active` IS its health.
  if has_bot; then
    if systemctl is-active --quiet "$BOT_SERVICE_NAME"; then ok "admin bot up"; else bad "admin bot down — journalctl -u $BOT_SERVICE_NAME -e"; down=1; fi
  fi
  # The backend, before the verb below reads it: one still binding would be told broken, then fine. It
  # answers the header the app itself sends, so up means the app gets in, not only that something listens.
  if [[ -n "$BACKEND_DIR" ]]; then
    if wait_healthy "http://127.0.0.1:$BACKEND_PORT/status" 30 "$(PROMPTPOTTER_HOME="$DATA_DIR" PROMPTPOTTER_ENV_FILE="$ENV_FILE" "$CURRENT/venv/bin/python" -c 'from promptpotter.connectors.termnorm import CONNECTOR; print(*map(": ".join, CONNECTOR.credential_header().items()))')"; then
      ok "backend up ($BACKEND_PORT), the app's token admitted"
    else
      bad "backend down or refusing the app's token — journalctl -u ${BACKEND_SERVICE:-?} -e"; down=1
    fi
  fi
  # What /health cannot see (a sign-in provider's view of oidc.json): the verb exits 1 on a broken one, and records
  # and tells it as the bot would.
  health_out="$(as_unit health)" || down=1
  while read -r state row; do
    if [[ "$state" == held ]]; then ok "$row"; elif [[ -n "$state" ]]; then bad "$row"; fi
  done <<< "$health_out"
  return "$down"
}
# No landing rolls back, so the data root's copy from before it is the way back: beside the root, on its volume, and
# named for the release that wrote it. It is `$COPY.landing-<release>` ($pending) until a release on what landed is
# healthy, and no other is taken meanwhile; then it is `$COPY-<release>` ($standing) and the one before it goes.
COPY="$DATA_ROOT.before-update"
copy_named() { sudo find "$(dirname "$COPY")" -maxdepth 1 -name "$(basename "$1")-*" -print -quit; }
read_copies() { pending="$(copy_named "$COPY.landing")"; standing="$(copy_named "$COPY")"; }
# Whether a landing never reached its switch: the root may hold part of it, and `current` is still the copy's release.
unfinished() { [[ -n "$pending" && "$(basename "$(readlink -f "$CURRENT")")" == "${pending#"$COPY.landing-"}" ]]; }
settle_copy() {
  [[ -n "$pending" ]] || return 0
  [[ -z "$standing" ]] || sudo rm -rf "$standing" || return 1
  sudo mv -T "$pending" "$COPY-${pending#"$COPY.landing-"}" || return 1
  read_copies
  ok "the data root from before its last landing: $standing"
}
# Whether a copy fits beside the root: a clone takes no room (tried on one file), else the root's size must be free.
copy_fits() {
  local size room
  sudo rm -rf "$COPY.new"
  if sudo cp --reflink=always "$(sudo find "$DATA_ROOT" -type f -size +0 -print -quit)" "$COPY.new" 2>/dev/null; then sudo rm -f "$COPY.new"; return; fi
  size="$(sudo du -s -B1 "$DATA_ROOT" 2>/dev/null | cut -f1)"
  room="$(df --output=avail -B1 "$(dirname "$COPY")" | tail -n 1)"
  (( size < room ))
}
copy_root() {
  local said faults rc=0
  sudo rm -rf "$COPY.new"
  # A run in flight on this landing key goes on writing: a temporary of its gone since `cp` listed it is no fault.
  said="$(sudo env LC_ALL=C cp -a --reflink=auto "$DATA_ROOT/." "$COPY.new" 2>&1)" || rc=$?
  faults="$(grep -vE '^cp: cannot (stat|open|access) .*: No such file or directory$' <<< "$said" || true)"
  if (( rc != 0 )) && [[ $rc != 1 || -z "$said" || -n "$faults" ]] \
    || ! sudo sync -f "$COPY.new" || ! sudo mv -T "$COPY.new" "$COPY.landing-$(basename "$previous")"; then
    printf '%s\n' "$said"
    sudo rm -rf "$COPY.new"
    return 1
  fi
  read_copies
  ok "the data root as it stands is copied to $pending"
}
# Moves what directory $1 holds into $2 and leaves $1 standing: a data root that is a mount point cannot be renamed.
moved_into() { echo "sudo find $1 -mindepth 1 -maxdepth 1 -exec mv -t $2 {} +"; }
# The way back whole, as one command: where a landing changed the root since the last healthy release, what $pending
# holds in the root's place and the release that wrote it; else $previous alone.
way_back() {
  local units="$SERVICE_NAME" to="${previous:-}" landed root=""
  if has_bot; then units="$SERVICE_NAME $BOT_SERVICE_NAME"; fi
  if [[ -n "$pending" ]]; then
    to="$RELEASES_DIR/${pending#"$COPY.landing-"}" landed="$DATA_ROOT.landed-$(date -u +%Y%m%dT%H%M%SZ)"
    root="sudo mkdir -m 700 $landed && $(moved_into "$DATA_ROOT" "$landed") && $(moved_into "$pending" "$DATA_ROOT") && sudo rmdir $pending && "
    bad "the way back to $(basename "$to") puts the data root back as it stood under it and loses what was written"
    bad "since (what landed stays beside it). With no run in flight:"
  else
    bad "no landing changed the data root, so the way back to $(basename "$to") loses nothing:"
  fi
  bad "  sudo systemctl stop $units && ${root}ln -sfn $to $INSTALL_DIR/current.new && mv -T $INSTALL_DIR/current.new $CURRENT$(selinux_enforcing && echo " && sudo restorecon $CURRENT") && sudo systemctl start $units"
}
# Not landed. Where the app is down all the same (a landing before this one stopped it), it says so and how to start it.
refuse() {
  bad "not landed: $1 — nothing changed"
  if systemctl is-active --quiet "$SERVICE_NAME"; then exit 1; fi
  bad "$SERVICE_NAME is stopped, and this deploy did not start it"
  way_back
  exit 3
}
# Every release but `current`'s, the one being built and those that wrote a copy, which its way back starts.
prune_releases() {
  local dir keep=" $(basename "$(readlink -f "$CURRENT")") $(basename "$release") ${pending#"$COPY.landing-"} ${standing#"$COPY-"} "
  for dir in "$RELEASES_DIR"/*/; do
    [[ "$keep" == *" $(basename "$dir") "* ]] || rm -rf "$dir"
  done
}

previous="$(readlink -f "$CURRENT")"
read_copies

# --- preflight: without deploy.config, INSTALL_DIR is a placeholder that does not exist ---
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
  provisioned || refuse "run ./install-service.sh first (README § Updating later)"
  say "app: $INSTALL_DIR"
  target="$(fetch_target "$INSTALL_DIR" "$REF")"
  release="$(release_dir_for "$target")"
  trap 'rm -rf "$release"' EXIT
  seed_release "$target" "$release" || refuse "$target carries no deploy-linux/"
  trap - EXIT
  export UPDATE_HANDED=1 TARGET="$target" NEW_RELEASE="$release"
  exec bash "$release/deploy-linux/update.sh" "$@"
fi

# --- handed copy: build beside, land under the lock, switch at the stop -----
target="$TARGET"
release="$NEW_RELEASE"
# Until the switch the release is a build that never ran: any exit but a stuck landing removes it.
trap 'rm -rf "$release"' EXIT
# A run is its own process and outlives the restart (`KillMode=process`), so the landed code would
# read the ledger shapes an older producer still writes: the RUNNING code says, off the target's key.
target_key="$(git -C "$INSTALL_DIR" show "$target:promptpotter/infrastructure/landing_key.json" 2>/dev/null)" \
  || refuse "$target ships no promptpotter/infrastructure/landing_key.json"
# A copy an unfinished landing left stands for the root only while nothing served that root since; one a red deploy
# left is settled once its release is healthy after all.
if [[ -n "$pending" ]] && systemctl is-active --quiet "$SERVICE_NAME"; then
  if unfinished; then
    bad "not landed: an earlier landing never finished, and $SERVICE_NAME has run on its data root since — nothing changed"
    way_back
    bad "or keep the root as it is: sudo mv -T $pending $DATA_ROOT.kept-$(basename "$release"), and re-run"
    exit 1
  fi
  if healthy; then settle_copy; fi
fi
# 1. Whether a live run holds spend on another key, asked before the build (a cheap early refusal).
deploy_wait "$target_key"
# 2. The build: minutes, OUTSIDE the lock, in a scratch dir and the release dir alone.
prune_releases
say "build: $(basename "$release")"
build_release "$target" "$release" || refuse "the release did not build"
# 3. The deploy lock for the landing alone, held to the start: the kernel drops it with its last holder.
command -v flock >/dev/null || refuse "no flock(1) on this box (util-linux)"
exec 9>>"$deploy_lock"
flock -w 5 9 || refuse "another deploy holds $deploy_lock"
# Asked again under the lock, the answer binds: no machine launch is admitted while it is held.
deploy_wait "$target_key"
# 4. The new code says, writing nothing, whether it can land the data root: every file proven to load.
if ! dry_out="$(RELEASE="$release" as_unit land-data --dry-run ${RESET:+--reset})"; then
  printf '%s\n' "$dry_out"
  # A box holds no CHANGELOG.md; origin serves this commit's.
  page="$(git -C "$INSTALL_DIR" remote get-url origin | sed -E 's#^([a-z]+://)?([^@/]*@)?([^:/]+)[:/]#https://\3/#; s#\.git$##')"
  bad "each hand edit a release asks for: $page/blob/$target/CHANGELOG.md, under Upgrading"
  refuse "the data root does not land under this code"
fi
printf '%s\n' "$dry_out"
if grep -q '^nothing to land:' <<< "$dry_out"; then changes=""; else changes=1; fi
if [[ -n "$changes" && -z "$pending" ]] && ! copy_fits; then
  refuse "no room beside $DATA_ROOT for its copy${standing:+ (the copy before it may go: sudo rm -rf $standing)}"
fi
# 5. A root the landing changes is copied aside, then lands, with no service writing it (a run is its own process and
# stays up). It plans again; exit 3 is a refusal with nothing written (`presentation/cli/commands/writes.py::REFUSED`).
sudo systemctl stop "$SERVICE_NAME"
if has_bot; then sudo systemctl stop "$BOT_SERVICE_NAME"; fi
# Past here an exit leaves the services stopped and the copy pending, which a re-run keeps.
stuck() {
  trap - EXIT
  bad "stuck: $1; services stopped; the release landing it is $release (current is still $previous)"
  way_back
  exit 3
}
if [[ -n "$changes" ]]; then
  partial="" taken="" land_rc=0
  if unfinished; then partial=1; fi
  if [[ -n "$pending" ]]; then ok "the copy from before an earlier landing is kept: $pending"
  elif copy_root; then taken="$pending"
  else
    start_services || bad "the services did not start on $previous"
    refuse "the data root could not be copied to $COPY.new"
  fi
  land_out="$(RELEASE="$release" as_unit land-data ${RESET:+--reset})" || land_rc=$?
  printf '%s\n' "$land_out"
  if (( land_rc == 3 )) && [[ -z "$partial" ]]; then
    if [[ -n "$taken" ]]; then sudo rm -rf "$taken"; read_copies; fi
    start_services || bad "the services did not start on $previous"
    refuse "the data root no longer lands"
  fi
  if (( land_rc != 0 )); then stuck "land-data exited $land_rc and the data root may hold part of a landing"; fi
fi
# 6. The only `.env` write of a deploy (idempotent, services stopped), then the one rename, then the start.
brand_write_env "$ENV_FILE" || stuck "the brand block refused"
switch_current "$release" || stuck "current did not switch"
trap - EXIT
ok "current -> $(basename "$release")"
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

# --- health: it and the start above decide the EXIT CODE, and nothing else does ---
healthy || down=1
if (( down == 0 )); then
  settle_copy || bad "$pending did not take the place of the copy before it"
  prune_releases
else
  way_back
fi
exit "$down"

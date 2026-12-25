#!/usr/bin/env bash
# update.sh — the only command you run after a change, as `$INSTALL_DIR/current/deploy-linux/update.sh`:
# the RUNNING release's copy. Builds the target's release tree BESIDE the live one, stops the services, copies the
# data root aside and lands it (where the landing changes it), switches `current` in one rename, and starts the app
# (+ its backend, if configured). A refusal anywhere before the stop changes nothing.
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
# Two roles, one file: the ENTRY (this copy) takes the target's own scripts into the new release dir and hands off
# to them; the HANDED copy builds, then holds the deploy lock for the landing alone.
# Exits 0 landed and healthy; 1 not landed (nothing changed, or the old release runs again) or a red health line
# after a landing; 3 the services are stopped. Wherever they are down it prints the way back.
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
APP_URL="http://127.0.0.1:$BIND_PORT$HEALTH_PATH"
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
# Fetch and print the ONE commit of origin $2 names, else why there is none: a deploy that cannot name its commit
# cannot be checked. `--force` takes a tag origin moved; without it git keeps the box's copy and the deploy lands that.
fetch_target() {
  git -C "$1" fetch --quiet --tags --force origin || { echo "the fetch from origin failed"; return 1; }
  resolve_ref "$1" "$2" || { echo "'$2' names nothing on origin (a tag, a branch or a commit)"; return 1; }
}
# The backend is ANOTHER repo's checkout, mirrored to its tracked tip (never this repo's tree).
mirror_backend() {
  local tip
  tip="$(fetch_target "$1" "")" || { bad "$tip"; return 1; }
  git -C "$1" reset --hard --quiet "$tip" || return 1
  ok "$(basename "$1") at $(git -C "$1" describe --tags --always) ($(git -C "$1" rev-parse --short HEAD))"
  [[ ! -x "$1/.venv/bin/pip" ]] || "$1/.venv/bin/pip" install -q -r "$1/requirements.txt" || return 1
  [[ -z "$BACKEND_SERVICE" ]] || sudo systemctl restart "$BACKEND_SERVICE"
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
# The deploy lock, waited for $1 seconds: the kernel drops it with its last holder. The running code names its path below.
deploy_lock="$DATA_DIR/jobs/.deploy.lock"
take_lock() { { exec 9>>"$deploy_lock"; } 2>/dev/null && flock -w "$1" 9; }
# The running code's word on a landing to the key file $1: `clear` and the lock's path, or each job holding spend.
ask_jobs() { printf '%s' "$1" | as_unit deploy-wait; }
app_active() { systemctl is-active --quiet "$SERVICE_NAME"; }
# Whether the target may land, asked before the build (a cheap refusal) and again under the lock, where it binds.
may_land() {
  local out
  if unfinished && app_active; then refuse "an earlier landing never finished, and $SERVICE_NAME has run on its data root since"; fi
  out="$(ask_jobs "$target_key")" || { printf '%s\n' "$out"; refuse "the landing check crashed"; }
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
  if wait_healthy "$APP_URL"; then ok "app up ($BIND_PORT)"; else bad "app down — journalctl -u $SERVICE_NAME -e"; down=1; fi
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
# Whose data root it is lies in the release `current` names, one line in its file `root`, so the one rename that
# switches the code moves the fact: `<owner> [<over>]`. <owner> landed the root, or came up healthy on it; while <over>
# stands, <owner> landed it over <over>'s and was not healthy yet. No line, and `current` is a healthy owner.
# A copy of the root is `$COPY-<its owner>`, and is removed by a rename first: one that stands is whole. Beside it, what a
# way back moved out of the root is `$COPY.landed-<time>`, and a copy not gone back to `$COPY.kept-<its owner>`.
COPY="$DATA_ROOT.before-update"
read_root() {
  live="" owner="" over=""
  [[ ! -d "$CURRENT" ]] || live="$(basename "$(readlink -f "$CURRENT")")"
  owner="$live"
  [[ ! -s "$CURRENT/root" ]] || read -r owner over < "$CURRENT/root"
}
has_copy() { [[ -n "$1" ]] && sudo test -d "$COPY-$1"; }
# Each of the three by what follows $COPY; past its first `-` is a release, or a time that sorts as one.
copies() { sudo find "$(dirname "$COPY")" -maxdepth 1 -name "$(basename "$COPY")*-*" -printf '%f\n' | sed "s|^$(basename "$COPY")||"; }
drop_copy() { sudo rm -rf "$COPY.new" && sudo mv -T "$COPY$1" "$COPY.new" && sudo rm -rf "$COPY.new"; }
# A copy of the root `current` still runs on: a landing over it never reached its switch, and may have changed it.
unfinished() { read_root; has_copy "$owner"; }
# `current` came up healthy: the root is its own from here. Each copy older than the one the root was landed over goes,
# once that one's release had been healthy too.
settle() {
  local copy _ unproven=""
  read_root
  [[ ! -s "$RELEASES_DIR/$over/root" ]] || read -r _ unproven < "$RELEASES_DIR/$over/root"
  for copy in $(copies); do
    if [[ -z "$unproven" && "${copy#*-}" < "$over" ]]; then drop_copy "$copy" || bad "$COPY$copy was not removed"; fi
  done
  echo "$live" > "$CURRENT/root"
}
# Whether a copy fits beside the root: a clone takes no room (tried on one file), else the root's size must be free.
copy_fits() {
  local size room
  if sudo cp --reflink=always "$(sudo find "$DATA_ROOT" -type f -size +0 -print -quit)" "$COPY.new" 2>/dev/null; then sudo rm -f "$COPY.new"; return; fi
  size="$(sudo du -s -B1 "$DATA_ROOT" 2>/dev/null | cut -f1)"
  room="$(df --output=avail -B1 "$(dirname "$COPY")" | tail -n 1)"
  (( size < room ))
}
copy_root() {
  local said faults rc=0
  # A run in flight on this landing key goes on writing: a temporary of its gone since `cp` listed it is no fault.
  said="$(sudo env LC_ALL=C cp -a --reflink=auto "$DATA_ROOT/." "$COPY.new" 2>&1)" || rc=$?
  faults="$(grep -vE '^cp: cannot (stat|open|access) .*: No such file or directory$' <<< "$said" || true)"
  if (( rc != 0 )) && [[ $rc != 1 || -z "$said" || -n "$faults" ]] \
    || ! sudo sync -f "$COPY.new" || ! sudo mv -T "$COPY.new" "$COPY-$owner"; then
    printf '%s\n' "$said"
    sudo rm -rf "$COPY.new"
    return 1
  fi
  ok "the data root as it stands is copied to $COPY-$owner"
}
# Moves what directory $1 holds into $2 and leaves $1 standing: a data root that is a mount point cannot be renamed.
moved_into() { echo "sudo find $1 -mindepth 1 -maxdepth 1 -exec mv -t $2 {} +"; }
# The way back whole, as one command: to the root's owner, or to a copy and its release where <over> stands or a landing
# never finished. `current` switches before the root moves, so one cut off reads as an unfinished landing.
way_back() {
  local units="$SERVICE_NAME" to landed root=""
  if has_bot; then units="$SERVICE_NAME $BOT_SERVICE_NAME"; fi
  read_root
  to="$owner"
  if ! has_copy "$to" && has_copy "$over"; then to="$over"; fi
  if has_copy "$to"; then
    landed="$COPY.landed-$(date -u +%Y%m%dT%H%M%SZ)"
    root="sudo mkdir -m 700 $landed && $(moved_into "$DATA_ROOT" "$landed") && $(moved_into "$COPY-$to" "$DATA_ROOT") && sudo rmdir $COPY-$to && "
    bad "the way back to $to puts the data root back as it stood under it and loses what was written"
    bad "since (what landed stays beside it). With no run in flight:"
  else
    bad "the way back to $to leaves the data root as it is and loses nothing:"
  fi
  bad "  sudo systemctl stop $units && ln -sfn $RELEASES_DIR/$to $INSTALL_DIR/current.new && mv -T $INSTALL_DIR/current.new $CURRENT$(selinux_enforcing && echo " && sudo restorecon $CURRENT") && ${root}sudo systemctl start $units"
}
# The ONE end of a deploy that did not land, for reason $1. Services it stopped start again, unless the root may hold part
# of a landing. Down, or on such a root, it prints the way back, but where another deploy holds the lock and the root.
stopped=""
refuse() {
  local left="nothing changed" mixed=""
  if unfinished; then mixed=1; fi
  if [[ -n "$stopped" && -n "$mixed" ]]; then left="the data root may hold part of a landing"
  elif [[ -n "$stopped" ]]; then left="the data root is as it was, and $live starts again"; start_services || true; fi
  bad "not landed: $1 — $left"
  systemctl cat "$SERVICE_NAME.service" >/dev/null 2>&1 && [[ -n "$live" ]] || exit 1
  if app_active && [[ -z "$mixed" ]] || ! take_lock 0; then exit 1; fi
  app_active || bad "$SERVICE_NAME is stopped"
  way_back
  app_active || exit 3
  bad "or keep the root as it is: sudo mv -T $COPY-$owner $COPY.kept-$owner, and re-run"
  exit 1
}
# Every release goes but `current`'s, this one, the root's owner, each copy's and one another deploy builds (it runs its own
# script, or is named later); none while a job holds spend (a run reads its release's files), asked with a key no code has.
prune_releases() {
  local id keep
  [[ "$(ask_jobs '{"key": ""}')" == "clear "* ]] || return 0
  read_root
  keep=" $live $owner $(copies | sed 's/^[^-]*-//' | tr '\n' ' ')"
  for id in $(ls "$RELEASES_DIR"); do
    [[ "$keep" == *" $id "* || ! "$id" < "$(basename "$release")" ]] || pgrep -f "$RELEASES_DIR/$id/deploy-linux/update.sh" >/dev/null \
      || rm -rf "${RELEASES_DIR:?}/$id" || bad "$RELEASES_DIR/$id was not removed"
  done
}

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
  [[ -d "$DATA_DIR" ]] || { bad "no data root at DATA_DIR='$DATA_DIR' (a path outside $INSTALL_DIR)"; return 1; }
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
  # An installed app with no release: v0.9.1's update.sh, which reset the checkout that app runs from, called this copy.
  if [[ ! -e "$CURRENT" ]] && systemctl cat "$SERVICE_NAME.service" >/dev/null 2>&1; then
    bad "not landed: this box has no releases, so it is from v0.9.1 or older, whose update.sh has already moved"
    bad "the app's checkout to $(git -C "$INSTALL_DIR" describe --tags --always). Restart nothing; go to v0.9.2 first, which carries the bills over:"
    bad "  git -C $INSTALL_DIR fetch --tags origin && git -C $INSTALL_DIR reset --hard v0.9.2 && $INSTALL_DIR/deploy-linux/install-service.sh"
    bad "and from there on: $CURRENT/deploy-linux/update.sh ${REF:-<tag>}"
    exit 1
  fi
  provisioned || refuse "run ./install-service.sh first (README § Updating later)"
  say "app: $INSTALL_DIR"
  target="$(fetch_target "$INSTALL_DIR" "$REF")" || refuse "$target"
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
# Until the switch the release is a build that never ran: any exit before it removes it.
trap 'rm -rf "$release"' EXIT
# A run is its own process and outlives the restart (`KillMode=process`), so the landed code would
# read the ledger shapes an older producer still writes: the RUNNING code says, off the target's key.
target_key="$(git -C "$INSTALL_DIR" show "$target:promptpotter/infrastructure/landing_key.json" 2>/dev/null)" \
  || refuse "$target ships no promptpotter/infrastructure/landing_key.json"
# 1. Whether it may land at all, and 2. the build: minutes, OUTSIDE the lock, in a scratch dir and the release dir alone.
may_land
say "build: $(basename "$release")"
build_release "$target" "$release" || refuse "the release did not build"
# 3. The deploy lock for the landing alone, held to the start: no machine launch is admitted while it is held.
take_lock 5 || refuse "another deploy holds $deploy_lock"
may_land
sudo rm -rf "$COPY.new"
# 4. The new code says, writing nothing, whether it can land the data root: every file proven to load.
if ! dry_out="$(RELEASE="$release" as_unit land-data --dry-run ${RESET:+--reset})"; then
  printf '%s\n' "$dry_out"
  # A box holds no CHANGELOG.md; origin serves this commit's.
  page="$(git -C "$INSTALL_DIR" remote get-url origin | sed -E 's#^([a-z]+://)?([^@/]*@)?([^:/]+)[:/]#https://\3/#; s#\.git$##')"
  bad "each hand edit a release asks for: $page/blob/$target/CHANGELOG.md, under Upgrading"
  refuse "the data root does not land under this code"
fi
printf '%s\n' "$dry_out"
# A landing that never finished is landed again, over the copy it took.
again="" changes=1
if unfinished; then again=1; elif grep -q '^nothing to land:' <<< "$dry_out"; then changes=""; fi
if [[ -n "$changes" && -z "$again" ]] && ! copy_fits; then
  refuse "no room beside $DATA_ROOT for its copy (each of $COPY* may go once you will not go back to it)"
fi
# 5. The last refusal that changes nothing is behind. A release that serves to this moment came up healthy, whatever
# row a key or a channel keeps red. Then the root is copied aside and lands with no service writing it (a run stays up);
# exit 3 is a refusal with nothing written (`presentation/cli/commands/writes.py::REFUSED`).
prune_releases
if app_active && wait_healthy "$APP_URL" 1; then settle; fi
stopped=1
sudo systemctl stop "$SERVICE_NAME" || refuse "$SERVICE_NAME did not stop"
if has_bot; then sudo systemctl stop "$BOT_SERVICE_NAME" || refuse "$BOT_SERVICE_NAME did not stop"; fi
read_root
if [[ -n "$changes" ]]; then
  [[ -n "$again" ]] || copy_root || refuse "the data root could not be copied to $COPY.new"
  land_rc=0
  land_out="$(RELEASE="$release" as_unit land-data ${RESET:+--reset})" || land_rc=$?
  printf '%s\n' "$land_out"
  if (( land_rc == 3 )) && [[ -z "$again" ]]; then drop_copy "-$owner" || true; fi
  (( land_rc == 0 )) || refuse "land-data exited $land_rc"
  over="$owner" owner="$(basename "$release")"
fi
# 6. The only `.env` write of a deploy (idempotent, services stopped), then the one rename, then the start.
brand_write_env "$ENV_FILE" || refuse "the brand block refused"
echo "$owner $over" > "$release/root" && switch_current "$release" || refuse "current did not switch"
trap - EXIT
ok "current -> $(basename "$release")"
down=0
start_services || { bad "the services did not start on the landed code"; down=1; }

# --- backend (optional): REF names a commit of THIS repo; the backend rides its own tracked tip ---
if [[ -n "$BACKEND_DIR" ]]; then
  mirror_backend "$BACKEND_DIR" || { bad "the backend was not updated"; down=1; }
fi

# --- health: it and the start above decide the EXIT CODE, and nothing else does ---
healthy || down=1
# No deploy rewrites the bot's unit, so one written before it was handed the box key is told here.
if has_bot && ! grep -q '^LoadCredential=box\.key:' <<< "$(systemctl cat "$BOT_SERVICE_NAME.service")"; then
  bad "the admin bot holds no box key, so its /delete-account keeps nothing — run $CURRENT/deploy-linux/install-admin-bot.sh"
fi
# A deploy that took the lock since owns the root, and settled this release itself.
if take_lock 5 && read_root && [[ "$live" == "$(basename "$release")" ]]; then
  if (( down )); then way_back; else settle; fi
fi
exit "$down"

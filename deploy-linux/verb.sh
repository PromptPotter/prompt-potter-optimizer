#!/usr/bin/env bash
# verb.sh — THE door every `python -m promptpotter` verb on the box takes, by hand or from update.sh
# (which sources it): run as the unit runs,
# under its data root, its hardening and its box key, handed as the same systemd credential (never a
# copy), so a verb reading an account's keys opens them. A login shell holds none of the three, so a
# verb run there would judge a tree the service never reads.
#
#   ./verb.sh trail ada@example.com
#   ./verb.sh post-bulletin "The next deploy wipes run data." --pops-up
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ -f "$HERE/deploy.config" ]] && source "$HERE/deploy.config"
APP_NAME="${APP_NAME:-myapp}"
SERVICE_NAME="${SERVICE_NAME:-$APP_NAME}"
INSTALL_DIR="${INSTALL_DIR:-$HOME/$APP_NAME/your-repo}"
# The data root the unit carries as `Environment=PROMPTPOTTER_HOME` (install-service.sh), outside the
# checkout and the releases, which the unit reads read-only. Unset, a box has no release layout.
DATA_DIR="${DATA_DIR:-}"
# That root past any link: what a landing keeps beside the root stands on its volume.
DATA_ROOT="${DATA_DIR:+$(readlink -m "$DATA_DIR")}"
# The box key the unit holds as its credential (install-service.sh): a landing seals under it.
BOX_KEY="${BOX_KEY:-/etc/$SERVICE_NAME/box.key}"
# unit_hardening — the units' block, which `as_unit` runs every verb under.
source "$HERE/hardening.sh"

# The release a verb runs from: `RELEASE` (a release dir), else the live one. The data root, never the
# checkout, is its working directory; the env file is the checkout's, named for the verb as for the unit.
as_unit() {
  local line props=() unit="$SERVICE_NAME-verb-$$-$RANDOM" rc=0
  while IFS= read -r line; do
    [[ -z "$line" || "$line" == \#* ]] || props+=(-p "$line")
  done < <(unit_hardening "$DATA_DIR")
  # A reset moves a file no data-root row names and no account holds beside the root (`maintenance/landing.py::_aside`).
  local aside=""
  if [[ "${1:-}" == land-data ]]; then
    aside="$DATA_ROOT.unnamed"
    sudo install -d -m 700 -o "$(id -un)" -g "$(id -gn)" "$aside" || return 1
    props+=(-p "ReadWritePaths=$aside")
  fi
  sudo systemd-run --quiet --wait --pipe --collect --unit="$unit" --uid="$(id -un)" "${props[@]}" \
    -p WorkingDirectory="$DATA_DIR" \
    -E PROMPTPOTTER_HOME="$DATA_DIR" \
    -E PROMPTPOTTER_ENV_FILE="$INSTALL_DIR/.env" \
    -p LoadCredential=box.key:"$BOX_KEY" \
    /bin/sh -c 'BOX_KEY_FILE="$CREDENTIALS_DIRECTORY/box.key" exec "$0" -m promptpotter "$@"' \
    "${RELEASE:-$INSTALL_DIR/current}/venv/bin/python" "$@" || rc=$?
  # 200 and up are systemd's own exits (`systemd.exec(5)`; 243, a credential it could not load): the
  # verb never started, and why is in the journal alone, never on the pipe.
  if (( rc >= 200 )); then
    printf 'xx  `%s` never ran: systemd refused its unit %s (exit %s):\n' "${1:-}" "$unit" "$rc" >&2
    sudo journalctl --quiet --no-pager -o cat -u "$unit" >&2 || true
  fi
  [[ -z "$aside" ]] || sudo rmdir --ignore-fail-on-non-empty "$aside" || true
  return "$rc"
}

# Run, not sourced: the verb its arguments name.
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  set -euo pipefail
  as_unit "$@"
fi

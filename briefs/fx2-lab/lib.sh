# sourced: makes and drives a scratch box. B = the box's folder. LAB_TREE = the checkout under test, LAB_BASE = the one before.
# `v=n; B="$LAB/$v"; mkbox "$B" new; snap` makes the box the scripts start from (`o` and `base` for the old one).
export LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export MSYS=winsymlinks:sys GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
export PATH="$LAB/bin:/usr/bin:/bin"
tree_of() { [[ "$1" == base ]] && echo "$LAB_BASE" || echo "$LAB_TREE"; }
commit() { # NAME KEY : a commit named NAME whose landing key is KEY; its sha is kept as $B/sha/NAME
  ( cd "$B/origin" && printf 'NAME=%s\nKEY=%s\nSAYS_NOTHING=%s\n' "$1" "$2" "${3:-1}" > stub.env \
    && printf '{\n  "key": "%s"\n}\n' "$2" > promptpotter/infrastructure/landing_key.json \
    && git add -A && git commit -qm "$1" --allow-empty && git tag -f "$1" >/dev/null && git rev-parse HEAD > "$B/sha/$1" )
}
mkbox() { # FOLDER new|base
  B="$1"; rm -rf "$B"; mkdir -p "$B"/{origin,etc,home/.local/bin,state/units,sha,data/projects/acct/campaigns,data/jobs}
  local t; t="$(tree_of "$2")"
  cp "$LAB/py/uv" "$B/home/.local/bin/uv"; cp "$t/pyproject.toml" "$LAB/src-pyproject.toml"; echo key > "$B/etc/box.key"
  ( cd "$B/origin" && git init -q -b main . && git config user.name x && git config user.email x@x && git config core.autocrlf false \
    && cp -r "$t/deploy-linux" . && cp "$t/pyproject.toml" . && mkdir -p webapp scripts promptpotter/infrastructure && : > webapp/x && : > scripts/build_release.py && printf '.env\ndeploy-linux/deploy.config\n' > .gitignore )
  commit O K1; commit S K1; commit S2 K1; commit N K2; commit N2 K2; commit M K3
  ( cd "$B" && git clone -q "$B/origin" app && git -C app config core.autocrlf false && git -C app checkout -q --force main )
  : > "$B/app/.env"
  cat > "$B/app/deploy-linux/deploy.config" <<CFG
APP_NAME=pp
SERVICE_NAME=pp
INSTALL_DIR="$B/app"
DATA_DIR="$B/data"
BOX_KEY="$B/etc/box.key"
PUBLIC_HOSTNAME=app.example.com
CFG
  printf 'LoadCredential=box.key:x\nExecStart=%s/current/venv/bin/python\n' "$B/app" > "$B/state/units/pp.unit"
  echo "answers of O" > "$B/data/projects/acct/answers.txt"; echo "paid answers in O's shape" > "$B/data/projects/acct/cache.txt"; echo c1 > "$B/data/projects/acct/campaigns/c1"; echo K1 > "$B/data/jobs/.landed-schema"
  boxenv; cat > "$B/first.sh" <<'F'
set -euo pipefail
HERE="$INSTALL_DIR_BOX/deploy-linux"; source "$HERE/verb.sh"; source "$HERE/brand-env.sh"; source "$HERE/health.sh"; source "$HERE/uv.sh"; source "$HERE/release-tree.sh"
say() { :; }; ok() { :; }; bad() { echo "$*"; }
sha="$1"; rel="$RELEASES_DIR/20260101T000000Z-${sha:0:12}"; build_release "$sha" "$rel"; switch_current "$rel"
F
  bash "$B/first.sh" "$(cat "$B/sha/O")" && sudo systemctl start pp
}
boxenv() { export BOX_STATE="$B/state" INSTALL_DIR_BOX="$B/app" DATA_DIR_BOX="$B/data" HOME="$B/home"; }
dep() { # REF [--reset] : one deploy, as the operator types it; its output kept in $B/out
  boxenv; bash "$B/app/current/deploy-linux/update.sh" "$@" > "$B/out" 2>&1; rc=$?; sed 's/\x1b\[[0-9;]*m//g' -i "$B/out"; echo "--- update.sh $* -> exit $rc"; }
show() { boxenv
  local c; c="$(readlink -f "$B/app/current")"
  echo "    current:  $(basename "$c") $( [[ -d "$c" ]] || echo '** MISSING ON DISK **' ) ($(sed -n 's/^NAME=//p' "$c/venv/stub.env" 2>/dev/null))"
  echo "    releases: $(for r in "$B"/app/releases/*/; do printf '%s=%s ' "$(sed -n 's/^NAME=//p' "$r/venv/stub.env" 2>/dev/null)" "$(basename "$r")"; done)"
  echo "    beside:   $(cd "$B" && ls -d data* | tr '\n' ' ')"
  echo "    service:  $( [[ -f "$B/state/units/pp.active" ]] && echo up || echo DOWN ); root key $(cat "$B/data/jobs/.landed-schema" 2>/dev/null)$( [[ -f "$B/data/HALF" ]] && echo " HALF LANDED BY $(cat "$B/data/HALF")" )"
  [[ ! -f "$B/state/violations" ]] || sed 's/^/    /' "$B/state/violations"; }
name_of() { sed -n 's/^NAME=//p' "$B/app/releases/$1/venv/stub.env" 2>/dev/null; }
way() { grep -oE '  sudo systemctl stop .*' "$B/out" | tail -n 1 | sed 's/^  //'; }
snap() { rm -rf "$B.snap"; cp -a "$B" "$B.snap"; }          # keep the box as it stands
back() { rm -rf "$B"; cp -a "$B.snap" "$B"; }               # and put it back

# Sourced, never run: the ONE way a release tree is made, by bootstrap.sh, install-service.sh and
# update.sh. A release is `$INSTALL_DIR/releases/<UTC stamp>-<sha12>/`, built BESIDE the live one and
# never in a tree a running server reads; `$INSTALL_DIR/current` names the live one, switched by one rename.
#
#   releases/<id>/venv/          the wheel and its pins, installed
#   releases/<id>/deploy-linux/  the scripts that built it (deploy.config is a link to the checkout's)
#   releases/<id>/pyproject.toml uv.sh's pin
#   releases/<id>/root           whose data root it runs on (update.sh::read_root)
#
# The caller has sourced deploy.config, brand-env.sh, uv.sh and verb.sh, and defines say/ok/bad.

RELEASES_DIR="$INSTALL_DIR/releases"
CURRENT="$INSTALL_DIR/current"
DEPLOY_CONFIG="$INSTALL_DIR/deploy-linux/deploy.config"

# The directory release <sha> is built into: a fresh path, never made.
release_dir_for() { printf '%s/%s-%s' "$RELEASES_DIR" "$(date -u +%Y%m%dT%H%M%SZ)" "${1:0:12}"; }

# Make the release dir carrying <sha>'s own scripts, so the code that lands runs the scripts that built it.
seed_release() {
  mkdir -p "$2" && git -C "$INSTALL_DIR" archive "$1" deploy-linux pyproject.toml | tar -x -C "$2" \
    && ln -sfn "$DEPLOY_CONFIG" "$2/deploy-linux/deploy.config"
}

# SELinux (Fedora/RHEL enforcing): systemd (init_t) execs the unit's python through the `current` link into a
# release's venv/bin, and reads neither as $HOME's user_home_t (203/EXEC, a silent crash-loop). Both are bin_t:
# the rules persist, made by the first build; each build labels its venv/bin and each switch the link.
selinux_enforcing() { command -v getenforce >/dev/null 2>&1 && [[ "$(getenforce)" == "Enforcing" ]]; }
selinux_rules() {
  local spec
  command -v semanage >/dev/null 2>&1 || sudo dnf install -y policycoreutils-python-utils || return 1
  for spec in "$RELEASES_DIR/[^/]+/venv/bin(/.*)?" "$CURRENT"; do
    sudo semanage fcontext -l -C | awk '{print $1}' | grep -qxF "$spec" || sudo semanage fcontext -a -t bin_t "$spec" || return 1
  done
}

# Switch `current` to release dir $1: one rename, so no moment names nothing.
switch_current() {
  ln -sfn "$1" "$INSTALL_DIR/current.new" && mv -T "$INSTALL_DIR/current.new" "$CURRENT" \
    && { ! selinux_enforcing || sudo restorecon "$CURRENT"; }
}

# Build commit $1 into release dir $2 (made by `seed_release`, or here when absent). Minutes: the caller holds
# no lock. Any failure removes $2 and returns non-zero; nothing a server reads was touched.
build_release() {
  local sha="$1" rel="$2" scratch
  scratch="$(mktemp -d)"
  if _build_release_in "$sha" "$rel" "$scratch"; then rm -rf "$scratch"; return 0; fi
  rm -rf "$scratch" "$rel"
  return 1
}

_build_release_in() {
  local sha="$1" rel="$2" scratch="$3" python="$2/venv/bin/python" extra offer
  local -a extras=()
  ensure_uv || return 1
  say "release $(basename "$rel"): archive"
  mkdir -p "$rel" && git -C "$INSTALL_DIR" archive "$sha" | tar -x -C "$scratch" || return 1
  say "release: venv + the pinned graph"
  # The system interpreter, as a unit confined by SELinux can exec it (a uv-managed one sits under $HOME).
  "$UV" venv --quiet --python python3.14 --python-preference only-system "$rel/venv" || return 1
  ( cd "$scratch" && "$UV" export --frozen --no-emit-project --extra all -o pins.txt >/dev/null ) || return 1
  # `--no-config`: a release installs the export as it stands; the project's resolver settings
  # (`[tool.uv] constraint-dependencies`, unpinned) are refused by `--require-hashes`.
  "$UV" pip install --no-config --quiet --python "$python" --require-hashes --no-deps -r "$scratch/pins.txt" || return 1
  say "release: webapp"
  # The build's first step imports this release's own code (`scripts/build_ts_types.py`): in its venv, which the wheel
  # below replaces it in, and over an empty data root, never the live one.
  "$UV" pip install --no-config --quiet --python "$python" --no-deps --editable "$scratch" || return 1
  # Brand rides every build: Vite inlines VITE_* (`webapp/lib/brand.ts`), so the dashboard is this box's.
  ( cd "$scratch/${WEBAPP_DIR:-webapp}" && brand_export_webapp && npm ci --silent && PATH="$rel/venv/bin:$PATH" \
    PROMPTPOTTER_HOME="$scratch/home" PROMPTPOTTER_ENV_FILE="$scratch/.env" npm run build ) || return 1
  say "release: wheel"
  ( cd "$scratch" && PATH="$(dirname "$UV"):$PATH" "$python" scripts/build_release.py ) || return 1
  # Compiled here: the hardened unit cannot write a `__pycache__`.
  "$UV" pip install --no-config --quiet --python "$python" --no-deps --compile-bytecode "$scratch"/dist/*.whl || return 1
  # The settings' own extras, named by this release's own verb off the env file alone, over an empty data root
  # (`bootstrap.sh` builds before a box has either unit or key): a fresh venv is exact without a sync.
  offer="$(cd "$scratch" && env -i HOME="$HOME" PATH="$PATH" PROMPTPOTTER_HOME="$scratch/home" \
    PROMPTPOTTER_ENV_FILE="$INSTALL_DIR/.env" "$python" -m promptpotter offer-extras)" || return 1
  for extra in $offer; do extras+=(--extra "$extra"); done
  if (( ${#extras[@]} )); then
    ( cd "$scratch" && "$UV" export --frozen --no-emit-project --extra all "${extras[@]}" -o offer.txt >/dev/null ) || return 1
    "$UV" pip install --no-config --quiet --python "$python" --require-hashes --no-deps -r "$scratch/offer.txt" || return 1
  fi
  [[ -d "$rel/deploy-linux" ]] || { cp -a "$HERE" "$rel/deploy-linux" && cp "$HERE/../pyproject.toml" "$rel/pyproject.toml"; } || return 1
  ln -sfn "$DEPLOY_CONFIG" "$rel/deploy-linux/deploy.config"
  if selinux_enforcing; then
    selinux_rules && sudo restorecon -RF "$rel/venv/bin" || return 1
  fi
  ok "release $(basename "$rel") built (extras beyond all: ${extras[*]:-none})"
}

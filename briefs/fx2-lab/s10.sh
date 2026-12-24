source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== a copy of the old form lies there (a pre-release checkpoint): .before-update and .before-update.landing"
mkdir -p "$B/data.before-update/x"; echo "== 1. the commit already running"; dep O; grep -E '✗|copied|nothing to land' "$B/out"; show
echo "== 2. no room for the copy"; touch "$B/state/full"; dep N; grep -E '✗' "$B/out"; show; rm "$B/state/full"
echo "== 3. the landing refuses under the stopped services"; touch "$B/state/land-refuses"; dep N; grep -E '✗|refused|copied' "$B/out"; rm "$B/state/land-refuses"; show
echo "== 4. it lands; then the same commit again"; dep N; dep N; grep -E '✗|copied|nothing to land' "$B/out"; show
echo "== 5. --reset on the same commit"; dep N --reset; grep -E '✗|copied|nothing to land|landed:' "$B/out"; show

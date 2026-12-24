source "$(dirname "$0")/lib.sh"
for v in n o; do B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== 1. O serves, green. Deploy S (same key), it comes up red"
touch "$B/state/red"; dep S; grep -E '✗|nothing to land|copied' "$B/out"; show
first="$(way)"; echo "    [the way back printed]: ${first:0:60} ..."
echo "== 2. a second deploy S2 (same key), whose build fails: 'nothing changed'"
touch "$B/state/build-fails"; dep S2; grep -E '✗' "$B/out"; show; rm "$B/state/build-fails"
echo "== 3. the operator now runs the first way back, as printed"
bash -c "$first"; echo "    way back exit $?"; show
done

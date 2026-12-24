source "$(dirname "$0")/lib.sh"
for v in n o; do B="$LAB/$v"; back; commit N3 K2; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== O -> N, the landing changes the root, green"; dep N; show
snapdir="$B.mid"; rm -rf "$snapdir"; cp -a "$B" "$snapdir"
echo "== N -> N2 same key, RED"; touch "$B/state/red"; dep N2; grep -E 'the way back to' "$B/out"; show
echo "== N2 -> M, another key, GREEN"; rm "$B/state/red"; dep M; grep -E 'copied|copy|settle|before its last|the way back to' "$B/out"; show
rm -rf "$B"; cp -a "$snapdir" "$B"
echo "== again from N green: N -> N2 RED, then N2 -> N3 RED"; touch "$B/state/red"; dep N2; dep N3; grep -E 'the way back to' "$B/out"; show
done

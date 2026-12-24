source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== O serves. N changes the root's shapes. It lands; one health row is red for a reason outside the app (a channel)"
touch "$B/state/red"; dep N; grep -E 'copied|kept|way back to' "$B/out"; show
echo "paid for in the three weeks N served" >> "$B/data/projects/acct/answers.txt"
echo "a campaign made under N" > "$B/data/projects/acct/campaigns/c2"
rm -rf "$B.mid"; cp -a "$B" "$B.mid"
echo; echo "== A: the row is still red. M changes the shapes again and its landing crashes half-way"
touch "$B/state/land-crashes"; dep M; grep -E 'copied|kept|stuck|way back to|since' "$B/out"; show
echo "    copies that hold what was paid under N: $(grep -rl 'three weeks' "$B"/data.* 2>/dev/null | sed "s#$B/##" | tr '\n' ' ')(none if blank)"
rm "$B/state/land-crashes"; w="$(way)"; bash -c "$w"; echo "    the printed way back, run: exit $?"; show
echo "    in the data root now: $(grep -c 'three weeks' "$B/data/projects/acct/answers.txt") line(s) of N's weeks; campaigns: $(ls "$B/data/projects/acct/campaigns" | tr '\n' ' ')"
rm -rf "$B"; cp -a "$B.mid" "$B"
echo; echo "== B: the same, M lands whole with --reset and comes up healthy (the row was mended meanwhile)"
dep M --reset; grep -E 'copied|kept|before its last|way back to' "$B/out"; show
echo "    copies that hold what was paid under N: $(grep -rl 'three weeks' "$B"/data* 2>/dev/null | sed "s#$B/##" | tr '\n' ' ')"
rm -rf "$B"; cp -a "$B.mid" "$B"; rm "$B/state/red"
echo; echo "== C: as B, but the row is mended BEFORE the deploy starts"
dep M --reset; grep -E 'copied|kept|before its last|way back to' "$B/out"; show
echo "    copies that hold what was paid under N: $(grep -rl 'three weeks' "$B"/data* 2>/dev/null | sed "s#$B/##" | tr '\n' ' ')"
rm -rf "$B.mid"

source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== a second deploy (N2) is typed in another shell while the first (N) lands the root, services stopped, lock held"
cat > "$B/state/land-hook" <<H
source "$LAB/lib.sh"; B="$B"; boxenv; touch "$B/state/lock-held"
env -u UPDATE_HANDED -u TARGET -u NEW_RELEASE -u RELEASE bash "\$B/app/current/deploy-linux/update.sh" N2 > "\$B/out2" 2>&1; echo "    [second deploy: exit \$?]" > "\$B/out2.rc"
ls "\$B/app/releases" > "\$B/after2"; rm "$B/state/lock-held"
H
dep N
cat "$B/out2.rc"; sed 's/\x1b\[[0-9;]*m//g' "$B/out2" | sed 's/^/    second | /' | cut -c1-260
echo "    releases on disk right after the second: $(tr '\n' ' ' < "$B/after2")"
sed 's/^/    first  | /' "$B/out" | cut -c1-260; show; sed 's/^/    log: /' "$B/state/log"

source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== two deploys overlap: while the first (N) builds, a second one (N2) is started in another shell and runs to its end"
cat > "$B/hook.sh" <<H
source "$LAB/lib.sh"; B="$B"; boxenv
env -u UPDATE_HANDED -u TARGET -u NEW_RELEASE bash "\$B/app/current/deploy-linux/update.sh" N2 > "\$B/out2" 2>&1; echo "    [second deploy: exit \$?]" > "\$B/out2.rc"
ls "\$B/app/releases" > "\$B/after2"
H
export NPM_HOOK="$B/hook.sh"; dep N; unset NPM_HOOK
cat "$B/out2.rc"; sed 's/\x1b\[[0-9;]*m//g' "$B/out2" | grep -E '✗|✓ (app|current|the data)' | sed 's/^/    second | /' | cut -c1-230
echo "    releases on disk right after the second: $(tr '\n' ' ' < "$B/after2")"
sed 's/^/    first  | /' "$B/out" | cut -c1-230; show; grep -E 'start|stop' "$B/state/log" | sed 's/^/    log: /'

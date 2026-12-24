source "$(dirname "$0")/lib.sh"
for spec in n:152 o:152; do v="${spec%%:*}"; line="${spec#*:}"; [[ $v == o ]] && line="$(grep -n 'sync -f' "$LAB_BASE/deploy-linux/update.sh" | cut -d: -f1)"
B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )  (killed before line $line, the copy written and not yet renamed)"
export BASH_ENV="$LAB/killer.sh" KILL_LINE="$line"; dep N; unset BASH_ENV KILL_LINE; cat "$B/state/killed"; show
echo "== the operator goes on with the release of the same landing key (S), twice"; dep S; dep S2; show; ls "$B/data.before-update.new/projects/acct" 2>/dev/null
done

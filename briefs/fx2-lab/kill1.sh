# one box: O -> N landed healthy (its copy stands); then N -> M is killed at each line given
source "$(dirname "$0")/lib.sh"
B="$LAB/$1"; shift
if [[ ! -d "$B.snap" ]]; then mkbox "$B" new >/dev/null 2>&1; dep N; echo "paid for while N served" >> "$B/data/projects/acct/answers.txt"; echo p > "$B/data/projects/acct/cache.txt"; rm -f "$B/state/violations"; snap; show; fi
copies() { for d in "$B"/data.before-update*; do [[ -d "$d" ]] || continue; printf '%s[%s,%s,%s] ' "$(basename "$d" | sed -E 's/data\.before-update/C/; s/20[0-9T]+Z-/~/')" "$(cat "$d/jobs/.landed-schema" 2>/dev/null)" "$( [[ -f "$d/HALF" ]] && echo HALF || echo whole )" "$(grep -c 'paid for while N' "$d/projects/acct/answers.txt" 2>/dev/null)"; done; }
state() { local c; c="$(readlink -f "$B/app/current")"; printf '%s cur=%s%s root=%s%s paid=%s rel=%s copies=%s%s' "$( [[ -f "$B/state/units/pp.active" ]] && echo up || echo DOWN )" "$(sed -n 's/^NAME=//p' "$c/venv/stub.env" 2>/dev/null)" "$( [[ -d "$c" ]] || echo '(MISSING)')" "$(cat "$B/data/jobs/.landed-schema" 2>/dev/null)" "$( [[ -f "$B/data/HALF" ]] && echo '(HALF)')" "$(grep -c 'paid for while N' "$B/data/projects/acct/answers.txt" 2>/dev/null)" "$(for r in "$B"/app/releases/*/; do printf '%s,' "$(sed -n 's/^NAME=//p' "$r/venv/stub.env" 2>/dev/null)"; done)" "$(copies)" "$( [[ -f "$B/state/violations" ]] && echo " !! $(sort -u "$B/state/violations" | tr '\n' ';')")"; }
for spec in "$@"; do
  line="${spec%%:*}"; flag=""; [[ "$spec" == *:* ]] && flag="${spec#*:}"
  back; boxenv; [[ -z "$flag" ]] || touch "$B/state/$flag"
  export BASH_ENV="$LAB/killer.sh" KILL_LINE="$line"; dep M >/dev/null 2>&1; unset BASH_ENV KILL_LINE
  [[ -z "$flag" ]] || rm -f "$B/state/$flag"
  echo "L$spec $(cat "$B/state/killed" 2>/dev/null || echo 'NOT HIT') "
  echo "   after the kill : $(state)"
  rm -rf "$B.k"; cp -a "$B" "$B.k"
  dep M > "$B/rc"; echo "   re-run M       : $(sed 's/.*-> //' "$B/rc"); $(state)"; [[ "$(cat "$B/rc")" == *"exit 0"* ]] || grep '✗' "$B/out" | cut -c1-160 | sed 's/^/        /'
  rm -rf "$B"; cp -a "$B.k" "$B"; rm -f "$B/state/violations"
  touch "$B/state/dry-refuses"; dep M > "$B/rc"; rm "$B/state/dry-refuses"; w="$(way)"
  if [[ -n "$w" ]]; then bash -c "$w" >/dev/null 2>"$B/wayerr"; echo "   refused, way run: $(sed 's/.*-> //' "$B/rc"), way exit $?; $(state)"; else echo "   refused, no way : $(sed 's/.*-> //' "$B/rc"); $(state)"; fi
  rm -rf "$B.k"
done

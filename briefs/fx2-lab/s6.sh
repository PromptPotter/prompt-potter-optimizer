source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== red N stands on O's copy, still red when M comes; M's landing crashes; a reboot starts N and heals the row"
touch "$B/state/red"; dep N
echo "paid for in the three weeks N served" >> "$B/data/projects/acct/answers.txt"
touch "$B/state/land-crashes"; dep M; rm "$B/state/land-crashes" "$B/state/red"
sudo systemctl start pp; echo "    [reboot: pp started]"; show; rm -f "$B/state/violations"
echo "== the operator runs the deploy of M again"
dep M; grep -E '✗ (not|the|or)|✓ (the|app)|copied|kept|before its last' "$B/out"; show
for d in "$B"/data.before-update*; do echo "    $(basename "$d"): $( [[ -f "$d/HALF" ]] && echo "HALF LANDED BY $(cat "$d/HALF")" || echo whole ), key $(cat "$d/jobs/.landed-schema"), paid cache $( [[ -f "$d/projects/acct/cache.txt" ]] && echo there || echo gone)"; done

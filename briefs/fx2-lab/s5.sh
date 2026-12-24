source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
echo "== red N stands on O's copy; M's landing crashes; the box is rebooted (the enabled unit starts what current names)"
touch "$B/state/red"; dep N; rm "$B/state/red"
echo "paid for in the three weeks N served" >> "$B/data/projects/acct/answers.txt"
touch "$B/state/land-crashes"; dep M; rm "$B/state/land-crashes"
sudo systemctl start pp; echo "    [reboot: pp started]"; show
rm -f "$B/state/violations"
echo "== the operator runs the deploy of M again"
dep M; grep -E '✗|✓ (the|app)|copied|kept|before its last|way back to' "$B/out"; show
for d in "$B"/data.before-update*; do echo "    $(basename "$d"): $( [[ -f "$d/HALF" ]] && echo "HALF LANDED BY $(cat "$d/HALF")" || echo whole ), key $(cat "$d/jobs/.landed-schema")"; done

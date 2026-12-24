source "$(dirname "$0")/lib.sh"
B="$LAB/n"; back; boxenv
echo "== a box with the admin bot; N's landing crashes; the printed way back, run"
echo "unit of the bot" > "$B/state/units/pp-admin-bot.unit"; touch "$B/state/units/pp-admin-bot.active"
touch "$B/state/land-crashes"; dep N; rm "$B/state/land-crashes"; way | cut -c1-60; way | grep -o 'sudo systemctl start.*'; bash -c "$(way)"; echo "way exit $?"; show; ls "$B/state/units"; cat "$B/data/projects/acct/"*.txt
echo "== it lands; then the same commit again; then --reset on the same commit"
dep N; dep N; grep -E '✗|copied|nothing to land' "$B/out"; show
dep N --reset; grep -E '✗|copied|nothing to land|landed:' "$B/out"; show

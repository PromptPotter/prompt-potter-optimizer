#!/usr/bin/env bash
# TermNorm's live log in a window on the box's own display, so whoever is at the box sees it run:
#   ssh potter-box 'bash -s' < .claude/skills/potter-box/open-termnorm.sh
# TermNorm itself is `termnorm.service` (127.0.0.1:8000, started at boot). This starts, stops and pulls
# nothing: it writes the window's command and its login autostart, opens the window where none is open,
# and reports the unit and the checkout. Closing the window leaves TermNorm running.
set -u
T="$HOME/potter/TermNorm-excel"
LOG="$HOME/.local/bin/termnorm-log"
export XDG_RUNTIME_DIR=/run/user/$(id -u) WAYLAND_DISPLAY=wayland-0 DISPLAY=:0
export DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus

mkdir -p "$(dirname "$LOG")" "$HOME/.config/autostart"
cat >"$LOG" <<'EOF'
#!/usr/bin/env bash
printf '\033]0;TermNorm\007'
echo "TermNorm backend · termnorm.service at 127.0.0.1:8000 · closing this window leaves it running"
exec journalctl --follow --lines=40 --unit=termnorm --output=cat
EOF
chmod +x "$LOG"
cat >"$HOME/.config/autostart/termnorm-log.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=TermNorm log
Exec=ptyxis -- $LOG
X-GNOME-Autostart-enabled=true
EOF

if ! pgrep -f "[j]ournalctl --follow --lines=40 --unit=termnorm" >/dev/null; then
  setsid ptyxis -- "$LOG" >/dev/null 2>&1 </dev/null &
fi
echo "termnorm.service $(systemctl is-active termnorm), $(systemctl is-enabled termnorm), at $(git -C "$T" log --oneline -1)"

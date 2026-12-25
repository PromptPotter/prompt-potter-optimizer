#!/usr/bin/env bash
# Installs the admin bot as a systemd service (the operator-admin channel, docs/decisions.md § 0004).
# The bot long-polls Telegram OUTBOUND-ONLY and edits the local sign-in blocklist
# — it opens no inbound port. Idempotent: re-running refreshes + restarts.
set -euo pipefail

# --- config + knobs -----------------------------------------------------
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[[ -f "$HERE/deploy.config" ]] && source "$HERE/deploy.config"
source "$HERE/hardening.sh"
APP_NAME="${APP_NAME:-myapp}"
SERVICE_NAME="${SERVICE_NAME:-$APP_NAME}"
BOT_SERVICE_NAME="${BOT_SERVICE_NAME:-$SERVICE_NAME-admin-bot}"
ADMIN_BOT_MODULE="${ADMIN_BOT_MODULE:-myapp.presentation.admin_bot}"
INSTALL_DIR="${INSTALL_DIR:-$HOME/$APP_NAME/your-repo}"
RUN_USER="${RUN_USER:-$USER}"
# The data root, which the app's unit already carries (install-service.sh), REQUIRED. The bot reads AND
# writes the same identity tree, so its cwd, its write surface and `PROMPTPOTTER_HOME` are it: a bot on
# another root answers `/spend` with "No accounts on this install" over a populated box, and lands a
# `/block-email` in a tree the app never reads, replying success.
DATA_DIR="${DATA_DIR:-}"
# The app's ONE env file, which the bot reads itself as the app does (install-service.sh).
ENV_FILE="$INSTALL_DIR/.env"
# The box key install-service.sh makes, handed as the app's unit has it: `/delete-account` keeps what the
# free allowance paid under a fingerprint only this key makes, and without it keeps nothing.
BOX_KEY="${BOX_KEY:-/etc/$SERVICE_NAME/box.key}"
# THE BOT'S OWN env file, for what only the bot reads: the passphrase that authorizes inbound
# commands, and the briefing feed's URL and secret. Unset, the bot reads the app's file alone. The
# token and chat id stay in the app's file alone, because the API sends on the same bot; the unit
# loads this one into the bot's process, over the app's file (docs/decisions.md § 0004). systemd
# loads it as root, so on an SELinux box it lives under /etc (label `etc_t`).
BOT_ENV_FILE="${BOT_ENV_FILE:-}"
# ------------------------------------------------------------------------

say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!! \033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31mxx \033[0m %s\n' "$*" >&2; exit 1; }

CURRENT="$INSTALL_DIR/current"
[[ -x "$CURRENT/venv/bin/python" ]] || die "no release at $CURRENT — run install-service.sh first"
[[ -n "$DATA_DIR" ]] || die "DATA_DIR unset — the release layout needs a data root outside $INSTALL_DIR: set DATA_DIR in deploy.config"
[[ -f "$ENV_FILE" ]] || die "no env file at $ENV_FILE — run bootstrap.sh first"
sudo test -f "$BOX_KEY" || die "no box key at $BOX_KEY — run install-service.sh first"
[[ -z "$BOT_ENV_FILE" || -f "$BOT_ENV_FILE" ]] || die "no env file at $BOT_ENV_FILE — set BOT_ENV_FILE in deploy.config, or unset it"

# `=.` and not `=`: a key present but empty reads exactly like a key that was never set, and the
# bot's own check cannot tell the operator which of the two they did.
for key in ADMIN_BOT_TELEGRAM_TOKEN ADMIN_BOT_CHAT_ID; do
    grep -q "^$key=." "$ENV_FILE" \
        || die "$key not set in the app's $ENV_FILE — see deploy-linux/README.md § Admin bot"
done

if [[ -n "$BOT_ENV_FILE" ]]; then
    # The passphrase is the second factor on inbound commands, and only the bot reads it: a copy in
    # the API's environment turns a read of that process into command authority.
    grep -q '^ADMIN_BOT_PASSPHRASE=.' "$ENV_FILE" 2>/dev/null \
        && warn "ADMIN_BOT_PASSPHRASE is STILL in the app's $ENV_FILE. Delete that line and restart $SERVICE_NAME."
    # A token in both files is two homes: a re-issued one pasted into one leaves the other refused,
    # which is how a box once went ten days with every operator notice unheard.
    for key in ADMIN_BOT_TELEGRAM_TOKEN ADMIN_BOT_CHAT_ID; do
        sudo grep -q "^$key=" "$BOT_ENV_FILE" 2>/dev/null \
            && warn "$key is also in $BOT_ENV_FILE, over the app's. Delete it there; the bot reads the app's file."
    done
fi

# ADMIN_BOT_MODULE is the one knob whose default is a PLACEHOLDER (`myapp.…`), so a deploy that
# never set it installs a unit whose ExecStart cannot resolve. systemd reports that as
# "unavailable resources" and auto-restarts forever, naming neither the module nor the file to
# fix. Resolve it here, where the answer is one line in deploy.config.
"$CURRENT/venv/bin/python" -c "import $ADMIN_BOT_MODULE" \
    || die "ADMIN_BOT_MODULE=$ADMIN_BOT_MODULE does not import — set it in deploy-linux/deploy.config"

UNIT_FILE=/etc/systemd/system/$BOT_SERVICE_NAME.service
say "writing $UNIT_FILE (user=$RUN_USER)"

[[ ! -f "$UNIT_FILE" ]] || sudo cp -p "$UNIT_FILE" "$UNIT_FILE.prev"
sudo tee "$UNIT_FILE" >/dev/null <<EOF
[Unit]
Description=$APP_NAME admin bot (outbound-only operator-admin channel)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$RUN_USER
WorkingDirectory=$DATA_DIR
${BOT_ENV_FILE:+EnvironmentFile=$BOT_ENV_FILE}
Environment=PROMPTPOTTER_HOME=$DATA_DIR
Environment=PROMPTPOTTER_ENV_FILE=$ENV_FILE
LoadCredential=box.key:$BOX_KEY
Environment=BOX_KEY_FILE=%d/box.key
ExecStart=$CURRENT/venv/bin/python -m $ADMIN_BOT_MODULE
Restart=on-failure
RestartSec=5s
$(unit_hardening "$DATA_DIR")

[Install]
WantedBy=multi-user.target
EOF

say "reloading systemd, enabling + starting $BOT_SERVICE_NAME.service"
sudo systemctl daemon-reload
sudo systemctl enable "$BOT_SERVICE_NAME.service"
sudo systemctl restart "$BOT_SERVICE_NAME.service"

sleep 2
if systemctl is-active --quiet "$BOT_SERVICE_NAME.service"; then
    say "bot is running (outbound-only; no new listening port by design)"
else
    die "bot failed to start — see: journalctl -u $BOT_SERVICE_NAME -e"
fi

printf '\n\033[1;32madmin bot installed.\033[0m\n\n'
cat <<EOF
useful commands:
  systemctl status $BOT_SERVICE_NAME        # is it running?
  journalctl -u $BOT_SERVICE_NAME -f        # live logs
  sudo systemctl restart $BOT_SERVICE_NAME  # after rotating the token

now message your bot:
  /blocked
  /block-email someone@example.com
EOF

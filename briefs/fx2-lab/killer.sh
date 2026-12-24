# BASH_ENV: kills the handed update.sh before the command on line $KILL_LINE
if [[ -n "${KILL_LINE:-}" && "$0" == */update.sh && -n "${UPDATE_HANDED:-}" ]]; then
  set -T
  trap '[[ "$LINENO" == "$KILL_LINE" && "${BASH_SOURCE[0]}" == */update.sh ]] && { echo "KILLED before line $LINENO: ${BASH_COMMAND:0:70}" >> "$BOX_STATE/killed"; kill -9 $$; }; true' DEBUG
fi

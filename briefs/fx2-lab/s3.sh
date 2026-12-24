source "$(dirname "$0")/lib.sh"
for v in n o; do B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
cfg="$B/app/deploy-linux/deploy.config"; cp "$cfg" "$B/cfg.keep"
run() { bash "$B/app/deploy-linux/update.sh" "$@" > "$B/out" 2>&1; echo "    exit $?; it printed $(wc -l < "$B/out") line(s):"; sed 's/\x1b\[[0-9;]*m//g; s/^/      | /' "$B/out"; }
echo "== no deploy.config (the first thing the preflight is there for)"; rm "$cfg"; run
echo "== INSTALL_DIR that does not exist"; sed "s#^INSTALL_DIR=.*#INSTALL_DIR=/srv/typo/app#" "$B/cfg.keep" > "$cfg"; run
echo "== DATA_DIR whose parent does not exist (an unmounted volume)"; sed "s#^DATA_DIR=.*#DATA_DIR=/mnt/gone/pp/data#" "$B/cfg.keep" > "$cfg"; run
cp "$B/cfg.keep" "$cfg"
echo "== a box bootstrapped, its service never installed: no unit, no current"; rm "$B/state/units/pp.unit" "$B/state/units/pp.active" "$B/app/current"; run
cmd="$(way)"; if [[ -n "$cmd" ]]; then echo "    the printed command, run:"; bash -c "$cmd" 2>&1 | sed 's/^/      | /'; ls -la "$B/app/current"; readlink -f "$B/app/current" || echo "      current is a link to itself: readlink -f fails"; fi
done

source "$(dirname "$0")/lib.sh"
for v in n o; do B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
touch "$B/state/live-run"; r="$(readlink -f "$B/app/current")"; echo "== a paid run is live; it executes from $(basename "$r"); deploy of S, same landing key"
dep S; grep -E '✗|held|nothing to land|app up' "$B/out"; [[ -d "$r" ]] && echo "    the run's release is on disk" || echo "    THE RUN'S RELEASE IS GONE: $(basename "$r")"
done
printf 'export TERMNORM_TOKEN=abc\n' > "$LAB/env.t"; source "$LAB/n/app/deploy-linux/brand-env.sh"; echo "read_env_kv on 'export TERMNORM_TOKEN=abc' answers: [$(read_env_kv "$LAB/env.t" TERMNORM_TOKEN)]"

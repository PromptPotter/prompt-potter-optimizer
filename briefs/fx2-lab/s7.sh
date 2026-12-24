source "$(dirname "$0")/lib.sh"
v="$1"; B="$LAB/$v"; back; boxenv
echo "################ $( [[ $v == n ]] && echo NEW || echo BASE )"
touch "$B/state/land-crashes"; dep N; rm "$B/state/land-crashes"; show
echo "== a re-run while the app is down, with a typo in the tag"; dep v9.9.9; sed 's/^/    | /' "$B/out"
echo "== a re-run while the app is down and origin does not answer"; mv "$B/origin" "$B/origin.away"; dep N; sed 's/^/    | /' "$B/out" | cut -c1-200; mv "$B/origin.away" "$B/origin"
echo "== a re-run while the app is down, of a commit without deploy-linux (an old tag)"
( cd "$B/origin" && git checkout -q --orphan old && git rm -rqf . && echo x > a && git add a && git commit -qm old && git tag -f OLD >/dev/null && git checkout -q main ); dep OLD; sed 's/^/    | /' "$B/out" | cut -c1-200

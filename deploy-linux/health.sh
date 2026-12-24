#!/usr/bin/env bash
# health.sh — the one answer to "is it serving yet?", sourced by every deploy
# script. Defines a function and touches nothing else.

# A service that is STARTING is neither up nor down (uvicorn needs a few seconds to
# bind), so this polls to a deadline: "did it come up", never "was it up at this
# instant". A dead service still reports within the deadline.
#
#   wait_healthy <url> [seconds] [header]   -> 0 as soon as it answers, 1 at the deadline
#
# A header (a backend's `Authorization: Bearer …`) reaches curl through a file descriptor, never its
# argv, so no other process on the box reads it.
#
# The bound is ELAPSED time, not a number of attempts. Counting attempts reads the
# same until curl is slow: a refused connection returns at once, but a port that
# silently drops packets costs the full `--max-time`, so an attempt counter of 30
# meant thirty *attempts* — around three minutes, not thirty seconds. One in-flight
# attempt can still overshoot by up to `--max-time`.
#
# Every non-zero return sits inside an `if`, so this is safe under `set -e`.
wait_healthy() {
    local url="$1" deadline=$(( SECONDS + ${2:-30} )) header="${3:-}"
    while :; do
        if curl -fsS --max-time 5 -H @<(printf '%s\n' "$header") "$url" >/dev/null 2>&1; then return 0; fi
        if [ "$SECONDS" -ge "$deadline" ]; then return 1; fi
        sleep 1
    done
}

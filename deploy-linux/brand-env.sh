#!/usr/bin/env bash
# Sourced by bootstrap.sh and update.sh — the two scripts that write `.env` or
# rebuild the webapp. Turns deploy.config's brand block into environment:
#
#   brand_write_env <envfile>   the engine's copy, the unit's public origin with it (settings.Settings reads .env)
#   brand_export_webapp         VITE_* exported for `npm run build`
#
# Both surfaces read ONE declaration, so a fork cannot brand half the install.
# An unset deploy.config value is never written or exported, which is what
# leaves the upstream default in place instead of blanking it.
#
# Full map + what must never be renamed: README.md § Running it under your own name — which is
# a DRAFT: these functions are exercised, but no deploy has yet run through them.

# The line that sets KEY, as the app's dotenv reader takes it: `export` before it, spaces around the `=`.
_env_line() { printf '^[[:space:]]*(export[[:space:]]+)?%s[[:space:]]*=[[:space:]]*' "$1"; }

# idempotent KEY=VALUE in a .env-style file: replace the line if present, append if not.
set_env_kv() {
    local file="$1" key="$2" val="$3"
    if grep -qE "$(_env_line "$key")" "$file" 2>/dev/null; then
        # The script on stdin: an argument stands in the process list, and the value may be a key.
        printf '%s\n' "s|$(_env_line "$key").*|\1${key}=${val}|" | sed -i -E -f - "$file"
    else
        printf '%s=%s\n' "$key" "$val" >>"$file"
    fi
}

# One KEY's value as the app reads it (the last line wins; quotes and a trailing comment go), or empty.
read_env_kv() {
    sed -nE "s/$(_env_line "$2")//p" "$1" 2>/dev/null | tail -n 1 \
        | sed -E "s/^(['\"])(.*)\1[[:space:]]*(#.*)?\$/\2/; t; s/(^|[[:space:]]+)#.*//; s/[[:space:]]+\$//"
}

# The engine's three: terminal prose, the API service title, the docs link; and the unit's own
# public address, PUBLIC_ORIGIN, the one host the MCP door admits. A PUBLIC_HOSTNAME that is not a
# bare host (`settings.py::_ORIGIN`: no scheme, slash, underscore, port or space) refuses before a write.
brand_write_env() {
    local envfile="$1" name
    if [[ -n "${PUBLIC_HOSTNAME:-}" && ! "$PUBLIC_HOSTNAME" =~ ^[A-Za-z0-9.-]+$ ]]; then
        echo "deploy.config: PUBLIC_HOSTNAME='$PUBLIC_HOSTNAME' is not a bare host name (like app.example.com)" >&2
        return 1
    fi
    for name in BRAND_SHORT_NAME BRAND_SERVICE_NAME; do
        [[ -n "${!name:-}" ]] && set_env_kv "$envfile" "$name" "${!name}"
    done
    [[ -n "${DOCS_URL:-}" ]] && set_env_kv "$envfile" BRAND_DOCS_URL "$DOCS_URL"
    [[ -n "${PUBLIC_HOSTNAME:-}" ]] && set_env_kv "$envfile" PUBLIC_ORIGIN "https://$PUBLIC_HOSTNAME"
    return 0
}

# The webapp's, inlined at build time by Vite (`webapp/lib/brand.ts`).
# MARKETING_URL is deliberately export-if-SET rather than export-if-NON-EMPTY:
# the empty string is a meaningful value there — it drops the login showcase.
brand_export_webapp() {
    local pair from to
    for pair in \
        BRAND_NAME:VITE_BRAND_NAME \
        BRAND_SHORT_NAME:VITE_BRAND_SHORT_NAME \
        BRAND_DESCRIPTION:VITE_BRAND_DESCRIPTION \
        PUBLISHER_NAME:VITE_PUBLISHER_NAME \
        PUBLISHER_URL:VITE_PUBLISHER_URL \
        MARKETING_TITLE:VITE_MARKETING_TITLE \
        MARKETING_TAGLINE:VITE_MARKETING_TAGLINE \
        SUPPORT_URL:VITE_SUPPORT_URL \
        TERMS_URL:VITE_TERMS_URL \
        PRIVACY_URL:VITE_PRIVACY_URL \
        IMPRINT_URL:VITE_IMPRINT_URL \
        LICENSE_URL:VITE_LICENSE
    do
        from="${pair%%:*}"; to="${pair##*:}"
        [[ -n "${!from:-}" ]] && export "$to=${!from}"
    done
    [[ -n "${MARKETING_URL+set}" ]] && export VITE_MARKETING_URL="$MARKETING_URL"
    export VITE_BRAND_URL="${BRAND_URL:-https://${PUBLIC_HOSTNAME:-app.example.com}}"
    return 0
}

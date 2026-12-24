#!/bin/sh
# count.sh [webapp dir]: lines of the web app's own ts, tsx and css, by folder. Generated files, tests and builds are
# left out. Run it at your base and at your tip.
cd "${1:-webapp}" || exit 1
lines() { find "$@" -type f \( -name '*.ts' -o -name '*.tsx' -o -name '*.css' \) ! -name '*.generated.*' ! -path '*/__tests__/*' ! -path '*/test-utils/*' ! -name 'test-fixtures.ts' -exec cat {} + 2>/dev/null | wc -l; }
for d in app components/* lib; do [ -d "$d" ] && printf '%7d  %s\n' "$(lines "$d")" "$d"; done | sort -rn
printf '%7d  all\n' "$(lines app components lib)"
printf '%7d  files\n' "$(find app components lib -type f \( -name '*.ts' -o -name '*.tsx' -o -name '*.css' \) ! -name '*.generated.*' ! -path '*/__tests__/*' | wc -l)"

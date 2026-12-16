#!/bin/bash
# The oracle: the row's gold as the answer. Harbor uploads `solution/` for the oracle agent alone.
mkdir -p /logs/artifacts
cat > /logs/artifacts/answer.txt <<'PROMPTPOTTER_GOLD'
{gold}
PROMPTPOTTER_GOLD

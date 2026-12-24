# us1: the stage on a cloud machine

Point 1 holds: every command of `stage/README.md` works word for word on this machine. The pictures arrive one by one.

From the checkout's root: the pinned uv 0.11.21, `uv sync --locked --all-extras` (7 s), `(cd webapp && npm ci && npm run build)` (build 2 s),
`.venv/bin/python -X utf8 briefs/stage/stage.py lay /tmp/stage` (42 s, five scenes), `... serve /tmp/stage --port 8021 --live` (8 s, 300 MB, and 220 MB for each live run),
`node briefs/stage/shoot.mjs --base http://127.0.0.1:8021 --out /tmp/pictures` (38 s).

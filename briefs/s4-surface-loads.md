# s4-surface-loads: a page load spawns no git, and a hidden tab holds no streams

**BASE:** `5cecb61d3` (release/next). `common.md` binds you; where it differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** ship the root, never the patch. API `no-store` stays; no read on a clock; one server process.

**SPEC:** an investigation of slow browser loads on 12-10. Quote the lines again at BASE.

## Links
1. **`/health` spawns git on every page load.**
   - `CriticalAlertBanner.tsx:26` reads `/health`, which runs `rev-parse`, copies the index, then `add -A --
     webapp` and `write-tree` (`application/health.py:168-178`). That is 0.12–1.0 s per call, and on an HTTP/1.1
     desk it holds a connection.
   - `webapp/lib/CLAUDE.md` says only the About tab reads `/health`, so one side is stale: decide which.
   - Root: the built-webapp freshness answer is kept, keyed by the stat of the git index and of
     `build-source.json`, and recomputed only when either moves. Or the banner reads a cheaper door, if that is
     the stale side.
   - **Prove:** a page load spawns no git process when nothing moved; touching a `webapp/` source flips the
     answer.
2. **Three tabs starve the desk's connections.**
   - Each tab holds two SSE streams, and Chrome allows six HTTP/1.1 connections per origin. With 3 tabs open,
     tab 3's last reads never finished; tab 4's `GET /` timed out at 20 s.
   - Root: a hidden tab closes its streams (`document.visibilitychange`) and reopens them when shown. The version
     compare (`read-cache.ts:431-437`) catches whatever moved meanwhile.
   - Ask too: whether the two streams can be one.
   - **Prove:** a vitest on the hide/show cycle, plus four tabs loading on the desk server.

## Owns
- `promptpotter/application/health.py`, `promptpotter/presentation/api/` health route, `webapp/` (lib, the
  banner, the stream hooks), `webapp/lib/CLAUDE.md`.
- § 14 rows.
- **Never** `promptpotter/infrastructure/store/`, `promptpotter/domain/` (s3 owns them), or `scripts/` and
  `.github/` (g6 owns them).

## Proof
- `gate.py --changed`, and the full gate at the tip.
- `npm run build` clean.

**Push:** `arc/s4-surface-loads`. **Report** (`out/s4-surface-loads-report`, ≤300 words): links as +/−; the
measurements; Rows closed; Rows to file; Symptoms.

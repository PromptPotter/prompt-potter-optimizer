# r20b-edge-review-fixes: the review's findings on r20, fixed on its two links (R20)

## House rules
**Model: Opus.** `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** no wipe, no step,
no key move; **no xdist, no WSL gate**; the co-author line names the model you run as.
**BASE:** `origin/wip/r20-edge-reads-once` (tip `600e3bb53`: link 1 `fc98af644`, link 2 on top) **rebased onto
`origin/release/next`**: `git checkout -B work origin/wip/r20-edge-reads-once && git rebase origin/release/next`.
The one expected conflict is `CHANGELOG.md` § Unreleased (adjacent lines: keep both sides). Never merge a
generated hunk: take release/next's side and regenerate (`PYTHONPATH=. python scripts/build_specs.py`,
`scripts/build_ts_types.py`, `scripts/complexity_ledger.py --rebaseline`). Push to `arc/r20b-edge-review-fixes`:
two commits, link 1 and link 2, each fix folded into its link (rebuild with `git reset --soft`; no interactive
rebase); link 2's subject is `refactor(config): …`, never `wip:`. No fix-of-fix commit reaches the arc.
**DECIDED (orchestrator, 12-12): the surface-ledger raise is allowed.** `settings_env` 31 → 32 and the
`package_lines` rise are link 2's own (`PUBLIC_ORIGIN` replaces a CORS key standing in for the host): run
`complexity_ledger.py --rebaseline` in link 2 and put that reason in its commit body.
**WAITS-ON (each false one stops you):** `git grep -q "PUBLIC_ORIGIN" -- promptpotter/config/settings.py` and
`git grep -q "def _mcp_door" -- promptpotter/application/health.py` on your rebased tree;
`git grep -q "def holding_a_landing_to" -- promptpotter/application/jobs/registry.py` (r18b is in your base).
**ROOT (R20):** the edge reads each outside fact once, and reports what it read. R20 stays PARTLY, 1 row;
this chain spawns no row.
**Owns:** r20's file set (`git diff --name-only origin/main...origin/wip/r20-edge-reads-once`), plus
`promptpotter/application/health.py::_recorded` and its facts, `promptpotter/main.py`'s boot banner lines,
`deploy-linux/brand-env.sh::brand_write_env`, and `tests/edges/test_sealing.py`. Nothing else. `update.sh` is
read, never edited (r18b just reshaped it).

## The fixes

1. **`application/health.py::_recorded`: a standing that changed its words is filed.** Today a reading is filed
   only when its state changes, and `unverified` is never filed, so the served health (`/api/v1/health`,
   `health.verdict`, the admin bot's briefing) keeps `held "admits <old host>"` after the host is corrected, and
   keeps `held` after `PUBLIC_ORIGIN` is removed while the door answers 421. Root, for every probe, not a
   `door:mcp` special case: a reading is filed where its state OR its `said` differs from the last filed one,
   and a probe whose fact is configuration (no outside call: say how the def knows, by the probe's own
   declaration, not a name list in `_recorded`) files its `unverified` too. Facts: host corrected → the served
   row says the new host; origin removed → the served row is `unverified`. Check every other probe's `said` for
   a value that changes each read (a timestamp, a count): such a probe must not file a line per read; say what
   you found per probe.
2. **`main.py` boot banner: an `unverified` row that carries a fix is printed at boot**, beside the `broken`
   rows, so a box with no `PUBLIC_HOSTNAME` does not start silently with a door that answers 421. One fact.
3. **`config/settings.py::public_host` / `_exact_origins`: an explicit default port is refused** at settings
   load (`https://host:443`, `http://host:80`), named: clients send `Host: host`, so admitting `host:443`
   answers 421 to everyone while health reads `held`. One rule row per scheme.
4. **`deploy-linux/brand-env.sh::brand_write_env` refuses a `PUBLIC_HOSTNAME` the settings would refuse**
   (a scheme, a slash, an underscore, a port, whitespace) and returns 1 before it writes, so
   `build_webapp || roll_back` catches it before the services stop. `bash -n` on the script; say which shapes
   you tested by sourcing the function with stand-in values.
5. **`tests/rules/test_sealing.py`:** the subprocess import fact proves nothing (green at base; a checkout never
   reaches `os_user_dir` at import) and spawns in the rules tier. Replace it: with `Path.home` patched to raise,
   importing settings and reading `key_path` with `BOX_KEY_FILE` set both work; a second row shows
   `desk_key_file()` raising a named error (not a bare `RuntimeError` from `Path.home`) where no home exists and
   no override is set. The fact that patches `settings` and reads the per-user directory moves to
   `tests/edges/test_sealing.py`.
6. **CHANGELOG § Unreleased › Changed** (one plain line, if link 2's does not already say it): the MCP door
   needs `PUBLIC_ORIGIN`; `deploy-linux/update.sh` writes it from `deploy.config`'s `PUBLIC_HOSTNAME`; without
   it the door answers 421 and `health` says so.

## Proof
`python scripts/gate.py` whole at your tip (surface-ledger green on the raised baseline);
`python scripts/gate.py --against origin/release/next` (every leg UNMOVED). `landing_key.json` byte-equal to
release/next's (`f07af957b0466967`); behaviour keys unmoved.

## Report (`out/r20b-edge-review-fixes-report`)
First line: done or where you stopped. Then each numbered fix → file, def, fact, red-before/green-after; per
probe, whether its `said` is stable across reads; the two baseline rows old → new; what the operator sets on
the desk and on the box, as pasteable lines; +added / −deleted per link; Symptoms.

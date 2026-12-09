# g3-schedule: the gate runs every check as soon as memory holds it, with no hold and no foreign timeout

**BASE:** `a15038b00` (release/next with g1-gate-split, g2-leg-store and t1-test-tiers landed). `common.md` binds you;
where it differs, this brief wins.
**SPEC:** this brief; its facts were measured on the desk at `65f69db7e` (re-read each at BASE). The third gate
chain, after the split and the leg store.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

The desk's full gate after G2: 32 checks, 1,430 s wall, 2,292 s of checks, 16 cores, 5.9 GB free. Its two longest
checks ran in series: offline-run 702 s, then walk-world 66 s, playwright 294 s, and pytest 602 s, which ended last,
so it started about 830 s in. pytest reads nothing the legs build. It waited on `graph.py::schedule`'s
`holding()`: while a `started` check (playwright) waits on its producers, only those producers may start, so its box
is empty when its servers boot. That hold exists for one reason: Playwright's `webServer` start
(`playwright.config.ts::server`, `timeout: 120_000`) trips under the desk's load, which is a foreign timeout,
not a defect. Under it, `Check.started`, `watch_start`, the `cores()` override, and "behind a running timed check
it waits out that check" are all its rails.

The memory rule double-counts: `free_mb()` already excludes what running checks use, and `over` adds every
running check's whole cap on top (served-values reserves 2,282 MB for a 203 MB peak since G2 made it a reader).
`Check.slots` is a measured cpu/wall per check. Whether the desk is ever core-bound is unmeasured; the
cpu/wall column of the log above sums to about 26 over the whole gate, never all at once.

Playwright is one worker (`playwright.config.ts`: `fullyParallel: false`, `workers: 1`). By its durations
report, `touch` was 82 tests in 260 s, `cold` 18 in 125 s, `walk` 6 in 22 s. `e2e/README.md` states `touch` and `walk` issue no
write. But `walk/account.spec.ts` and `walk/login.spec.ts` POST: read both before trusting the README.

## The shape (links are yours to cut, one decision each)

1. **One starter for the e2e servers, outside Playwright.** The gate starts `e2e/serve.mjs` for the projects it
   asks, waits on health with no timeout of its own beyond the check's, and hands Playwright their URLs.
   `PP_E2E_BASE_URL` is the door for walk; cold gets the same one. `npm run e2e` goes through that same starter,
   so a human run and the gate start servers one way. Playwright's `webServer` goes, and so does
   `gatehouse/e2e.py::e2e_served` as a start probe.
2. **The schedule has no hold.** `Check.started`, `holding()`, `chains`, `watch_start`, and the timed-check
   `break` go. A check starts once its producers are done and memory holds it.
3. **Memory is counted once.** Reserve a running check's headroom (its cap less what it uses now), not its whole
   cap on top of a reading that already excludes its use. State the rule in `schedule`'s docstring. If you can
   show the desk and the cloud box never go core-bound with `slots` gone (the gate's own cpu/wall column, summed
   over the checks that overlap), delete `slots`, `CORES` and the cpu/wall re-measure comment. Otherwise keep
   `slots`, state the measurement that keeps it, and file the row.
4. **Playwright's read-only projects run on several workers.** `walk` and `touch` are `fullyParallel` at a width
   from the box. `cold` stays serial: its server is stateful (`PP_E2E_RESET`). A walk spec that writes either
   moves to a serial project or gets a home of its own. Decide from what each POST changes, and say which.
5. **The log says when each check started.** Each verdict line carries its start offset from the gate's
   start, so a schedule is read off the log, never off file times.

## Owns
`scripts/gatehouse/graph.py` (`Check`, `schedule`, the verdict line), `scripts/gatehouse/e2e.py`,
`scripts/processes.py` (`free_mb` and metering, only as the schedule needs), `webapp/playwright.config.ts`,
`webapp/e2e/serve.mjs`, `webapp/e2e/harness.ts` and `webapp/e2e/world.ts` (only where the starter moves),
`webapp/e2e/README.md`, `webapp/package.json` (`scripts` only), `tests/test_gate.py`, and the § 14 rows of
`code-debt-cleanup.md` this closes.
**Never touch:** `promptpotter/`, `scripts/offline_run.py` and `scripts/gatehouse/offline_legs.py`
(`wb1-electionb` and `s2-holders` are editing the leg build), and `tests/` outside `test_gate.py`. The same goes
for `promptpotter/infrastructure/dataset_hub.py`, `loaders.py` and `connectors/harbor.py`, which `n100-nemo-gym`
is editing.

## Proof
- **Probe:** `git grep -cE "holding\(|started=|watch_start|webServer" -- scripts/gatehouse/*.py webapp/playwright.config.ts == 0`.
- **Full gate on the cloud box at BASE and at the tip.** Report the wall, and each check's start and end
  read off the new log lines. pytest starts in the first seconds.
- **Playwright before and after, per project,** from `test-results/durations.json`. Run it twice at the tip,
  both runs green, since a race between workers shows as a flake.
- **`npm run e2e` from `webapp/` starts its servers and walks green,** with no gate around it.
- **equals-main per `common.md`:** a gate-only change, so every leg, digest and the key file stay unmoved.

**Push:** `arc/g3-schedule`. **Report** (`out/g3-schedule-report`, ≤400 words), with these sections:
- links as +/−;
- gate wall before and after;
- pytest's start offset before and after;
- Playwright per project before and after;
- the `slots` decision with its number;
- the walk writers and where each went;
- Rows closed; Rows to file; Symptoms.

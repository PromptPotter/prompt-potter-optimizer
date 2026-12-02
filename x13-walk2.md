# x13-walk2: the walk is read from what its lines file; nothing holds it in memory beside them

BASE: `origin/arc/x13-walk` (`b276c3caf`, six commits on `8d5ad6a51`), rebased first onto `origin/release/next`
(`b01298c65`). SPEC: `x13-walk.md` on this branch (the walk brief), its report
(`git show origin/out/x13-walk-report:report.md`), and `common.md`.

## Why
x13-walk files the walk as a subject: each line names its walk and draw, the close states `caught`, and
`WalkRead.cells` is the walk's ordered ask. Every decision is UNMOVED. But `package_lines` went +100 against an
estimate of -6, because the walk is still held a second time in memory: `bench/cycle.py::ArmWalk` and
`RoundContext.asked`/`walked` keep what the filed fact now says. Two holders of one fact is the shape this arc
exists to end, so the walk lands only once its in-memory holder is gone.

## Yours
1. **Rebase** the six commits onto `origin/release/next` `b01298c65`. That tip landed two chains:
   - x13-world: the offline world bills OpenRouter by its own arithmetic, with a new leg `potter/unpriced/`.
   - x13-stop: `StopSpend.counted_words`; `DashboardFacts.stop_reason` deleted; `DashboardFold._ended`.

   The shared files are `domain/dashboard_fold.py`, `domain/dashboard_rows.py`, `scripts/offline_run.py` and
   `tests/test_world_edges.py`. Keep both sides. Regenerate `behaviour_keys.json` and the generated webapp files
   at your tip.
2. **Census at the rebased base.** Every def that holds a walk's asked, walked or drawn cells, or its count,
   outside the filed lines is yours. Start from `ArmWalk`, `RoundContext.asked`, `RoundContext.walked`, then add
   whatever `git grep -nE "ArmWalk|\.asked\b|\.walked\b"` finds. Each reader reads the walk off the fold of the
   filed lines (`StandingRounds.walks`, `WalkRead`). A holder that must stay is reported with evidence, e.g. a
   value needed before its line can be filed. Never leave one as "the open half" of a row.
3. **The [U] from x13-walk**: "a resumed round re-files lines with the same draws; not fully traced". Trace it
   with a fact: kill a round mid-walk and resume it. Assert that each cell's walk and draw are filed once, and that
   the arm's count equals a never-paused twin's. Show it at base, red or green.
4. **The fact test**: an arm's walk, read after a resume, equals what its lines file, with no in-memory walk. To
   falsify it, delete the line reading; the fact must go red.

A later chain (health) reshapes `round_closed.health`: do not touch `round_health.py` or `results_health.py`.

## Done when
- `package_lines` is measured against `b01298c65` (+/-). The aim is the in-memory holder deleted. Where growth
  stays, justify it line by line.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause. The `HoverCard`
  parallel-load flake is known (a § 14 row); name it if it shows.
- Equals-main against `b01298c65`: decisions UNMOVED on every leg, derived moves named, digests and behaviour keys
  given old -> new.
- Wipes are named.

"All checks green" alone is not done.
Not yours: `CHANGELOG.md`, the `complexity_ledger.py` BASELINE. Public repo: no box ids.
Push the rebased commits plus your new links as `arc/x13-walk2`, and the report as `out/x13-walk2-report`.

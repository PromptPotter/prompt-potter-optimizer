# r23c-resolution-closes: R23 closes whole; the decomposition is the check-in's, the drift is by leaf, the log reaches the terminal

**WAITS ON (the dispatcher checks, you re-check by content):** r04 and r13 landed on `origin/release/next`.
`git fetch origin`; `git grep -cwE "MintAsk|LaunchRequest" origin/release/next -- promptpotter` is 0 (r04), and
`git grep -c "_facts_filed_once" origin/release/next -- promptpotter/application/maintenance/steps.py` is 2 or
more (r13; landed as `d67c6d0f9`, r04 as `8bf920ffc`). If either fails: stop, report, build nothing.

**BASE:** the tip of `origin/arc/r23b-resolution-critique-amendments` (`c825084f5`: the parent r23 plus its
critique pass), then ONE merge commit of `origin/release/next` into it. Conflicts are yours to resolve; in a file
of r04, r13, r29 or r30 take theirs and re-apply this root's hunk by hand. A conflict you cannot resolve that way
stops the chain with its reason. **Read first:** `git show origin/out/r23b-resolution-critique-amendments-report:report.md`,
`git show origin/brief/wave-5:briefs/r23b-resolution-critique-amendments.md` (its link 5, its Owns and its
Never touch bind you where this brief is silent), `git show origin/brief/wave-5:briefs/r23-one-resolution.md`,
`git show origin/brief/wave-5:briefs/common.md`. Where they differ, this brief wins. NO wipe; a reshape is ONE
step in `application/maintenance/steps.py::STEPS`.

**ROOT (R23):** one resolution. A run's criterion, effort floor, fence, framing and pinned defaults are resolved
once, by one def, and every door reads that answer.
**WHAT STAYS OPEN OF R23 AFTER YOU:** nothing. Nothing is filed as a new row. A fact you cannot make green stops
the chain with its reason, on a pushed green prefix.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Links (each: probe at your base first; already at target → say so, build nothing)

### 1. The decomposition is the check-in's
Exactly link 5 of the r23b brief (§ "5. LAST, CONDITIONAL", from "The decision" down), with its condition now
true: one def pays the decomposition where a description is first accepted; the mint reads the filed framing and
imports no `bench/task_context`; no door keeps `_framed`. r04 has landed, so read where a launch's description
rides in ITS landed code (the `task_text` argument is gone) and move only the ONE def that carries it to the
paying def. **Probe:** `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py`
1 → 0 · `git grep -c "_framed" -- promptpotter` → 0. Closes **mint pays the decomposition itself, so the host
door loads `bench/llm_call`**; the host fact's seconds before → after.

### 2. A resume's defaults drift warns by leaf
r23b cut this as "a `RunSpec` shape move, and `evidence/head_to_head.py` reads the pin"; r13 has landed, so that
file is free. Build it: the pin is per leaf, the drift names each moved leaf (node, param, pinned → now), every
reader of the pin (`evidence/head_to_head.py` included) reads the per-leaf shape, and the by-part carry goes.
If `RunSpec`'s filed shape moves it is ONE landing-key step, a pure translator of the by-part pin, walked twice
equals once, with `land-data --dry-run` on a copied leg home of the old shape pasted in the report. **Probe:**
`by.part` in `promptpotter` → 0 (the docstring at `records/lineage.py:47` included, now yours).
Closes **A resume's defaults drift warns by part, not leaf**.

### 3. The measurement log at every door
- **Terminal:** the dataset measurement log has a read verb (`presentation/cli/main.py::READ_VERBS`), serving the
  same refusal `log_criteria_differ` and the same `ungraded_measurements` count as REST and the webapp, through
  the one application read; no rule spelled in the adapter. Parity fact: CLI, REST, embedded read and host tool
  return the same code and count on the same home.
- **Decided (2026-12-11), build it:** one unreadable campaign ledger does not refuse the whole dataset log. That
  campaign's measurements are served in `ungraded_measurements`, with the campaign named and the reason typed;
  nothing is graded under a criterion nobody resolved. `views/measurement_log.py::_dataset_makers`.
- **Decided, build it:** `scale_thresholds` stays as r23b built it: each graded campaign's resolved value, one
  value fits the ruler, several serve `not_fitted`. A fork's start override is that fork campaign's own resolved
  value and counts beside its root's. Say this in the doc that owns the dataset ruler; add the fork fact.
- **`graded_scorer(`** 3 → 2: `open_cell` grades an answer as filed; route it through the same def or name in the
  report, with the tree's reason, why the third call is a different fact (then the probe's target is 3 and the
  brief was wrong; say so, do not leave a mismatch unexplained).
- **The re-grade cost:** measure a dataset log read on the offline home, cold and after one moved read, before
  and after r23b's change (`REL` `8b05fe366` vs your base). If the moved read costs more than at `REL`, key the
  graded population by the campaign set and show the reading back at `REL`'s; if it does not, write the two
  numbers in the report and build nothing. Either way no row is filed.

## Owns / Never touch
**Owns:** r23b's Owns, plus `presentation/cli/main.py::READ_VERBS` (one row and its renderer), the pin's shape
on `RunSpec` and every reader of it (`evidence/head_to_head.py`'s pin read included), `records/lineage.py:47`.
**Never touch:** r23b's Never touch stands, less the fences of r04 and r13 for the defs named above. Chains
abreast own: r29b/r30b `scripts/`, `tests/world.py`, test helpers, `conftest.py`; r05 a fork's start. A holder
outside Owns is cut, one line; three cuts stop the chain.

## Proof
Per link: its probes and facts red at your base, green at the tip; `gate.py --changed`. At the tip: the full gate
green; `gate.py --against origin/release/next`: decisions and requests UNMOVED or named with the link; every
behaviour key, treatment digest and `WORLD` UNMOVED or named old → new; the landing key unmoved or ONE step, its
dry run pasted; no surface-ledger row raised unsaid (a raise names its reason and both numbers).

## Push / Report
Push `HEAD:refs/heads/wip/r23c-resolution-closes` after EVERY link; `HEAD:refs/heads/arc/r23c-resolution-closes`
at the green tip (the only arc you may push). Report to `out/r23c-resolution-closes-report` (`report.md`, ≤300
words), first line `ARC: arc/r23c-resolution-closes on <merge commit>`: per link, probe before → after and
+added/−deleted; keys moved or UNMOVED; the gate; rows closed (bold titles). **No "Rows to file" section**: a
smell in an owned file is fixed; one outside Owns is one line under "Symptoms" naming its root and owner chain.

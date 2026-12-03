# x22-estimate: wave 7 of the remaining roadmap (area budgets: each owned file at its target size)

BASE: `origin/release/next` at its tip when you start (`6894f5a558aa7a5f9ca7f77ae566d357b5f63f48` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § ESTIMATE below and `common.md`; where they differ, this brief wins. Line counts marked (m) were measured before
wave 6 landed; your first link re-counts every owned file (`wc -l`) and restates each target as a delta if the tree
moved. A **Decided:** line is already decided: build it, never reopen it.

**Why this wave.** The reshape has two aims: seams, and the same behaviour and features in far fewer lines. The
package is about 115k lines, and the goal is about 90k, planned as a target size per area. A chain is done when its
owned files reach their target sizes, never when a grep reaches a number. Earlier chains stopped where the next holder
sat outside their files, a served shape moved, or a test pinned the old shape. **None of those is a stop here.**

## The one stop
A chain stops on a def only where **a rule truly varies**: two holders that differ in a decision, a null rule, or
words that reach an LLM or a bill. Name it in the report with both sides' lines. These are already found, so do not
rediscover them:
- sampler row choice (first-N blocks, CSS proxy, Pareto set plus minibatch, Rasch queue); selector rank rule; parent
  choice and reply parser per proposer;
- `l2_fired` vs `l3_fired`; `L2Memory`/`L3Memory` and the two escalation triggers (separate ledger kinds);
- `_SIDE_VERDICT` vs `LIFT_SIDE_INFO`, `_evolution` vs `overlap_series`, `_tail` vs `answer_text.tail`, `_sum_spend`
  vs `booked_sum`, `_step_tokens` vs `_at_our_rate`;
- `_appended` vs `open_append`; Windows vs POSIX lock branches;
- `Cell` / `CellRow` / `DashboardSample` / `MeasuredCell`;
- renderers that narrate a decision or draw a diff or grid (`round_verdict`, `sp_diff`, `population`, `heatmap`,
  `fmt_query_result`, `completion`, `round_stats`);
- floating-point order where a statistic's value would move by one ulp.

**Never a stop:**
- a served shape that moves: edit its webapp readers in the same chain;
- a holder outside your files: widen Owns, unless the file is fenced below or another chain's, in which case report
  the edit with its grep;
- a test that pins the old shape: rewire it (you may edit an existing fact or helper that imports a def you own);
- a `surface-ledger` row that rises for a reason you name;
- a behaviour key or the landing key moving.

## Rules
- **No file is fenced** for another line: the money and access line merged into release/next (`f0fac2986`), so its
  files are open to the chain whose section names them. The launch verbs' arguments, the stop line's wording and the
  head-to-head spend lines' values and wording are rules that vary: they stay as they are.
- **The landing owns these files, so do not edit them:** `scripts/complexity_ledger.py` (BASELINE),
  `promptpotter/assets/behaviour_keys.json`, `promptpotter/assets/estimator_corpus.json`,
  `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`,
  `assets/optimizers/potter/resolved_schemas.json`, `docs/specs/openapi.generated.json`, `docs/specs/roadmap.md`,
  `docs/specs/code-debt-cleanup.md`, `CHANGELOG.md`. Name each debt row you close or file, each citation your commit
  makes stale, and each user-visible change (a CHANGELOG line) in the report instead.
- **Tests and offline legs.** A deletion is proven by the offline run (`scripts/offline_run.py --against` BASE's
  home), never by a new test. Add a fact only where your work makes a rule pure (a table over it, `tests/CLAUDE.md`
  § Three tiers), under a heading of your own numbered after the file's last `# N.` section, with no chain id in it.
  You may edit an existing fact, helper or leg whose subject is a def you own; name each in the report.
- **Text.** A docstring or comment that restates its def goes. A served answer field's `description=` may be cut to
  one line. A request field's description (a read's input, a command payload: the MCP door hands those to a client
  model) and any string that reaches an LLM stay whole.
- **Six other chains build beside you** (PEERS, SCORING, ONEPASS, RASCH, ESTIMATE, TREE, HOLDS, minus you). Their
  files are disjoint except these, where each edits only its own defs:

| File | Who edits what |
|---|---|
| `optimizers/potter/{members,l1}.py` | PEERS: only the `RoundSamples(…)` ending and the `OptimizerFact(` builds |
| `domain/bench.py` | ESTIMATE (ONEPASS reads it, edits nothing) |
| `application/evidence/head_to_head.py`, `application/commands/measuring.py` | ONEPASS: only the calls of `bench_members` / `read_cycle_bench` |
| `application/scoring/walk.py` | SCORING (RASCH reads it) |
| `application/bench/fork.py`, `application/runner/entry.py`, `application/read_params.py` | HOLDS: only the defs it moves in |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_*.py`, `tests/factories.py`, `scripts/offline_*.py` | each chain edits only what names its own defs; where two chains edit one fact, the later landing rebases |

- **Recon-first chains** (ESTIMATE, TREE): link 1 is a read-only recon that names each def to delete or merge, with
  its grep and line count. If it finds less than a third of the section's ceiling, push the report and stop there.
- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe and
  the landing key's move.
- **Honest traces:** an unobserved value is unknown (`None`), never 0, a default or a bound.
- **Names:** a merged concept keeps the better of its names; grep the new name for collisions first.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- **Every owned file is at its target size (±3%) by `wc -l` at your tip**, or the gap is named def by def with the
  rule that varies there (both sides' lines).
- `package_lines` against BASE (+/-) per link, beside the section's target. Justify every added line.
- Equals-main against BASE: decisions and requests per leg UNMOVED, or each move named with its cause; digests and
  behaviour keys old -> new; derived `dashboard.json` / `export.json` moves named where a served shape moved.
- Where a link moves behaviour on purpose (a fix the work exposes), its fact is red at BASE (show it) and green at
  your tip.
- `scripts/gate.py --changed` and your test files are green, or each red is named with its cause. Do not run the full
  gate: `surface-ledger`, `doc-claims`, `ts-types`, `optimizer-schemas` and `offline-run`'s keys are the landing's.
  Known flakes: `test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`; name them if they show.

"All checks green" alone is not done.

Push `arc/x22-estimate` and the report as `out/x22-estimate-report`. The report gives:
- each owned file's lines, BASE -> tip, against its target;
- each link's sha and +/- (package, tests, scripts, webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section number, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw, with its grep.

## § ESTIMATE: one printed estimate value (recon first)

**Owns → target (m):** `domain/{paired_reading,arm_reading,bench,verification,run_standing,results_health}.py`
3,081 → about 2,400 (ceiling −700). Link 1's recon sets each file's target.

**The concept.** Every surface prints an estimate: a value, its uncertainty, its n, and what it was measured on. Today
the paired reading, an arm's reading, the bench score, a verify grade and the run's standing each carry their own
value model and their own words for it (2,975 lines of value models and words). One estimate value, built once and
printed by one printer, is the target shape; each reading keeps only what truly varies (which cells, which test).

**Link 1 (recon, read only):** for each of the six files, name each value model, each field restated from another
model, and each formatter of an estimate, with its grep and lines. Also read `scoring/classification.py`,
`domain/failures.py`, `domain/round_health.py` beside `results_health.py`: one classification table is the second
target. If the recon finds less than −230, push the report and stop.

**Also (a 0 standing for unknown, fix it in link 2):** `evidence/read.py::_reading_row` and `_winner_chain_point` serve
`n_cells=0` where the estimate is `None` (a refused or empty pool), though the cells were read. Root: the count derives
from the cells read, never from the estimate. Its fact is red at BASE and green at your tip.

**Stops already known:** `_SIDE_VERDICT` vs `LIFT_SIDE_INFO` (head); the test statistic each reading runs.

**Shapes:** served estimate fields will move; move their webapp readers here. No key moves (domain is in no key).

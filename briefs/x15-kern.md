# x15-kern: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. It carries x13-fold, x13-author and wave 1's TERM and READS;
wave 1's RECS, GATE, WORLD, REFUSE and OPT land beside you (some may already be in the log) and touch none of
your files. Read `git log --oneline -12 origin/release/next` first: each landing's body
names what it changed, and a def this brief names may have moved.
SPEC: § KERN below and `common.md`; where they differ, this brief wins. § KERN was read at `fc71d0d18` or
`703ebaedc`: its counts are hits/files there, and every def body in it is [U] until your first link re-reads it.

## Rules
- **Read only, never widened into** (another line rewrites them): `infrastructure/holders.py`,
  `application/jobs/{holds,registry,reaper,quota}.py`, `application/jobs/launcher/{held,opening}.py`,
  `domain/{money_fold,fork,job,command_events,spend_rollup}.py`, `domain/records/money.py`,
  `infrastructure/llm/{spend_book,pricing,reuse_cache,telemetry}.py`, `infrastructure/store/{wallet_store,command_log}.py`,
  `infrastructure/{run_state,backend}.py`, `infrastructure/identity/accounts.py`, `shared/identity.py`,
  `application/{command_reading,queued_launch,browser_sign_in}.py`, `application/commands/{dispatcher,launching}.py`,
  `application/initialization/stages.py`, `application/scoring/sample_measurement.py`, `application/bench/fork.py`,
  `application/runner/entry.py`, `scoring/turns.py::_ScoringPhase.affordable`, `connectors/harbor.py`,
  `presentation/mcp/server.py`; and every money check (`preflight.py::check_cap_funds_round`,
  `refuse_arm_below_round`). If your fact needs an edit there, build the rest, and report the edit with its grep
  and the line it would change. This rule overrides "widen Owns" below.
- **Owns is re-run at BASE.** If you must edit outside Owns, report the edit with its grep and widen Owns. Never
  leave a holder as "the open half" of a row; the owner is never fenced out.
- **The landing owns these files, so do not edit them:**
  - `scripts/complexity_ledger.py` (BASELINE)
  - `promptpotter/assets/behaviour_keys.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `assets/optimizers/potter/resolved_schemas.json`
  - `docs/specs/roadmap.md`
  - `docs/specs/code-debt-cleanup.md`
  - `CHANGELOG.md`

  Name each debt row you close or file, and each citation your commit makes stale, in the report instead. This
  overrides `common.md`'s permission to edit `code-debt-cleanup.md`.
- **Tests and offline legs.** Add your facts to the test file `tests/CLAUDE.md` assigns, under a heading of your
  own. A leg change in `scripts/offline_run.py` or `scripts/offline_world.py` is yours only where your fact needs
  it; name it in the report.
- **Seven other chains build beside you** (ADMIT, KEY, DECIDED, PAGEUI, CANDUI, FEED, NODEUI and KERN, minus you).
  They share only these files, and each touches only its own defs there:

| File | Who edits what |
|---|---|
| `initialization/mint.py` | ADMIT `refuse_unrunnable` · KERN the `task_context` reads |
| `optimizers/capo/members.py` | ADMIT `BlocksKnobs`, `ShotCrossover` · DECIDED the elected reading (`elects_on`) |
| capo, gepa and levi manifests | ADMIT the `reasoning_effort: none` pins · DECIDED nothing |
| `webapp/components/node-surface/SnippetLibrary.tsx` | CANDUI `FACET_LABEL` · NODEUI the snippet versions |
| `webapp/components/node-surface/NodeConfigEditor.tsx` | NODEUI alone; ADMIT's model-id refusal is served, so the editor needs no edit for it |
| `webapp/lib/api/types.ts` | PAGEUI `HierarchyEntry` · NODEUI `Variant` |
| `application/cycle_reads.py` | FEED `feed_versions`, `_store_stats` · NODEUI `round_audit` |
| `application/read_params.py` | FEED its stamp rows · NODEUI the pipeline and audit rows |

- **No backward compatibility**, no migration, no reader of two shapes. A run-data reshape wipes; name the wipe
  and the landing key's move.
- **Public repo:** no box or desk campaign, cycle or job ids.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each named grep reaches its target.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause. The HoverCard and
  `test_security` parallel flakes are known (§ 14 rows); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. Justify growth line by line.

"All checks green" alone is not done.

Push `arc/x15-kern` and the report as `out/x15-kern-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § KERN. The kernel's three loose states
- **Owns**: `infrastructure/run_scope.py` 3, `infrastructure/ledger.py` 2, `initialization/scoring_scope.py` 2 (`\bUNBOUND\b`);
  `initialization/mint.py` (`task_context` 5), `bench/task_context.py`; the landing's dry run [U file].
- **Links**: (1) a probe render binds a muted log, so `None` alone means unbound; `UNBOUND` 7/3 → 0. (2) the framing
  `mint.py` reads lives below `bench/`, so the host door's import closure drops the LLM client. (3) a dry-run
  landing's reads write nothing.
- **Red at base**: `git grep -c "bench.task_context" -- promptpotter/application/initialization/mint.py` is 0; a second
  dry run proves the same file count. **[est]** `+20 / −40`. **Deps**: none.


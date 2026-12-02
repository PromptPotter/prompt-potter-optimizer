# x15-key: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. It carries x13-fold, x13-author and wave 1's TERM and READS;
wave 1's RECS, GATE, WORLD, REFUSE and OPT land beside you (some may already be in the log) and touch none of
your files. Read `git log --oneline -12 origin/release/next` first: each landing's body
names what it changed, and a def this brief names may have moved.
SPEC: § KEY below and `common.md`; where they differ, this brief wins. § KEY was read at `fc71d0d18` or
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

Push `arc/x15-key` and the report as `out/x15-key-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § KEY. Two subjects compare when they measured the same bank
- **Fact**: which bank a compared subject measured.
- **Owner**: `application/evidence/comparison.py::_row_verdicts` (m, l.300-328). It takes the majority
  `row.dataset_name` and refuses any other name `datasets_differ`, while the pool it is handed was matched on the
  hash: `evidence/read.py::campaigns_on_dataset` l.242-249, `spec.dataset_hash == digest`. `replicates` (m) groups
  by `arm_id` alone. `SubjectReading` holds `dataset_name`, `arm_id`, `instrument_id` and no bank hash (m, grep).
- **Holders** (`datasets_differ|majority_dataset|campaigns_on_dataset|ComparabilityReason`): `comparison.py` 12,
  `read.py` 2; the webapp prints `comparable` and `comparable_note` and decides nothing (m: `ChannelCard.tsx`,
  `ChannelDetail.tsx`, `EvidenceCharts.tsx`, `channel-hooks.ts`).
- **Change**: `SubjectReading` carries the bank's hash (the repo's rule: the archive is filed by the dataset a row
  measured); `_row_verdicts` and the selection verdict key on it, the name is a label; `replicates` keys on the arm,
  the bank and the models it ran [U: which field serves the model]. Red at base: two campaigns on identical rows
  under two names read `one_ruler` or `rulers_differ`, never `datasets_differ`; `evidence <dataset>` never refuses
  the pool it built.
- **Deletes** `+15 / −10` [est]. **Wipes**: none (a served shape).


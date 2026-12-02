# x15-pageui: wave 2 of the remaining roadmap

BASE: `origin/release/next` at its tip when you start. It carries x13-fold, x13-author and wave 1's TERM and READS;
wave 1's RECS, GATE, WORLD, REFUSE and OPT land beside you (some may already be in the log) and touch none of
your files. Read `git log --oneline -12 origin/release/next` first: each landing's body
names what it changed, and a def this brief names may have moved.
SPEC: § PAGEUI below and `common.md`; where they differ, this brief wins. § PAGEUI was read at `fc71d0d18` or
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

Push `arc/x15-pageui` and the report as `out/x15-pageui-report`. The report gives:
- each link's sha and +/-;
- each fact, red then green;
- the rows closed and the rows to file, each with its section number, root and re-test;
- symptoms (`file::def`), each with its suspected root.

## § PAGEUI. A page says what it shows, and an address names a line
- **Owns**: `webapp/lib/state/workspace.tsx` (`pinned` 22), `lib/address.ts`, `lib/derivations/lineage-candidates.ts::armAt`,
  `lib/hooks/{useOriginEvidence,useCompareWithOrigin}.ts`, `components/shell/masthead/RunMasthead.tsx`,
  `shell/CriticalAlertBanner.tsx`, `lib/api/types.ts` (`HierarchyEntry` 3), `shell/sidebar/CampaignMenu.tsx`,
  the files pane (`FilesPane.tsx`, "unit (root)").
- **Links**: (1) the masthead's first line is the served dataset name and resolved model id. (2) `armAt` takes the
  cycle `ArmReading.arm` serves, so a candidate inherited below a fork's cut resolves. (3) a hash grammar for a nested
  campaign's line. (4) `pinned` is renamed to what it holds. (5) each union keeps one name in Python and TS; a listed
  row is typed by what the listing serves. (6) the files pane at a fork names the fork's own cycle, never
  "unit (root)" [U: recon first]. (7) the running dot at 390 px, recon first.
- **Red at base**: on a fork's leader view "comparing to origin" resolves; an inner campaign row's hash names no cycle;
  the files pane at a fork reads no "(root)".
- **[est]** webapp `+80 / −120` [U]. Shares `types.ts` with NODEUI by def (the table above).


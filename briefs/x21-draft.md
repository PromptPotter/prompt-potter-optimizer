# x21-draft: wave 6 of the remaining roadmap (area budgets: each owned file at its target size)

BASE: `origin/release/next` at its tip when you start (`35f28fb6a` or later). Read `git log --oneline -8 origin/release/next`
first: each landing's body names what it changed, and a def this brief names may have moved.
SPEC: § DRAFT below and `common.md`; where they differ, this brief wins. Line counts marked (m) were measured at
`35f28fb6a`; your first link re-counts every owned file (`wc -l`) and restates each target as a delta if the tree moved.
A **Decided:** line is already decided: build it, never reopen it.

**Why this wave.** The reshape has two aims: seams, and the same behaviour and features in far fewer lines. The
package is about 115k lines, and the goal is about 90k, planned as a target size per area. x20's deletion chains
delivered about 40% of their estimates. Each stopped where the next holder sat outside its files, a served shape
moved, or a test pinned the old shape. **None of those is a stop in this wave.** A chain is done when its owned files
reach their target sizes, never when a grep reaches a number.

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
- `n8n::_HARNESS_FIELDS` and `dspy::_PROGRAM_FIELDS`;
- renderers that narrate a decision or draw a diff or grid (`round_verdict`, `sp_diff`, `population`, `heatmap`,
  `fmt_query_result`, `completion`, `round_stats`).

**Never a stop:**
- a served shape that moves: edit its webapp readers in the same chain;
- a holder outside your files: widen Owns, unless the file is fenced below or another chain's, in which case report
  the edit with its grep;
- a test that pins the old shape: rewire it (you may edit an existing fact or helper that imports a def you own);
- a `surface-ledger` row that rises for a reason you name;
- a behaviour key or the landing key moving.

## Rules
- **Read only** (another line rewrites them; build the rest, and report any edit you would make with its grep and
  line). This rule overrides "widen Owns".
  - Files: `infrastructure/holders.py`, `application/jobs/**`, `domain/{money_fold,job,command_events,spend_rollup,
    run_handles}.py`, `domain/records/{money,workspace}.py`, `infrastructure/llm/{spend_book,pricing,
    reuse_cache,telemetry,wallet}.py`, `infrastructure/store/{wallet_store,account_spend,account_trail,stores}.py`,
    `infrastructure/{backend,run_state}.py`, `infrastructure/identity/accounts.py`, `shared/{identity,errors}.py`,
    `application/{account,command_reading,queued_launch,browser_sign_in,head_to_head_price,preflight}.py`,
    `application/commands/{dispatcher,launching}.py`, `application/initialization/{stages,mint}.py`,
    `application/scoring/sample_measurement.py`, `application/inner/{spawn,tasks}.py`, `application/runner/entry.py`,
    `application/bench/{export,fork}.py`, `config/settings.py`, `main.py`, `presentation/api/deps.py`,
    `connectors/harbor.py`, `presentation/mcp/server.py`.
  - Defs: `domain/cycle_state.py`: `_RunLimitsFold`, `CycleHolds`, `_HoldsFold`, `LedgerSpend`, `LEDGER_SPEND`,
    `CYCLE_SPEND`, `_spend_then`, `_metered_then`, `_PricedKeys`, `PRICED_KEYS`. `infrastructure/store/campaign_store.py`:
    `CampaignStore`'s `__init__`, `_bank`, `_campaign_metered_bank`, `claim_campaign_id`, `cycle_metered`,
    `delete_inner_sandbox`, `holds`, `in_sandbox`, `metered_spend`, `read_campaign_ceiling`, `try_delete_stub_cycle`.
    `infrastructure/store/read_model.py`: `cycle_money`, `money_on`, `line_walks`. `infrastructure/data_root.py`:
    `INSTALL_KINDS`.
  - Also: the launch verbs (`new`, `resume`, `head-to-head`) and their `embedded_run.py` arguments; the stop line's
    wording; the head-to-head spend lines' values and wording.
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
- **Seven other chains build beside you** (STATE, MANIFEST, PAYLOADS, STOREIO, PRINTER, POTTERVIEW, EVIDENCE, DRAFT,
  minus you). Their files are disjoint except these, where each edits only its own defs:

| File | Who edits what |
|---|---|
| `application/views/render/answers.py` | PRINTER all but `evidence` · EVIDENCE `evidence` |
| `domain/narration.py` | PRINTER (STATE reads `Narration.restates`, edits nothing) |
| `domain/command_payloads.py` | PAYLOADS (DRAFT reports a draft payload edit; the landing makes it) |
| `application/read_params.py` | PAYLOADS `DraftParams` · EVIDENCE the evidence row's `render` only |
| `application/config_map.py`, `domain/pipeline_parsing.py` | MANIFEST |
| `infrastructure/store/read_model.py` | STOREIO (STATE's readers there are not edited) |
| `application/maintenance/landing_key.json` | any chain whose shape moves it regenerates it; the landing keeps one |
| `tests/test_*.py`, `tests/factories.py`, `scripts/offline_*.py` | each chain edits only what names its own defs; where two chains edit one fact, the later landing rebases |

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

Push `arc/x21-draft` and the report as `out/x21-draft-report`. The report gives:
- each owned file's lines, BASE -> tip, against its target;
- each link's sha and +/- (package, tests, scripts, webapp separately);
- each stop, with both sides' lines;
- the rows closed and the rows to file, each with its section number, root and re-test; CHANGELOG lines;
- symptoms (`file::def`), each with its suspected root, and any further unification you saw, with its grep.

## § DRAFT: the pilot rewrite (a draft is the declaration before mint)

**Why.** An independent clean-slate sketch of every feature, written without reading the code, puts the draft
subsystem at about 1.2k lines; ours is 2.2k. In-place surveys of this code find 2–9% per file. This chain tests
whether rewriting one area from its concept beats in-place cutting, before the same is tried on larger areas. **It is
a rewrite, not a recon:** a recon-only stop answers nothing.

**Owns → target (m):** `application/datasets/{draft_build,draft_patch,draft_campaign,origin_readiness,startability,
origin_resolve}.py` 1,718 · `domain/{checkin_draft,draft_edit}.py` 401 · `infrastructure/store/draft_store.py` 102
= 2,221 → 1,620 or less. A draft's doors (`presentation/api/routers/`, the CLI, the webapp) are in Owns only where
the draft's shape moves.

**The concept.**
- A draft is a campaign declaration not yet minted: the same layered declaration a campaign holds
  (`layer_fold.py::fold_layers` over its layers), edited only by an `EditDraftPatch`, plus what the check-in resolved.
- Readiness, startability and the origin's resolution are READS of that declaration, never state stored beside it.
- One model, one store, one fold.
`promptpotter/application/CLAUDE.md` § Conventions still governs: every ingress edits through `EditDraftPatch`,
applied in `datasets/draft_patch.py`, and a draft is kept only once its response is built.

**Pass line (written before it runs):**
- **Passes:** 1,620 lines or fewer (−600), with every door's behaviour unchanged. Equals-main is UNMOVED, and the
  draft facts in `tests/` are green or rewired.
- **Partial:** between −300 and −600. The report names what held the rest.
- **Fails:** under −300. A rewrite from the concept does not beat in-place cutting here, and the report says which
  part of the concept was wrong.

**Shapes:** a served draft shape may move; its webapp readers move in this chain. `domain/command_payloads.py` is
PAYLOADS', so report a draft payload edit there and the landing makes it. A draft's on-disk shape may move: name the
wipe (drafts are run data).

# x23-land2: land INITWORDS, ROWS, READINGS, CONNECT and KNOBTABLE on the group-1 landing

This is a LANDING. The chains are finished, and you add no new behaviour except the two fixes in step 2. Where this
brief and `common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x23-land2` after every commit) and the trailer.

**Base:** `bcaeb988e5dfbf7b05f98aece1a6a0376aec239b` = `origin/arc/x23-land1`, the group-1 landing (`refactor(x23): land book, box, launchverbs`) on the
120-column reflow. All five chains were built on the reflow (`007ad9870`), so the group-1 landing is the only drift.
Read its commit body first.

**Inputs, all on origin:** each chain's commits below and its report (`git show origin/out/x23-<id>-report:report.md`).
Read each report whole before you cherry-pick. Each report's Rows closed, Rows to file, CHANGELOG, Decided in-run and
Symptoms sections are your landing list. Symptoms are listed in step 4.

| Chain | Commits, in order | Report's claim |
|---|---|---|
| initwords | `e5fd1a8e9` `4640aca52` | package −201; an init refusal is short; a group is written at its mint |
| rows | `c8368f1fc` `c7ae5c7da` `526fb4ad1` | package −97; a code-only error is its base plus its code; one MCP refusal wrapper; `INSTALL_KINDS` as rows |
| readings | `ce03af438` `b0f64e894` `1dc730f44` | package −157; a pool's cell count is the cells it read (fix); the closed bench is a cycle fact; one tree map |
| connect | `9037124e2` `8c0482c0f` | package −57; a container send settles once; one harbor file read |
| knobtable | `21c9d7254` | package −156; one typed-arm reading and one knob row builder; `domain_any_maps` 51 → 53 |

**On `arc/x23-land2`:** `git cherry-pick -n` each commit in the table's order. Where a chain collides with group 1, keep
both intents:
- `shared/errors.py`: ROWS' code-only rows, plus group 1's nullable `MachineBusyError` and `CycleBusyError` fields.
- `initialization/stages.py`: INITWORDS' shape, plus group 1's `LaunchAsk` and `Opening` lines and KNOBTABLE's
  `draft_config` lines.
- `infrastructure/store/campaign_store.py`: INITWORDS removes `declare_group`, group 1 (BOX) changed
  `mark_superseded`, and READINGS removes `write_export`.
- `application/commands/dispatcher.py` (ROWS) and the tests, by grep.

Then:
1. Regenerate, never hand-edit: `python scripts/build_specs.py`, `python scripts/gate.py --only ts-types`, the landing
   key, and `python scripts/gate.py --only offline-run`. No report claims a behaviour key move, so any move is a
   finding: name it with its leg. READINGS moved the landing key (the `UnreadPair` field defaults); keep one
   regenerated key.
2. **Two fixes ROWS found, each with a fact red at base and green at your tip:**
   - **`account_gone`:** `infrastructure/identity/accounts.py` raises
     `UnauthorizedError(code="account_gone")`, but no row of `shared/errors.py::SERVED_STATUS` declares
     `account_gone`, so the raise throws `ValueError` instead of serving 401. Declare it under 401.
   - **`category` lost:** `NoApiKeyError`, `BudgetUnenforceableError` and `HostAllowanceExhaustedError` overwrite
     `SendRefusedError`'s `details` whole, so their served details never carry `category`. The subclasses pass their
     details through the base.

   A fact for each goes under a new `# N.` heading in the test file that already pins that error's rule. Each fix is a
   CHANGELOG line only if a user sees it: the deleted account's 401 is one.
3. The ledger, `docs/specs/code-debt-cleanup.md`:
   - **Close** each row the reports close (ROWS 4, READINGS 2 plus the `write_export` drop from the
     `CampaignStore` delegators row, KNOBTABLE 1, INITWORDS' partial). Drop `declare_group` from the delegators row.
   - **Fix** the stale citations READINGS and KNOBTABLE name (`UnreadPair.of`, `ClosedBenchFold`).
   - **File** each at the end of its section with root and re-test:
     - ROWS' fenced code-only classes. They are now in landed files, so the row names the next chain that may take
       them.
     - READINGS' "A read bench's pair is carried apart from its state".
     - KNOBTABLE's "`PipelineNode`'s per-key fields are the parse-side copy of the knob table".
4. **Symptoms to file as rows,** each one line with its grep, in the section its file belongs to:
   - INITWORDS: `_continue_inner_campaign`'s fault words, and the group declaration beside `group_held`;
   - CONNECT: `_trial_tokens` read twice;
   - READINGS: `compute_round_health` grade derivable, and `OwnLevel.of` beside `COLUMN_GRADE`;
   - KNOBTABLE: the private `config_map` walk read by `complexity_ledger.py`, `token_bound_of_bytes` as identity, and
     `_folded`'s unnamed pair.
5. `CHANGELOG.md` [Unreleased], in a user's words, short:
   - INITWORDS' short refusals;
   - READINGS' refused-pool cell count, with an unknown count shown as `?`;
   - KNOBTABLE's two lines: the setup's model row, and the config map's bounds, options and descriptions;
   - the deleted-account 401.
6. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. One raise is decided:
   `domain_any_maps` 51 → 53 (KNOBTABLE's reason; quote it in the body). Any other raise is a finding.
7. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x23): land initwords, rows, readings, connect,
   knobtable`. Body: each chain's gist in one clause with its −`promptpotter/` lines, the two fixes, `package_lines`
   old → new, the landing key's move, the raise, and no wipes.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x23-land2` (one commit on the base). Never push `release/next`: the orchestrator moves
it.

**Report** (`out/x23-land2-report`, at most 200 words):
- the commit, and its +/− by area;
- each conflict and its resolution;
- key and contract moves;
- the baseline change;
- the gate's result;
- anything a report asked of the landing that you did not do, and why.

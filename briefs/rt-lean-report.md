# rt-lean: what can go, and how the account part stands alone

**Decision first.** There is no big dead block left. What I would cut without asking is about 740 lines. Another 3,100
or so are features that work and that you may not want; each is your choice below. Together that is under 3 in 100 of the
146,000 lines (package 106,000, page 31,500, scripts 8,200). The account part's lower half can stand alone after two
moves of code between files; money and the command list stay tied to campaigns, and it does not end smaller.

Base `b4a6341d40`; `origin/main` was at Mon Dec 28 15:51 2026 +0100. Nothing was built or changed, and no gate ran.
Line counts are read off the source with tests and docs included, not measured by a trial deletion: take them as ±15%.

## Part 1: what can go

"Go" = I would cut it. "Ask" = it works, and somebody may want it. "Keep" = looked at, and I would leave it.

| # | What | Where | Lines | What is lost | Risk | Word |
|---|---|---|---|---|---|---|
| 1 | The page a chat app draws over MCP | `webapp/app/boxes/`, `lib/api/host-door.ts`, single-file build in `vite.config.ts`, page half of `host_surface.py` and `mcp/server.py` | 450 | live views inside a chat app; MCP and its tools stay | shipped feature | ask |
| 2 | Storage tab: disk use by kind of file | `maintenance/storage_report.py`, `AccountStorageTab.tsx`, `LeafSplit.tsx`, two reads | 350 | "what fills my disk"; keeping one total per campaign saves about 100 instead | low | ask |
| 3 | Factor grid of the evidence read | `evidence/grid.py`, `FactorGrid.tsx`, `--grid` | 300 | crossing two settings over many campaigns; keeping the factor list saves 180 | `roadmap.md` § Small open items plans to use it | ask |
| 4 | The host's exhibit ("Try & learn") | `application/exhibit.py`, `user-settings` read and command | 270 | a filled first page for a new account | Lane A's A1 is built on it | keep |
| 5 | Account activity charts | `account_activity.py`, `AccountActivityTab.tsx` | 265 | spend over time by model or key | a similar web may want it | ask |
| 6 | Lives (hearts) | `LivesConfig`, `StoppingRule`, `run_standing.py`, `Hearts.tsx`, one stop reason | 250 | an opt-in stop on a stall; `budget.rounds`, `halt_at_fitness` and pause stay | no yaml sets it, and L4 clears it; the manual names it | **go** |
| 7 | "Info gain" order of the hard samples | `intelligence/adaptive_queue_mechanism.py`, `hard_sample_sorter.py`, `hard_sample_order`, one menu | 165 | that order, today's default; hardness is the other | `roadmap.md` § The right winner names its first term | ask |
| 8 | Opening an old origin as a check-in | `origin_listing.py`, `open-origin-draft`, `DatasetPickList.tsx` | 150 | editing an old origin in the browser before a start; a start can still copy it | the two are not equal on the page | ask |
| 9 | Floating button of running jobs | `JobsDock.tsx` | 140 | a one-click list | a scoring pass without a cycle is listed only here and in Usage | ask |
| 10 | Round file drawn as a page | `RoundFileView.tsx` | 130 | Files shows a round as JSON; Leader and Samples already draw it | low | ask |
| 11 | Stage page (big screen) | `components/stage/`, `app/stage/` | 130 | that view; its figures are on the masthead | low | ask |
| 12 | Stale-page check by a hash of `webapp/` | `webapp_bundle.py`, `vite.config.ts` | 120 | a developer's banner when only page code changed; the contract check stays | low | ask |
| 13 | `archive-inventory` | `archive_maintenance.py`, its render and read | 120 | the archive split by role and age | only a help text names it; `delete-answers`' dry run gives the size | **go** |
| 14 | Rebranding by config | `deploy-linux/brand-env.sh`, `deploy.config.example` | 120 | your forks would use exactly this | its own text says no fork has used it | keep |
| 15 | MLflow beside Langfuse | `trace_viewers.py` | 115 | traces in MLflow, one dependency | #90 plans on MLflow's registry | keep |
| 16 | `ab` | `evidence/ab_replay.py` | 115 | the free "did my change flip a decision" | `/potter-self` tells you to run it | keep |
| 17 | About tab: provenance pill, "How this works", JSON-LD | `AccountAboutTab.tsx` | 110 | a statement that is always "self-declared" | brand surface | ask |
| 18 | Second copy of each archive configuration, and `reindex` | `measurement_archive.py`, `io.py::replace_lines` | 105 | rebuilding a lost index for free | the index then is the only description of paid answers | ask |
| 19 | `.ods` and `.xls` uploads | `tabular_ingest.py`, `xlrd` | 95 | save as `.xlsx` or CSV first; `.xlsx` stays | no test touches them | **go** |
| 20 | Export tier `notebook` | `views/render/export.py` | 90 | all candidates as JSONL | published tier | ask |
| 21 | Tab icon coloured by where it runs | `SurfaceFavicon.tsx` | 86 | telling local from deployed at a glance | low | ask |
| 22 | Install-wide archive (`SHARED_ARCHIVE`) | `layout.py::ArchiveHome` | 65 | a team sharing paid answers | decision 0008 names the policy | ask |
| 23 | "Early abort off" lens | `mask/`, `race.py`, one toolbar entry | 60 | one marking; it re-scores nothing | low | ask |
| 24 | `retrieval_shortfall` | `sample_measurement.py`, `fitness_fold.py` | 60 | one printed level | a tenant's own formula could name it | ask |
| 25 | Race texts `cuts_on` / `bound_on` | `race.py` | 55 | nothing: keep `stops_on` | moves potter's key; already waits on your pick | ask |

**Smaller, by area** (each under 50):
- **Optimizers.** Go, 43, moves potter's key: the three `*_capability` bits (always true; leaving the panel out already
  withdraws fork and stop) and `n_variants_steer_cap`. Keep: `epsilon_floor`, `strata`, `per_round_resubset` (L4's smoke set turns it off).
- **Store and health.** Go, 48: the `home:warm` probe, the storage kind "connector" (its key list is empty, so always 0 bytes).
- **Scoring and bench.** Go, 25: `dataset_split.validation` (its own text says nothing reads it; the filed split
  changes, so run data resets). Ask, 125: Verify's "hardest first", the "optimizer smaller than target" hint, the run-order sentence.
- **Models and connectors.** Go, 31: the catalogue's `ranges` (no row states one), `completion_check` (no connector sets it).
- **Page and scripts.** Go, 130: the empty vitest `dom` project, `budgetAxis`, the grouping of wrong-way imports,
  `--stage-only`, the wheel test's always-on switch, unused doc-claim branches. Ask, 134: native `<dialog>`, the Dependabot half of `advisories.py`, the `lockfile` check.

**Looked at, stays:** kept folds (they took the L4 tree from 21 s to 1.1 s), the landing, potter's review facts (470 lines,
but every one is a fact on the log), the noise floor (the paper's first run), the contract's protocols, `block_pool`.
**Read thinly:** `ingest` in the page, most test bodies, `campaign_store.py`, `command_log.py`, the walk (`turns.py`, `walk.py`), the peers.

## Part 2: the account part standing alone

**Why it is tied today is mostly an accident.** `Doc`, 34 lines that load and save one JSON file, takes `read_file` from
`store/read_model.py`, which also holds the fold of a cycle. So a bulletin board reaches 105 modules. Imports at start, modules / lines:

| Files | Needs from campaign code | Real? | Now | After the cut |
|---|---|---|---|---|
| `identity/grants`, `bulletin_board`, `tokens` | `Doc`; tokens also the command names | accident | 105 / 30k | 14 to 16 / 4 to 5k |
| `store/user_store` | `Doc`, `Log`, `layout.py::inner_parts` | accident | 106 / 30k | 14 / 4k |
| `identity/accounts` | `layout.py::tenant_workspace`, `NextAct` | accident | 112 / 31k | 25 / 6k |
| `outbound`, `visit_records`, `app_visits` | `read_rows` | accident | 105 to 108 / 30k | 19 to 22 / 6k |
| `identity/oidc`, `sealing`, `private_root` | nothing | – | 9 to 10 / 3 to 4k | same |
| `store/wallet_store`, `account_spend`, `llm/wallet`, `jobs/install_spend` | the money fold: a hold names a campaign, a cycle, a job | **real** | 111 to 159 | same |
| `application/account`, `bulletins`, `caller`, `account_activity`, `jobs/quota`, `api/deps` | `Stores`, which opens every store; the trail walks campaigns; a deletion asks what runs | half | 151 to 300 | same |
| `free_tier` | the campaign's configuration it fences | **real** | 156 | same |
| `browser_sign_in`, `notices`, `admin_bot`, `main` | the first sign-in moves the terminal's campaigns; the health checks; the landing | **real** | 207 to 330 | same |
| `commands/account_acts` | the one command list and dispatcher | **real** | 224 | same |

**The smallest cut, one landing:**
1. The half of `read_model.py` that knows no cycle (`Log`, `read_rows`, `read_file`, the tails, `line_view`, `derived`; about 430 lines) becomes `store/lines.py`. The regex it needs from `file_kinds.py` goes along. 57 modules import `read_model.py`; those that use this half are re-pointed.
2. `tenant_workspace`, `inner_trees` and `inner_parts` move out of `layout.py` to stand beside `CyclePath`. 11 files name them.
3. `level_text` and `ArmKey` leave `paired_reading.py`, so `spend.py` no longer reads a comparison.
4. No other file moves. **The rule:** one new rank, "accounts", before "store" in the ladder of `scripts/gatehouse/layering.py`, with those of the 14 files below that sit in `infrastructure/` (10), and `lines.py`, `doc.py`, `io.py` and `root.py`. The check that exists then counts any import of theirs upward; no new check.

The 14 are the five files of `identity/` above and `oidc.py`, `user_store`, `visit_records`, `private_root`, `outbound`, `app_visits` and the API's three
middlewares: 2,215 lines. Together they reach 122 modules / 32,000 lines now and **40 / 8,600 after** (computed on the import graph, not built).

**What the campaign side would hand in, in a second landing if you want one:** `store/account.py::Account` exists and is nearly unused
(nobody reads its `asker` or `root`, both repeated in `Stores`). It would hold the user, keys, grant and charges, and `Stores` would hold it instead of
repeating them. Then `account.py` splits: sign-in, consent, settings and tokens take an `Account`; the trail (about 180 lines) goes to the campaign side.

**The page.** 21 files (account, login, onboarding, bulletins, `auth.tsx`; 2,096 lines) reach 173 files / 14,700 lines, 59 of them `components/ui`.
The ties are few: `useFiles.ts` imports the lineage; `ui/Rows`, `ui/Changed`, `ui/Plot` and `api/errors.ts` import campaign wording; `reads.ts` imports
campaign addresses. Cutting only one or two of them changes nothing (171 files); all have to go. The Usage tab is really tied: it links to campaigns.

**What stays tied, money first.** (1) One charge book: every hold names what it pays for, so a similar web needs its own word for "campaign" there, or
keeps ours. (2) The command and read lists and the log's record types are single tables with both kinds of row; a fork deletes rows by hand.
(3) Seven of an account's capabilities are named `campaign.*`. (4) `data_root.py` names every file of both. (5) Deleting an account and the first sign-in must know what runs.
The deploy scripts are free: no campaign code, only words in comments and one warning.

**Size.** The two landings end between 40 lines smaller and 40 larger. It cannot end clearly smaller: this moves code, it removes little.
For a fork, copying the repository and deleting the campaign folders is still work in the five places above. The cut makes sign-in, users, tokens and bulletins come away whole.

**R07 comes after the cut, never in it.** It turns `user.json`, grants and tokens into folds of a log, so it needs `lines.py` below them. It also changes
files that survive a release and waits on the box's standing `grant.json`, while the cut moves no file's shape and can be proved by unchanged keys.

## The five I would do first, in this order

1. **Account cut, first landing** (`read_model.py`, `layout.py`, `spend.py`, `layering.py`). Shares `layout.py` with 5. First, because later work re-points fewer imports.
2. **`.ods` and `.xls`** (`tabular_ingest.py`, `pyproject.toml`, `uv.lock`). Shares nothing.
3. **`archive-inventory`** (`archive_maintenance.py`, `read_params.py`, `command_kinds.py`, `cli/main.py`). Shares `read_params.py` and `command_kinds.py` with 5.
4. **Lives, with `dataset_split.validation`** (`campaign_config.py`, `defaults.yaml`, `domain/bench.py`, `cycle_state.py`, `inner/tasks.py`). Only after `rt-asked` lands: it works in the first three.
5. **Storage by kind of file**, if you say yes to 2 in the table (`storage_report.py`, `file_kinds.py`, `layout.py`).

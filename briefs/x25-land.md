# x25-land: land wave x25 (backbone v2's limits and box log, potter, review, env/acct, store, rows) as one gated tip

**Never end your turn while a background sub-agent or command is still running:** this session is not woken again,
and the chain stalls. Wait for each one in the foreground.

This is a LANDING. The chains are finished, and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own),
  and common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x25-land` after every commit) and the trailer.

**Base:** `93006d946` = release/next (`93006d946`, the Python 3.14 floor). Every chain was built on it.

**Inputs, all on origin.** Read each chain's report whole before you start:

| Chain | Arc (report: `out/x25-<id>-report`) | Report's claim |
|---|---|---|
| limits | `origin/arc/x25-limits` (3 commits) | Holder = last claim on the book; a mint lands in one book write; wipe rows (`charges.jsonl` and `ledger.jsonl` retired, `charge_book.jsonl` and `cycle_ledger.jsonl` new). **Link 2 not done.** Landing key → `c88d15d3f80c0a58` |
| boxlog | `origin/arc/x25-boxlog` (1 commit; ignore `wip/x25-boxlog`) | A job is the fold of `jobs/box.jsonl`; `jobs/**` retired. It edited `holders.py::holder_of` and `hold_released` to read `read_box`. Landing key → `ec1e6b6a6f4a1556`, left uncommitted |
| store | `origin/arc/x25-store` (2 commits) | `store/doc.py::Doc` for four documents; one refusal rule for ledgers and line files |
| envacct | `origin/arc/x25-envacct` (1 commit) | `build_stores` is the one opener; ENVDOOR deferred |
| review | `origin/arc/x25-review` (1 commit) | Review on `Round.optimizer_facts`; `Reviewer` gone; every fingerprint and treatment digest re-keys; adds `read_model.py::closing_audit` |
| rows | `origin/arc/x25-rows` (6 commits) | Gate bootstrap; backend `_post_once`; `Worded(covers=)`; `_computed_return_type` gone; `lacks_api_key` moved down |

x25-potter is still running. It lands in the next landing, not here.

## On `arc/x25-land`

Cherry-pick each arc's commits with `-n`, in this order: limits, boxlog, store, envacct, review, rows. Then make one
commit per chain, so a later bisect names the chain.

**The conflicts already known:**
- **`holders.py::holder_of` / `hold_released`:** limits' intent wins: the holder is the book's last claim. Boxlog's
  job reads stay through `read_box` wherever a job's state, not its holder, is read.
- **`data_root.py`:** keep limits' three retired rows and boxlog's `jobs/**` retired row plus its `jobs/box.jsonl`
  SURVIVOR row. Regenerate one landing key, and name it.
- **`read_model.py`:** boxlog says "a non-JSON box line refuses every read (the `LineIndex` policy)". Store replaced
  that policy with one rule: block only the named folds, from that line on. Put the box fold on store's rule and test
  it. That closes boxlog's row.
- **`domain/phases.py`:** rows' `Worded` against any state boxlog added.

**Rows to file from the reports** (each with root and re-test, as the reports word them):
- limits: "Limits as holds", link 2. It replaces the stale "waits for the wipe" wording.
- boxlog: the command id rides only a queued line; the box log grows without bound and refolds on a cold start.
- store: `UserStore` keeps its document by hand.
- review: `ReviewReading.check_ids` is read by no one.
- envacct: the ENVDOOR re-cut and the `tenant_stores` row.
- File limits' first and third symptoms as rows too:
  - a live job holds its cycle until it is released, so a superseded parent stays held during its fork;
  - a mint's reserve is not on the book between its ask and LAND, so LAND can refuse after planning: a torn mint.

**Shared files, fenced at the def in the briefs, where the intents meet:**
- **`holders.py`:** boxlog owns the job reads; limits owns `holder_of` and `hold_released`.
- **`wallet_store.py`:** limits owns the wallet; store owns `GrantStore`.
- **`read_model.py`:** store's one refusal rule. Rebase any reader boxlog added onto it.
- **`domain/phases.py`:** rows' `Worded`. Rebase any producer state boxlog added onto it.
- **`scripts/gate.py`:** rows' bootstrap pin, plus the caps below.
- **The data root's rows:** limits drops charges and ledgers; boxlog drops the jobs dir. Keep both drops and one
  landing key.

Keep both intents everywhere.

**The Windows caps** (CI on `93006d946` went red: offline-run-controlled peaked at 495 of its 460 MB cap). On 3.13 it
had already peaked at 459–460. 3.14 raised every Windows peak 6–9%: pytest 380→416, offline-run 1152→1228. A cap
re-derives from a fresh peak; trimming code to fit is the wrong fix. In `scripts/gate.py` and `scripts/processes.py`,
set:
- `offline-run-controlled` `mb=545  # 495, Windows CI under 3.14 (93006d946)`;
- `pytest` `mb=460  # 416, Windows CI under 3.14 (93006d946), 38 MB above as before`;
- `_OFFLINE_RUN_BASE_MB` and `_OFFLINE_RUN_CHILD_MB` scaled by 1.07 (1228/1152), rounded up, each with its comment
  naming 3.14.

Then:
1. **Regenerate, never hand-edit:**
   - `python scripts/build_specs.py`;
   - `python scripts/gate.py --only ts-types`;
   - the served contract and the landing key;
   - `python scripts/gate.py --only offline-run`.

   Every behaviour-key move must match a chain's report (review re-keys every optimizer). An unreported move is a finding: name it
   with its leg.
2. **The ledger:** close what the reports closed; fix stale citations; file each "Rows to file" with its root and
   re-test. Record the recon's six symptoms (`RECON-backbone.md` § 5) only where no chain closed them.
3. **`CHANGELOG.md`:** only what a user sees. The wipe goes in a user's words: "Campaigns and drafts from before this
   version are cleared; measurements and caches are kept. Queued and past jobs are cleared, and today's launch
   quota restarts."
4. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. Any raise is a finding, with its
   reason in the body.
5. `python scripts/gate.py --changed` green after each chain's commit. The full gate once at the tip.

Each commit body (under 1000 characters) carries:
- the chain's gist and its −/+ `promptpotter/` lines;
- key, contract and landing-key moves;
- the wipe it names (counted rows);
- ledger moves.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x25-land`. Never push `release/next`.

**Report** (`out/x25-land-report`, at most 250 words):
- the commits, with +/− by area;
- each conflict and its resolution;
- key, contract and landing-key moves;
- the wipe as rows;
- the baseline;
- the gate's result;
- anything not done, and why.

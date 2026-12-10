# fx-night-a: the night's critique, its holder, harbor and wording findings

**BASE:** `43d5bac0b` (release/next with g3-schedule, s2-holders, wb1-electionc and n100's two commits landed).
`common.md` binds you; where it differs, this brief wins.
**SPEC:** a review of the night's six landings (`36cdda033`, `a2adc1f96`, `d28899d68`, `facbbd4c8`, `fb4f416d0`,
`43d5bac0b`) read these off the code. **Each is a claim, not a fact: reproduce it first** (a failing rule row, an
edge fact, or a quoted line that proves it at BASE), then fix the root. Drop a claim that does not hold, and name it
in the report.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** ship the root, never the patch. Readability and navigability outrank lines. No new dependency.

## Findings (one link each, unless two share a root)

1. **A rebasing run's parent cycle is unheld between the fork's LAND and the parent's stop.**
   - `infrastructure/holders.py:127` holds the hop the job sits on now.
   - `bench/fork.py:219` (`cut_run_fork`) lands the job on the fork before `runner/entry.py:288-296` (also
     `:186-191`) writes the parent's REBASED stop through `close_cycle`.
   - In that window `reaper.py:65-67` (any machine launch's sweep, or the server tick) can declare the parent
     `producer_vanished` and void its inbox, and `admission.py:215-216` `refuse_taken_cycle` no longer refuses a
     resume of the parent.
   - Same shape: `admission.py:412-415` releases a pass's job and only then runs `RunBoundary.release`'s
     `void_inbox(hop)` (`run_phase_control.py:194-195`) on a cycle a new launch may already hold.
   - Root: the parent's stop is filed in the same gated step as the LAND, and a boundary's void runs before the
     release that frees the cycle.
   - Fix the stale text too: `initialization/open_cycle.py:111` and `:174`.
2. **`held_per_stratum` means two things.** `application/datasets/loaders.py:115,140` appends a held tail;
   `connectors/harbor.py:1411-1412` makes the whole panel the held rows. Root: one meaning, the bank's. A panel
   yields its cut and its held tail through the bank's channel, or the role becomes its own declared field. A
   definition never reads a size's presence as a role.
3. **The nemo-gym verifier echoes the agent's answer into the log the connector greps for machine faults.**
   - `assets/panels/nemo-gym/native/tests/rollout:14` prints the answer into `test-stdout.txt`.
   - `connectors/harbor.py:784-785` reads that file's `_FETCH_FAILURE` lines as a download fault.
   - An answer holding "Failed to establish a new connection" is re-bought, then filed as an infrastructure fault.
   - Root: a fault is read only where the verifier wrote no reward; also keep agent text out of the verifier's
     stdout.
4. **`infrastructure/dataset_hub.py:37` splits JSONL with `str.splitlines()`**: a U+2028 inside a row splits it.
   Split on `"\n"` only. Also: `domain/dataset_source.py:87-88` `row_value` raises a bare `KeyError` on a path the row
   lacks, while the module types that refusal. Raise the typed one, naming the path and row.
5. **`MeasurementRole.ADOPTED` also files GEPA's minibatch parent read.** `bench/node_context.py:329` sets it;
   `optimizers/gepa/members.py:178` calls it on a front member that is not the adopted. Root: the role names what
   both reads are, or the proposer's read takes its own role. A role rename moves the landing key, so ship one
   step that translates the archive.
6. **The e2e starter waits forever and defaults a home it did not make.**
   - `webapp/e2e/start.mjs:94-105` loops until health answers or the server exits, and nothing bounds a check.
     Have it print which server it still waits on, at each beat.
   - `webapp/e2e/world.ts:3` `COLD_HOME ?? ""` and `start.mjs:19,127,144`: an adopted cold server
     (`PP_E2E_COLD_BASE_URL`, `e2e/README.md:70`) gets this tree's tmp home. Root: `start.mjs` refuses
     `PP_E2E_COLD_BASE_URL` without `PP_E2E_COLD_HOME`, and `world.ts` throws when it is unset.
   - Fix README `:66`.
7. **Lines and names the diffs made false:**
   - `maintenance/steps.py:1129`: its section header names `16828393 → 13c7e830`; the row is `9bc56f87 → 29d8a752`.
   - `maintenance/archive_maintenance.py:42-45` labels a paid call "a mint" (`job.hop is None`). Name each job by its
     kind.
   - `webapp/e2e/spend/run.spec.ts:75` names the deleted `reuseExistingServer`.
   - `pyproject.toml:132` credits a lazy import to `dataset_hub.py::source_rows`; it sits in `from_hub`. Edit only
     that line of `pyproject.toml`.
   - Top-up text for the deleted `Test.top_up`: `docs/developer/node-standard.md:77`,
     `docs/methods/candidate-elimination.md:33,132,229`, `docs/methods/verdict-resolution.md:282-283`.
   - Dead option: `infrastructure/store/campaign_store.py:303` `hold_group(..., job_id: str | None)` and
     `initialization/mint.py:512`. `mint` has one caller, which reads `openings[0]`.
   - The lease rule spelled by hand at `campaign_store.py:313-314`, beside `wallet_store.py:200`
     `money_on(...).leased(...)`: one read serves both.
8. **Three texts say a wipe keeps the grant and the money book; decision 0011 says it takes them** (the § 05 row in
   `docs/specs/code-debt-cleanup.md`): `presentation/cli/main.py:563` (`reset --help`),
   `maintenance/landing.py::_grants_on_books` and `campaign_store.py::claim_campaign_id`. Make them read 0011. Delete
   `_grants_on_books` unless a landing still needs it, and name the one that does.

## Owns
The files these findings name, their tests under `tests/rules/` and `tests/edges/` (new files or the existing
`edges/` files only), the docs they name, and the `code-debt-cleanup.md` rows they close or file.
**Runs beside you:**
- `t1-tiers-2` owns `tests/test_security.py`, `tests/test_identity.py`, `tests/test_scoring.py`,
  `tests/factories.py`, `tests/conftest.py`, `tests/CLAUDE.md` and the files they become.
- `t2-journeys` owns `scripts/offline_run.py`, `scripts/gatehouse/graph.py`, `tests/journeys/` and `pyproject.toml`'s
  pytest block.
**Never touch** those files. Running `offline_run.py` is fine. A fact you need in one of those files goes in a new
`tests/edges/` or `tests/rules/` file named for its production path. Never touch `domain/run_standing.py` or
`domain/ruler.py`: the ladder findings wait for a later chain.

## Proof
- `gate.py --changed` per link, and the full gate once at the tip.
- equals-main: name every leg that moves and why. Link 1 may move `rebased`'s records, and link 5 the archive role.
- The landing key moves only if a link renames a filed field; ship its step.

**Push:** `arc/fx-night-a`. **Report** (`out/fx-night-a-report`, ≤400 words): links as +/−; each claim held or
dropped, with its proof; Moves; Rows closed; Rows to file; Symptoms.

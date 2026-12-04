# x26-land: land potter and wave x26 (limits as book holds, one worker entry, leases, the env door): the L4 freeze tip

**Never end your turn while a background sub-agent or command is still running:** this session is not woken again,
and the chain stalls. Wait for each one in the foreground.

This is a LANDING. The chains are finished, and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x26-land` after every commit) and the trailer.

**Base:** `29905fe3a` = release/next (`29905fe3a`, wave x25 landed). x26's chains were built on it. Potter was built on
`93006d946`, one landing earlier.

**This tip is the L4 freeze.** Nothing lands during the weekend's L4 episodes, so this tip must be whole: every wipe
in, the full gate green, every key move named.

**Inputs, all on origin.** Read each report whole:

| Chain | Arc (report: `out/<id>-report`) | Report's claim |
|---|---|---|
| x25-potter | `origin/arc/x25-potter` (9 commits, base 93006d946) | trusted(), one counter shape, true knob texts, one render per panel, one window rule (potter's requests move on 20 of its legs), `render` door gone. It re-keys all 5 optimizers |
| limits2 | `origin/arc/x26-limits2` (5 commits, 2 of them wip) | Coupon face and replay meters are book lines; `admit` is pure; reserve held from the ask. **Wipe:** `money_book.jsonl` and `cycle_events.jsonl` are the new names; campaigns and drafts go |
| money3 | `origin/arc/x26-money3` (on limits2's tip, 2 commits) | A replay's price only on `ReplayMetered`; the ledger names it by `replay_id`. One coupon door, `ChargeBook.grant`. **Wipe:** `token_usage` and `replay_metered` shapes; campaigns and drafts go |
| lease | `origin/arc/x26-lease` (2 commits) | Pin test; a faulted job's hold is a lease. It edits `holders.py::hold_released` |
| worker | `origin/arc/x26-worker` (2 commits) | `worker.py::work(job_id)` is the one entry; `JobSpec`, `LaunchedAs` and `QueuedLaunch` gone; launch ack is the `Applier` default. **Wipe:** `jobs/box.jsonl` line shapes |
| fork | `origin/arc/x26-fork` (on worker's tip, 2 commits) | `ForkCut` and `parse_cycle_start` gone; untaken forks named. `capo/diverged` loses its `fork_cut` decision (12→11) |
| append | `origin/arc/x26-append` (1 commit) | The box log refuses a line the fold cannot take. It edits `hold_released`, as lease does: keep both rules (a fault's hold is a lease; it drops once its producer's lock is gone) |
| envdoor | `origin/arc/x26-envdoor` (3 commits) | `paths.py::enter_home` at the process entries; `tenant_stores` gone; sign-in on the served `Root` |

## On `arc/x26-land`

Cherry-pick each arc's commits with `-n`, in this order: potter, limits2, money3, lease, worker, fork, append,
envdoor. Two chains were built on another arc's tip, so take only their own commits:
- fork: `arc/x26-worker..arc/x26-fork`;
- money3: `arc/x26-limits2..arc/x26-money3`.

Make one commit per chain. Squash limits2's two wip commits into its commit.

**Shared files, fenced at the def in the briefs:**
- **`opening.py`:** lease's `refuse_taken_cycle` and `slotless_opening`; worker's `ForkCut`.
- **`admission.py`:** limits2's `admit_money`; worker's command id on the launch line.
- **`spend_book.py`:** limits2's book; lease's `ChargeBook.money` liveness read.
- **`holders.py`:** lease's.
- **The process entries:** worker rewrote the worker's entry; envdoor's one line goes in it.
- **Potter on the new base:** review rewrote potter's `members.py::round_facts` as `review_facts`. Potter's links 1–9
  must keep the review's facts.

**Rows** (from the reports; file or close each, with its root and re-test as the report words it):
- **Close:** "Limits as holds"; the `home_from_env` row; `tenant_stores`; the ack effect; the queued-only command id.
  Also close the two x26-lease rows (append closed them) and worker's ForkCut row (fork closed it).
- **File:**
  - limits2's "the quota reads one thing off the box log";
  - envdoor's "the CLI's welcome branch enters twice";
  - append's "a faulted job is never filed ended";
  - fork's "a failed stop-stamp rides no write";
  - money3's symptom 1 as a row: `ChargeBook.grant` saves `grant.json` before the book line, so a crash between the
    two leaves the book's face stale. Root: the book line first; `grant.json` restates it.
- money3 closed limits2's coupon-door and replay-price rows: do not file them.

Keep both intents. Then:
1. **Regenerate, never hand-edit:**
   - `python scripts/build_specs.py`;
   - `python scripts/gate.py --only ts-types`;
   - the served contract and the landing key;
   - `python scripts/gate.py --only offline-run`.

   Every key move matches a report. Potter re-keys all five optimizers again; name the final keys.
2. **Run `gate --only offline-run` after each chain's commit**, not only at the tip. Potter's symptom: `--changed`
   never regenerates `served-values.generated.ts`. File it as a row with its root (the changed-set map omits the
   served-values build).
3. **The ledger:** close what the reports closed; file each "Rows to file" with its root and re-test.
4. **`CHANGELOG.md`:** limits2's wipe in a user's words.
   **`paper/README.md` § Decisions taken:** add, as decision 7: "**The format: two pages, two columns, with an
   abstract and small figures** (operator, 12-04). Nothing is written before results exist."
5. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. Any raise is a finding, with its
   reason in the body.

Each commit body (under 1000 characters) carries:
- the chain's gist and its −/+ `promptpotter/` lines;
- key, contract and landing-key moves;
- the wipe;
- ledger moves.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flake:
`webapp/e2e/cold/launch.spec.ts:34`. Rerun it alone up to 5 times and report each result.

**Push:** `HEAD:refs/heads/arc/x26-land`. Never push `release/next`.

**Report** (`out/x26-land-report`, at most 250 words):
- the commits, with +/−;
- each conflict and its resolution;
- the final keys, contract and landing key;
- the wipe as rows;
- the baseline;
- the gate's result;
- anything not done, and why.

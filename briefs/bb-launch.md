# bb-launch: move N10, a launch is request, admission, opening; INIT is one package (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N10**, § 3's `[N10]` lines, § 7's hub rows naming N10, § 8's rows mapped to N10, and § 10's items
naming it. N4, N5, N6 and N9 have landed: a run reads one context, its end is one value, the store has one
append door, and `initialization/wiring.py::bind_resolution` is the one resolution.

**The root.** A launch is minted along more than one path: `jobs/mint.py`, `jobs/launcher/{mint_and_start,
checkin,head_to_head}.py`, `runner/run_init.py` and `initialization/`. A held budget is spelled in
`jobs/{quota,shares}.py` and `llm/spend_book.py`. Make a launch three acts (request, admission, opening)
with INIT as one package (`initialization/{mint,open_cycle,group}.py`), and make the bound chain the hold
tree (`jobs/holds.py`). `bench/resume_and_fork/*` becomes `bench/{resume,fork}.py`. `_ENCLOSED` stays:
naming a nested hold's kind changes how existing charge-book lines read, and that rides W.

**SURVIVORS.** `job` and `queued launch` are SURVIVOR rows (`infrastructure/data_root.py`). Their bytes
stay unchanged, or the move ships a one-shot migration under the landing (`docs/decisions.md` § 0011)
with a fact that lands the last shape. Name which one you chose.

**Carry these rows:**
- (area 06) "A head-to-head's arms share one launch span". Root: an arm is a launch of its own.
  Re-test: pausing one arm leaves the other's control running. **Tie-break:** if this moves a request,
  a decision or a SURVIVOR byte on any leg, leave the row open and name the leg and the mechanism. Do
  not re-key or wipe for it.
- (bb-keyset) `domain/money_text.py::money_text` is a function that shares its module's name. No member
  binds it, so the rename is free.
- (backbone § 5 V1) `launcher/opening.py`'s `TYPE_CHECKING` import of `bench.resume_and_fork.fork_siblings.ForkCut`.
  Cut it.
- (bb-resolve) "prices a draft", the knot `jobs.quota.sends_on` holds (2 `ladder_edges`).

Owns: § 4 N10's file set, with its tests and docs. Running beside you:
- `bb-fold` (N7) owns `served_dashboard.py` and `store/account_spend.py`, except the symbols N10 moves:
  `fork_remainder` and `spend_counts`, which go below `served_dashboard.py`, plus the hold and
  spend-book reads in `account_spend.py`. N7 lands first and the orchestrator resolves the overlap, so
  keep your edits there to those symbols and name each one in the commit body.
- `bb-pass` (N8) is file-disjoint from you. The origin pass is its job (`runner/{loop,measure}.py`), and
  `runner/round.py::run_init` is its function, not your module.
- `bb-fold` keeps the names of the `ledger_scan`/`money_fold` symbols it moves, and re-points their
  import lines in your files (`jobs/{mint,quota,shares}.py`, `runner/{entry,run_init}.py`,
  `llm/spend_book.py`, `head_to_head_price.py`). At landing its import lines win, and your logic stays.
- N11 (`runner/inner/{spawn,tasks}.py`, `initialization/open_cycle.py`) waits for you.

The five entry points (CLI, `/potter-run`, `embedded_run.py`, REST API, webapp) reach the one mint. Name
each door's path to it in the report, as bb-resolve did.

No wipe, no re-key: equals-main shows decisions AND requests unmoved for every leg, `--derived` is
unmoved, and every digest is unmoved. If one moves, stop and report it with the leg; do not re-key.

Done when:
- one function mints a launch, and `git grep` shows no second mint path (name the command);
- `jobs/mint.py` and `runner/run_init.py` are gone, and `jobs/launcher/` keeps the asks alone;
- equals-main and `--derived` are unmoved for every leg;
- the package lines are given against ≈ −650, with `type_cycles` and `ladder_edges`;
- the full gate is green.

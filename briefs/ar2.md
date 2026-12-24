# ar2: what the release left behind in the web app, the scripts, the tests and the deploy

You are chain **ar2**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Your half: `webapp/`, `scripts/`, `tests/`, `deploy-linux/`, `.github/`, the hooks and tool settings at the root.** `ar1` reads the other half beside you. Two repair chains of the web app (`jw1`, `wk1`) are not in your base yet: a page they changed is left as it is (`git diff --stat 8e6cc094a origin/wip/jw1 origin/wip/wk1` names them).
- In the web app look also for: a served field nothing draws and a drawn one nothing serves, a style no element carries, a component one caller has left, a store value nobody reads.
- **Model: Opus. BASE: `76013c8b84384d296d099cf976ac823c452c900c`** (the join of the last wave on checkpoint 13): `git checkout -B arc/ar2 76013c8b84384d296d099cf976ac823c452c900c`.
- **The task: read what the release's commits said they were doing, and find where that is not true today.** Some 330 commits stand between `origin/main` and your base, written in days by many authors who did not see each other's work. A linter cannot see that
  a sentence stopped being true, that a key lost its last reader, or that a scaffold still stands. Find what each removal, rename, move and change of direction left behind, and take it out.
1. `git log --reverse --format='%h %s' origin/main..76013c8b84384d296d099cf976ac823c452c900c`: read every subject; pull a body for each that removes (delete, drop, retire, gone, no longer), renames or moves, says "first", "until", "for now", reverts, or changes what something means.
2. For each flagged commit write one checkable sentence of what must be true now, then test it **by reading the consumer, not the artifact**: did a reader, a key, a setting, a dependency's reason, a doc sentence, a CLAUDE.md rule, a comment, a changelog line, an error text or a
   test survive its subject? Confirm every "no reference" with a second search of another shape, over code, `.md`, `.yaml`, `.json`, `.toml` and the web app.
3. **Fix the mechanical ones at their root**, one kind of residue one commit: the dead helper with its test, the parameter every caller passes alike, the sentence that names what is gone, the comment that tells history. Nothing that moves a decision, a request, a price or a stored byte.
   A judgment call is a line in the report; more than one edit in a file you do not own is a row under its root in `docs/specs/code-debt-cleanup.md`. That ledger is not residue, but re-check a row you lean on: one that is no longer true goes, with the commit that closed it named.
4. **The measure is net lines gone and false sentences gone**, not findings. Do not reword a sentence that is true; do not touch the CHANGELOG (another chain ends it).
- **Four chains change these files beside you; leave them alone and report what you see there:** `presentation/cli/commands/launch.py`, `application/evidence/head_to_head.py`, `application/command_reading.py`, `application/commands/launching.py`, `scoring/formula/compiler.py`,
  `scoring/sample_measurement.py`, `initialization/{mint,open_cycle,wiring}.py`, `maintenance/landing.py`, `infrastructure/store/wallet_store.py`, `domain/{money_fold,phases,bank}.py`, `domain/records/money.py`, `connectors/`.
- **Proof:** `python scripts/gate.py --changed` a commit; at the tip `--py --web --against 76013c8b84384d296d099cf976ac823c452c900c` once: every leg unmoved. **Push** `wip/ar2` after every commit, `arc/ar2`, `out/ar2-report` (under 45 lines: each fix with the commit it traces to, net lines by kind, then the
  holds). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

# x27-migrate: run data migrates at landing, from v0.9.1's shapes to the tip's

**BASE:** `a488437e0` = release/next: v0.9.1, then `a3a0c9c7c` (deps and security docs), then x23–x26 landed. Its
landing key is `a7051508…`, and `out/x26-land-report` lists x26's wipe, which you now turn into steps. `common.md` binds you; where it differs, this brief
wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

## The decision (operator, 2026-12-04)

"Would be better to start migrating the data by default. About time." It includes today's reshapes: the desk's
campaigns, and at the next release the live box's, must carry over from v0.9.1 (`f5d69a248`, landing key
`f61d4c9329e8295a`) to this tip. Nothing is wiped.

**The shape of a migration:**
- A migration is a **step keyed by the landing key it leaves**: `f61d4c93… → …` and onward, one step per landing-key
  move whose on-disk shapes changed.
- The landing walks the steps from the key the data was written under to the current key. Each step is a pure
  translator over the files its data-root rows name, run once, before the landing's proof.
- **The code still reads one shape.** No reader of two shapes, no shim, no fallback. The step is the only place an
  old shape is named, and it lives beside the landing (`application/maintenance/`), keyed so it is plainly a step.
- A file that a step cannot translate refuses the landing loudly: it is named, and nothing is dropped silently.
- A key move that changed no shape gets an empty step: a key and a one-line reason, no code.
- `jobs/**` from before the box log: a finished job's history translates to box lines where its files allow it. A job
  file with no live process translates as ended. Make a live job at landing refuse, as the landing already does.

**The key moves to cover** (`git log --format='%h %s' f5d69a248..HEAD -- promptpotter/application/maintenance/landing_key.json`):
- x23 land1 `bcaeb988e` (book, box, launch verbs);
- x23 land2 `f2e33680e`;
- x24 land1 `deef3b3b2` (money, journal, terminal);
- x25 limits `31440610f`: `charges.jsonl` → the book; the cycle ledger's holder line goes;
- x25 boxlog `11acafccd`: `jobs/**` → `jobs/box.jsonl`;
- x26:
  - limits2: `money_book.jsonl`, `cycle_events.jsonl`, `Granted` and `ReplayMetered` lines;
  - money3: the `token_usage` and `replay_metered` shapes, paired by `replay_id`;
  - worker: box line shapes;
  - fork: `fork_cut` decisions go.

The chains' reports name each one (`git show origin/out/<id>-report:report.md`). Money3 and limits2 already wrote
base-home translations to run their equals-main ("222 replays paired"). Reuse that logic; do not rewrite it.

## Owns

- `application/maintenance/` (the landing and its new steps);
- `infrastructure/store/data_root.py` (the row grammar: rows that were RETIRED for a wipe now MIGRATE);
- `scripts/offline_run.py`'s `--against` translation, if it should call the steps instead of its own;
- the policy lines:
  - `CLAUDE.md` § Non-negotiables, the two bullets "No backward compatibility…" and "Any data may be wiped…";
  - `infrastructure/store/CLAUDE.md`;
  - `docs/decisions.md` § 0011;
  - `docs/operations/persistence-and-state.md`.

  Reword them to the decision above: one shape in code, migration steps at landing, and a wipe only on the operator's
  word.
- `CHANGELOG.md`: the unreleased entries from x25 and x26 that say campaigns, drafts, jobs or the quota are cleared
  now say they carry over. One plain line: "Your campaigns, drafts and money carry over: the update migrates them."
  If the quota restarts, keep that line.

## Links

1. **The fact, red at base:** a home written by v0.9.1's code (`git worktree add` at `f5d69a248`; run its offline
   world's campaign legs into a home) lands at the tip with no file dropped.
   - The tip then reads its campaigns: `cycles`, `evidence`, and `resume` of a paused one, which continues.
   - Its money totals equal what v0.9.1 read.
   - Repeat it from `29905fe3a`'s home (x25's shapes).
2. **The mechanism:** the step registry keyed by landing key, the landing's walk, and the loud refusal.
3. **The steps,** one per key move above.
4. **The policy text,** reworded.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED (the steps change
  no behaviour).
- The fact above for both old homes.
- `land-data --dry-run` on a migrated home lists each step and its counts.
- `gate.py --changed` per link; the full gate once at the tip.
- **The release checks at the tip:** `python scripts/gate.py --release` (pip-audit on the 3.14 `uv.lock`, npm
  advisories, open Dependabot alerts).
  - Your base already carries `5b00bbc3c`, right after v0.9.1, which closes Dependabot #176 and #177. The two alerts
    stay listed as open until main moves; expect that, and say so.
  - Any other advisory goes in the report, with its package, its GHSA and the fixed version. Do not fix it in this
    chain: its fix joins the deps commit.

**Push:** `arc/x27-migrate`. Your **report** (`out/x27-migrate-report`, at most 250 words) covers:
- the links, as +/−;
- each step, with its key, the files it touches and its counts on the v0.9.1 home;
- what refuses loudly;
- the gate's result;
- Rows to file;
- Symptoms.

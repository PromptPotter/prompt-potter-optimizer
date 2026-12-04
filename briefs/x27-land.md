# x27-land: land migrate, notice and seat, close notice's two loose ends, and regroup the history (hygiene-3)

**Never end your turn while a background sub-agent or command is still running:** this session is not woken again,
and the chain stalls. Wait for each one in the foreground.

This is a LANDING plus a history regroup. Where this brief and `common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x27-land` after every commit) and the trailer.

**Base:** `a488437e0` = release/next `a488437e0`: v0.9.1 `f5d69a248`, then `a3a0c9c7c` (deps and security docs), then
x22–x26 landed. All three chains were built on it.

**This tip is the L4 freeze.** The operator's data migrates onto it right after, and the weekend's authored trials
run on it, so it must be whole: the full gate green and every key move named.

**Inputs, all on origin.** Read each report whole (`git show origin/out/<id>-report:report.md`):

| Chain | Arc | Report's claim |
|---|---|---|
| x27-migrate | `origin/arc/x27-migrate` | Run data migrates at landing: steps keyed by landing key, from v0.9.1's key to the tip's; one shape in code; the policy reworded |
| x27-notice | `origin/arc/x27-notice` (1 commit) | `release_notice.py`: PyPI's yank reason and vulnerabilities reach all five entry points; switch `RELEASE_CHECK` |
| x27-seat | `origin/arc/x27-seat` (1 commit) | Under `author`, no opener walks whose writes nothing walking reads; the bench's stops still bind |

## 1. Land: one commit per chain, in the order migrate, notice, seat

Cherry-pick with `-n`. Shared files:
- `CHANGELOG.md` (all three): keep every line.
- `scripts/complexity_ledger.py` (all three): set `BASELINE` to the values measured at the tip; any raise carries its
  reason in the body.
- **Generated files** (specs, ts-types, the contract, the landing key, offline-run): regenerate them, never merge
  them.

## 2. Close notice's two loose ends inside its commit

The mechanism lands whole:
- **The first `/me` of a day waits up to 2×3 s on PyPI inside the read.** Root: the server refreshes the check in the
  background (at start, then daily), and `/me` reads the last answer. Until the first answer arrives, that is unknown.
  The CLI's one-shot read stays as it is.
- **"Newer" reads as "PyPI's latest differs from this release".** Root: one release-order rule that the check and
  `maintenance/landing.py::_release` both read (after migrate, which owns `maintenance/`).
  - Fact: an installed prerelease above the latest is not "newer".

## 3. File seat's rows

In `docs/specs/code-debt-cleanup.md`, each with its root and re-test:
- `RoundWalk.walked` returns a 3-tuple, read as `walk.walked[2]` (`runner/round.py`). Root: named fields.
- `optimizer_manifest.py::_walk`'s closure counts L2/L3 as reached under `author` from the static roster. Root: the
  closure reads the walk.

Migrate filed no rows. One policy line it left stands against the new rule: `docs/decisions.md` § 0011's bullet
**"Run data is disposable; a survivor is not."** Since 12-04, run data migrates too. Reword the bullet so the
survivor distinction says only what it still decides: what a wipe on the operator's word keeps. Then grep
`CLAUDE.md`, `docs/` and `.claude/` for "disposable", "may be wiped" and "wipes the run data", and fix any other
line still saying it.

## 4. Re-cite four comments by name, not by hash

They cite `93006d946`, a hash that today's rebase already retired:
- `scripts/gate.py` (two caps);
- `scripts/processes.py`;
- `tests/test_security.py`.

Cite "x24's landing (Windows CI under 3.14, 2026-12-04)" or the equivalent, because hashes rot at every regroup.

## 5. The regroup (hygiene-3)

The plan below comes from a read-only diagnosis of `f5d69a248..a488437e0`.
- **`a3a0c9c7c` stays first and keeps its hash.** It is the patch lane.
- Rebuild everything after it as **contiguous folds only**, with the final tree equal to step 1–4's tip:
  - `eabb60a8e` + `cf3768704` → `refactor(x22): land scoring, tree, holds, onepass; PY_START vouches`;
  - `934d34f38` + `1f95ff2ab` + `769e2a076` → `feat(money): every limit is a hold on the book; a fault's is a
    lease`;
  - `cd5a8dedd` + `a488437e0` → `refactor(paths): the install's home is entered once; x26 rows filed`;
  - cut the bodies of `f2f9e8533` (1147 characters) and `ea10fa2d9` (1003) under 1000;
  - every other commit stays one commit, in order, with its message unchanged; then your x27 commits.
- Verify with `git diff <regrouped tip> <pre-regroup tip>`: it must be empty.

## Proof at the tip, once

- The full `python scripts/gate.py` green, or exactly what is red and why. Known flake:
  `webapp/e2e/cold/launch.spec.ts:34`. Rerun it alone up to 5 times and report each result.
- Migrate's fact, rerun at the tip: a home written by v0.9.1 lands with no file dropped, and its money totals equal.

**Push:**
- `HEAD:refs/heads/arc/x27-land`: the regrouped history, `f5d69a248..HEAD`;
- also the pre-regroup tip as `arc/x27-land-flat`, as a fallback.

Never push `release/next`.

**Report** (`out/x27-land-report`, at most 250 words):
- the commit list after the regroup, with count and +/−;
- each conflict and its resolution;
- the final keys, contract and landing key;
- the baseline;
- the empty diff between the two tips;
- the gate's result;
- anything not done, and why.

# x24-land1: land MONEY, JOURNAL and TERMINAL on release/next, under the readability bar

READINGS2 has not reported, so it lands with the sweeps in x24-land2. Do not land `wip/x24-readings2`.

This is a LANDING. The chains are finished, and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x24-land1` after every commit) and the trailer.

**Base:** `4e10cf744` = release/next, the prose refill (`style: prose refilled at 120 columns`). All three chains were
built on it.

**Inputs, all on origin:** each chain's arc and its report (`git show origin/out/x24-<id>-report:report.md`). Read each
report whole before you cherry-pick. Its Rows closed, Rows to file, CHANGELOG, Decided in-run and Stops sections are
your landing list.

| Chain | Arc | Report's claim |
|---|---|---|
| money | `origin/arc/x24-money` (4 commits) | −171; one `Amount`, one fetched-list read, small folds |
| journal | `origin/arc/x24-journal` (7 commits) | −212; `timestamp` on `CycleRecord`; `file_kinds.py` leaf + `CycleLayout` row table; one `RowTail`; one-caller wrappers and helpers inlined |
| terminal | `origin/arc/x24-terminal` (2 commits) | −78; the stop block names bench status and error kind (fix); CLI flags said by their models |

**On `arc/x24-land1`:** cherry-pick each arc's commits (`git log --reverse BASE..origin/arc/x24-<id>`) in the table's
order, with `-n`. Their files are disjoint; a test conflict keeps both intents.

**JOURNAL's landing tasks, from its report:**
- **mypy is red** at its tip: `scripts/complexity_ledger.py:581` imports `FoldedLines` and `Parsed` from `data_root`.
  Point the import at `promptpotter.infrastructure.store.file_kinds`.
- **`landing_key.json` moves** `ad06599d5968c9e1` → `bed2839e795911e9`, because campaign rows are now named by layout
  attribute. Regenerate it and name the move in the commit body.
- **Run data:** record field order moved (`timestamp` first). No reader or hash depends on it, so there is no wipe.
  Confirm this with the offline run.
- **The gate needs the pinned uv** first on `PATH`. A system uv 0.11.32 fails `uv export --frozen`.

Then:
1. **Apply the readability bar below to all three chains' diffs.** This is the one judgment step of this landing.
   MONEY's `infrastructure/llm/send_pacing.py` is a known case: `_cooldown_s`, `_provider_words`,
   `_parse_tpm_overflow`, `_parse_int_header` and `parse_retry_after` were inlined into dense lines. Restore what the
   bar says to restore.
2. **Regenerate, never hand-edit:**
   - `python scripts/build_specs.py`;
   - `python scripts/gate.py --only ts-types`;
   - the served contract and the landing key;
   - `python scripts/gate.py --only offline-run`.

   No report claims a behaviour key move, so any move is a finding: name it with its leg.
3. **The ledger, `docs/specs/code-debt-cleanup.md`:**
   - close what the reports closed;
   - fix the citations they made stale;
   - file each "Rows to file" at the end of its section with root and re-test. That includes MONEY's "Limits as holds
     on one book" (waits for the backbone wipe) and TERMINAL's "The review rides no served channel".
   - add one row of your own: **"Imports stay as from-imports"**. The operator declined module-qualified imports on
     12-03 (measured −1,421, sound), on readability grounds. Record it so no survey proposes it again.
4. **`CHANGELOG.md` [Unreleased],** in a user's words, short:
   - TERMINAL's two lines (the stop block's bench status and error kind; the CLI flags' help);
   - any user-visible line the other reports name.
5. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. Any raise is a finding.
6. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x24): land money, journal, terminal`. Body:
   - each chain's gist in one clause, with its −`promptpotter/` lines;
   - the readability pass: defs restored and lines given back;
   - `package_lines` old → new;
   - key moves, wipes and ledger moves.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x24-land1` (one commit on the base). Never push `release/next`.

**Report** (`out/x24-land1-report`, at most 250 words):
- the commit, and its +/− by area;
- the readability pass, as counts plus the five largest restorations by name;
- each conflict and its resolution;
- key and contract moves;
- the baseline;
- the gate's result;
- anything not done, and why.

## The readability bar (operator, 12-03; it binds this landing)

"We don't purely count LOC as our best solution. Ease of development is actually more important, and quick
readability and navigability." A line saved that makes code slower to read or harder to navigate is a loss.

Walk every def the chains inlined, merged or folded, and every named local they removed (`git diff BASE <arc> --
promptpotter`, read hunk by hunk). For each one, **restore the base's named helper or local** (its name, its call,
its docstring if it had one) when any of these holds:
- **Its name stated a step or concept a reader would look for:** a backoff, a parse of X, a provider's words, a rule,
  a threshold, a unit.
- **The inline produced a line a reader must decode:** a walrus inside a condition, two or more operations chained on
  one line, a nested comprehension with slicing, or a ternary inside an argument list.
- **It was a navigation target:** named in a doc, a test, a comment, a log line or an error message, or a likely
  go-to-definition target from another file.
- **Its body now appears at more than one site.**

**Keep the inline** where the helper was a pure forwarder, or a one-liner whose body reads as plainly as its name: a
plain constructor call, one attribute read, a `dict.get`. Also keep every cut of restating prose and every one-line
answer description, unless the description now says less than a reader needs to use the field.

When in doubt, restore. Report the count: defs restored (+lines), inlines kept, locals restored.

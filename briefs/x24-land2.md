# x24-land2: land READINGS2 and the three layer sweeps on the area landing, under the readability bar

**Never end your turn while a background sub-agent or command is still running:** this session is not woken again,
and the chain stalls. Wait for each one in the foreground.

This is a LANDING. The chains are finished, and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own), and
  common.md's ledger limit. The ledger is yours here.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x24-land2` after every commit) and the trailer.

**Base:** `deef3b3b2` = release/next = `origin/arc/x24-land1`, the area landing (MONEY, JOURNAL and TERMINAL). It already
applied the readability bar to its chains: 28 defs restored (+197). Its full gate is green. The sweeps were built on the prose refill (`4e10cf744`), so the area landing is the only drift. Read its body
first.

**Inputs, all on origin:** each sweep's arc and report. Read each report whole.

| Chain | Arc | Report's claim |
|---|---|---|
| readings2b | `origin/arc/x24-readings2b` (1 commit) | −491; reading prose to the caps, `LineRate` built once, `_ENTRIES` as rows; already readability-judged; one row to file (`RankAgreement`'s unread `df`/`kendall_w`) |
| sweepdomain | `origin/arc/x24-sweepdomain` (2 commits) | −504; answer descriptions at one line; 6 helpers inlined |
| sweepapp | `origin/arc/x24-sweepapp-2` (2 commits; NOT `arc/x24-sweepapp`) | −1,003; ≈ −420 inlines, ≈ −195 carriers and locals folded, ≈ −290 descriptions |
| sweepinfra | `origin/arc/x24-sweepinfra` (3 commits) | −393; five code-only errors → base + code; `container_send` returns its usage; ≈ −358 inlines, carriers and restating docs |

**On `arc/x24-land2`:** cherry-pick each arc's commits in order, with `-n`.
- **Owned-file collisions with the area landing:**
  - SWEEPINFRA may have edited raise or catch lines of the code-only errors in MONEY's and other files.
  - SWEEPAPP touched files beside JOURNAL's.
  - SWEEPINFRA deleted `RejectedError`'s class from `application/commands/dispatcher.py`, which is SWEEPAPP's file.
    SWEEPAPP also edited that file.

  Keep both intents.
- **SWEEPINFRA's report** also names these landing tasks:
  - Delete the stale ledger row "An installed agent's tokens are read twice" (`code-debt-cleanup.md`, about line 669;
    find it by its title).
  - File its two Symptoms as one row: `infrastructure/backend.py::run_query`'s retry loop binds `data`/`spent` only on
    the break path, and `_wait_out_outage` takes a tuple whose half is already in scope. The root: the retry loop's
    answer is a value the loop returns.
  - The citation it re-pointed in `paper/evidence/ep04-wallclock.md` is outside `doc-claims`; leave it as it is.

Then:
1. **Apply the readability bar below to all three sweeps' diffs.** It is the main work of this landing, because
   inlining and folding were the sweeps' levers. Expect to restore a real share of SWEEPAPP's inlines.
2. **Regenerate, never hand-edit:**
   - `python scripts/build_specs.py`;
   - `python scripts/gate.py --only ts-types`;
   - the served contract and the landing key;
   - `python scripts/gate.py --only offline-run`.

   Any behaviour key move is a finding: name it with its leg. SWEEPAPP moves `recipe_code` (`datasets/loaders.py`,
   `tabular_ingest.py`), so held banks re-cut once: name it in the body.
3. **The ledger:**
   - close what the reports closed (SWEEPAPP closed `Applier.silent`);
   - fix stale citations;
   - file each "Rows to file" with root and re-test.
4. **`CHANGELOG.md`:** only what a user sees. The bank re-cut is one line if a user notices it.
5. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. Any raise is a finding.
6. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x24): land readings2 and the domain, application
   and infra sweeps`. Body:
   - each sweep's gist with its −`promptpotter/` lines;
   - the readability pass: defs restored and lines given back;
   - `package_lines` old → new;
   - key moves, the bank re-cut and ledger moves.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x24-land2`. Never push `release/next`.

**Report** (`out/x24-land2-report`, at most 250 words):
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

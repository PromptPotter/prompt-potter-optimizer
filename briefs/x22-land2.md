# x22-land2: land four finished x22 chains on release/next

This is a LANDING. The chains are finished and you add no new behaviour. Where this brief and `common.md` differ, this
brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main (each chain's report has its own),
  and common.md's ledger limit (the ledger is yours here).
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`, push
  `wip/x22-land2` after every commit) and the trailer.

**Base:** `f5d69a248dccacaf0e35860d6bc1be4e4ed30b04`, release/next = main = the v0.9.1 release commit, which carries `refactor(x22): land peers, rasch`.
The chains were built on `6894f5a55`; the base differs from it by that landing, four CSS lines in
`webapp/app/styles/domains/masthead.css` and the release commit (CHANGELOG cut to `[0.9.1]`, an empty `[Unreleased]`
above it; version 0.9.1).

**Inputs, all on origin:** each chain's commits below, and its report (`git show origin/out/x22-<id>-report:report.md`).
Read each report whole before you cherry-pick. Each report's Rows closed, Rows to file, stale citations, CHANGELOG and
Decided in-run sections are your landing list.

| Chain | Commits, in order | Report's claim |
|---|---|---|
| scoring | `d8ad55cc5` | package −232; one heartbeat bracket; no key moves |
| tree | `982fdf41f` `e90f98d15` | package −202; hierarchy descriptions cut; no key moves |
| holds | `3f28c208d` | package −73; `jobs/holds.py` deleted; no key moves |
| onepass | `b9ecedd03` `6ea711f60` | package −63; one-point pass is one procedure; no key moves; closes two § 03 rows |

**On `arc/x22-land2`:** `git cherry-pick -n` each commit in the table's order. Their package files are disjoint; a
`tests/` or docs conflict keeps both chains' intent.
1. Regenerate, never hand-edit: `python scripts/build_specs.py`, `python scripts/gate.py --only ts-types` (tree's cut
   descriptions move OpenAPI and TS doc comments only), then `python scripts/gate.py --only offline-run`. All four
   reports say no behaviour key moves: any move is a finding, named with its leg.
2. The ledger, `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md` and `scripts/complexity_ledger.py` comments:
   fix each stale citation the reports list (holds: `:360`, `:1001`, `roadmap.md:379`; scoring:
   `complexity_ledger.py:620` `read_pair` → `RoundPairs.read`). File each "Rows to file" row in full at the end of
   the section it belongs to: tree's `ProjectionEnvelope.sequence` (served, read by no one), holds' two
   `ProviderSend` builders in `wallet.py`, and onepass's § 03 row (`declare_line_bench` and `cycle_bench` read a
   line under two scorers). Delete the two § 03 rows onepass closes (the head-to-head grades each arm's bench
   twice; `BenchLine` cannot carry its draw).
3. `CHANGELOG.md` [Unreleased], in a user's words: tree's line (the hierarchy read's field descriptions are one line
   each, in the API docs). Scoring's shorter refusal sentences: one line only if a user reads them; codes and
   `details` are unchanged.
4. `python scripts/complexity_ledger.py`: set `BASELINE` to the measured values. One raise is decided:
   `p_unread_fields` 17 → 18, `ProjectionEnvelope.sequence`, served values stay served until the final-shape UI
   (operator decision); name it in the body. Any other raise is a finding.
5. `python scripts/gate.py --changed` green, then ONE commit: `refactor(x22): land scoring, tree, holds, onepass`. Body: each
   chain's gist in one clause and its −`promptpotter/` lines, `package_lines` old → new, the raise, no wipes.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why (known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`).

**Push:** `HEAD:refs/heads/arc/x22-land2` (one commit on the base). Never push `release/next`: the orchestrator moves it.

**Report** (`out/x22-land2-report`, at most 200 words): the commit and its +/− by area; each conflict and its
resolution; key and contract moves; the baseline change; the gate's result; anything a report asked of the landing
that you did not do, and why. The reports' Symptoms sections stay with the orchestrator: do not act on them.

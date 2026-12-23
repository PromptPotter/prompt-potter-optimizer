# ln7: a landing chain joins the reads line and the store line onto release/next

You are chain **ln7**. You build nothing new: you merge proven chains onto the landing tip and prove the merge. Read
`common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then the reports, each with
`git show origin/out/<id>-report:report.md`: ln3, h1c, h1f3, h1f4, h1d2, r24k, r24i, r24l. This stub wins over all.

- **Model: Opus. BASE: `71ad67f8a`** (`origin/release/next`; r24g landed in it). Start with `git checkout -B arc/ln7 71ad67f8a`. No check is red
  at base on Linux.
- **ln5 and ln6 merge the L4 line beside you, and land first.** A later chain joins you onto them. Do not rebase onto either.
- **Six commits, in this order:**
  1. **h1c** (`git diff --binary c276e84c6 6fb015cb1`).
  2. **h1f3 with h1f4** (`git diff --binary 0ac7a0245 ace8ebecc`), one commit: h1f4 closes the two rows h1f3 opened, so neither is filed.
  3. **h1d2** (`git diff --binary ace8ebecc 75fcb04be`), its two links as one commit.
  4. **r24k** (`git diff --binary eb88f9824 5954e9258`), its four links as one commit.
  5. **r24i** (`git diff --binary 8b96bc984 7c21f7bf1`), its five links as one commit.
  6. **r24l** (`git diff --binary 7c21f7bf1 993662b8e`), its three links as one commit, and the ledger.
- **The lead's rulings, all accepted:** h1d2's `graceful` in `application/` (the fault is filed as a fact; the log line is the operator's), its edits
  of the two judge files (a renamed call alone) and its raises; r24i's trail row, read by its own account and by the host; r24k's and r24l's growth.
- **Where they meet.** A dry merge of the reads line onto the base conflicts in seventeen files, among them `read_params.py`, `cycle_reads.py`,
  `read_inputs.py`, `cli/commands/reads.py`, `read-cache.ts`, `reads.ts`. r24g stands in the base as ln3 merged it and in the reads line as r24g left it:
  where the two differ, ln3's is the base's truth and the later chain's change is carried onto it. The store line conflicts in the ledger script alone. h1d2
  and r24l both edit `account.py` and `host_surface.py`: every wait is `Listening`, every read names its logs. Def by def, both intents stand; two that
  contradict: stop and report, never choose.
- **Every row that answers once must name what it folds** (r24k, at import): ln2's, ln3's and r24i's rows included.
- **Steps:** each chain's own, if it has one, re-keyed onto the tail in commit order; `landing_key.json` regenerated per commit; every step home walked to the
  tip. Say which commit moves the landing key, and why.
- **Generated files:** never keep a side. A moved behaviour key, `--digests` value, request or decision on any leg is a **stop**: nothing here may
  touch what a potter or L4 run does.
- Ledger: each chain's closed rows struck; r24l's "The evidence subject is a second served spelling of a cycle" re-tagged r24m; headers recounted. `BASELINE` set to the
  measured values, the reasons in the commit bodies. CHANGELOG lines as each report gives them.
- **Proof:** the full gate, `scripts/gate.py --py --web --against 71ad67f8a`, at commits 3 and 6; `--changed` between. **No red is allowed at the tip.** `--digests` and
  the five behaviour keys equal at base and tip, printed.
- **Deliver** `arc/ln7` and `out/ln7-report`, under 70 lines: the keys at base and tip, each conflict and its resolution, the gate's last lines, and r24l's three looks by
  eye as owed. h1d's links 3 and 4 stand on you next. **Push** `wip/ln7` after every commit. No paid call, no xdist, no WSL gate, never `--no-verify`.

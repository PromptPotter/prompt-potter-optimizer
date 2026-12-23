# ln9: the comparison work and the host's page join the reads and store lines

You are chain **ln9**, a landing chain. You build nothing new: you merge proven chains and prove the merge. Read `common.md` and `wave-6.md`
(`git show origin/brief/wave-5:briefs/<file>`), then the reports, each with `git show origin/out/<id>-report:report.md`: ln7, cmp2a2 (and cmp2a2-2 if it stands), cmp2b, h2,
h2c, h2d. This stub wins over all.

- **Model: Opus. BASE: `f3116ccae`** (`origin/arc/ln7`: h1c, h1f3, h1f4, h1d2, r24k, r24i, r24l on `71ad67f8a`, gate green). Start with `git checkout -B arc/ln9 f3116ccae`.
- **The L4 line (ln6, then ln8) lands first; a later chain joins you onto it.** Do not rebase onto it. h1d-2 builds beside you on the same base.
- **Four commits, in this order:**
  1. **cmp2a2** (`git diff --binary c3f35f463 10aa67117`), its two links as one commit.
  2. **cmp2b** (`git diff --binary 427babb2a 2b31216fd`), its two links as one commit: link 1 alone crashes on an origin quoting rows outside the new demo pool.
     `427babb2a` is r24g laid over cmp2a2; r24g already stands in your base, so take nothing of it.
  3. **h2, h2c and h2d** (`git diff --binary 1749106d6 22aff9dfd`) as two commits: the install alone (`git show e92391e29`, `package.json` and the lock), then the links.
  4. The ledger, roadmap and CHANGELOG lines that did not ride their own commit.
- **Where they meet:**
  - cmp2b and r24i/r24l both edit the reads table, the terminal's read verbs, `ForestRows.tsx`, `CampaignMenu.tsx`, `useIngestFlow.ts`, `read-cache.ts`. The base's form is the truth (a row names
    its logs and its address, the browser learns what a read stands on from the answer); cmp2b's rows and screens are carried onto it.
  - h2 was built on r24g's and r24i's first forms. `client.ts`, `reads.ts`, `address.ts`, `workspace.tsx`: the base's readers, asked through h2's one door. Its proof: no
    `fetch` outside the door, and the page's six views still mount.
  - Def by def, both intents stand; two that contradict: stop and report, never choose.
- **cmp2b's owed line:** its report's Appendix D gives two lines for the step home `437e5045d3700d5a`, without which `step-homes` is red. You are given that one judge edit,
  as its own hunk, and no other. Its family ruling (Appendix F) is **not** taken: the ruling is withdrawn, so file its R32 row instead.
- **Steps:** cmp2a2's and cmp2b's re-keyed onto the tail in commit order; `landing_key.json` regenerated per commit; every step home walked to the tip, twice.
- **Generated files:** never keep a side. A moved behaviour key, `--digests` value or decision on any leg is a **stop**, but where a report names it. The lock is h2d's, byte-equal;
  if the base's `package.json` moved, stop.
- **Proof:** the full gate, `scripts/gate.py --py --web --against f3116ccae`, at commits 2 and at the tip; `--changed` between. **No red is allowed at the tip** beyond `equals-main`
  where a report names the leg. Ledger: each chain's rows struck and filed as its report says, headers recounted, `BASELINE` measured with the reasons in the bodies.
- **Deliver** `arc/ln9` and `out/ln9-report`, under 80 lines: the keys at base and tip, each conflict and its resolution, the gate's last lines, and one list of every check owed
  by eye, in the order a person should do them. cmp2c stands on you next. **Push** `wip/ln9` after every commit. No paid call, no xdist, no WSL gate, never `--no-verify`.

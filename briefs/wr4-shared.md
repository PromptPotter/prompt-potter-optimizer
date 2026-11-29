# wr4-shared: the fourth remainder (binds every `wr4-*` brief)

**BASE.** `origin/base/w-wave3` at `700a462b9a8bf573163c891aac6033dbf02cb22b` (also `origin/release/w`). It is main, then #82, then W's four, then the
second wave's eight landings, then batch 3's four (subtree, launch, chain, scope).
- Run `common.md`'s ancestor check against `700a462b9a8bf573163c891aac6033dbf02cb22b` and report it.
- Read `git log -6 700a462b9a8bf573163c891aac6033dbf02cb22b` first. Every name in those messages is current, with one exception: `0a1838547`
  (wr3-chain) says it filed "the readout feeds its own copy of the state" and "a fork's fold snapshot is keyed
  off its own file alone", but neither row is in the doc. wr4-views closes both by def.
- The plan of record is `briefs/endstate-map.md`; the census for this batch is `briefs/recon-b4.md`. Its line
  numbers are at `700a462b9a8bf573163c891aac6033dbf02cb22b` and drift once a brief edits a file, so find code by def.

**The rest of `wr2-shared.md` binds you as written**:
- the done rule: every old-code item is deleted or re-homed with its reason, and a rename is no deletion;
- one collapse per brief, with its design reported if it cannot be built;
- the data rules;
- equals-main against `700a462b9a8bf573163c891aac6033dbf02cb22b` over every leg, with `--digests` run on its own (it prints and exits);
- the report's extra items.

**A link is a commit.** Each numbered link has its own done-when. If a link cannot be built inside your Owns, skip
it, report its design, and land the others. Never patch at a print or a caller to make a re-test pass.

**Facts batch 3 left:**
- `type_cycles` is 10: four through the store hub, two through the node document, `stop.py` → `fork.py`, and
  three that no move names (`recon-b4.md` § 3).
- `CycleState` is a ledger's chain fold. It starts from the parent's state at the cut, and the dashboard, the
  feed and the ray are its views.
- `RunScope`'s handles are typed by the protocols in `domain/run_handles.py` and narrowed at their owners. That
  is the pattern for a typed seam.
- A launch is three stages: `Admitted` of N, one `HeldLaunch` (its session optional), and `Launched` of N.

**Running together.** wr4-views, wr4-params, wr4-money, wr4-hub, wr4-verbs, wr4-wake and wr4-judge run at once on
`700a462b9a8bf573163c891aac6033dbf02cb22b`. Each brief's **Owns** is its own. A file two briefs name is listed here with each brief's region:

| File | Regions |
|---|---|
| `application/initialization/open_cycle.py` | wr4-views: `enter_cycle`. wr4-money: `drain_cycle`, and the `resume_with_divergence_check` call in `open_line_cycle` |
| `infrastructure/llm/spend_book.py` | wr4-money: `SpendBook.nest` and the inner admission. wr4-hub: the `TYPE_CHECKING` import of `CampaignStore` and `LiveCycle`'s field type |
| `infrastructure/llm/send_pacing.py` | wr4-money: `Backpressure._announce` and `_heard`. wr4-wake: the rest |
| `infrastructure/store/read_model.py` | wr4-views: the fold snapshot (`_snapshot`, `_start`, `_parent_state`, `_restored`, `_stash`). wr4-wake: `LedgerIndex.shielded`, read only |
| `application/jobs/holds.py` | wr4-money owns it. wr4-hub: import lines only |
| `scripts/offline_run.py` | wr4-judge owns it. Any other brief: one judge-rule entry for a derived move it names, nothing else |
| any file importing a hub part | wr4-hub: the import and signature-type lines only. Every other brief owns the bodies |

**Landing order:** verbs, params, wake, views, money, judge, and hub last, because its typing lines rebase onto the
others' bodies. Report anything that would make a later landing conflict with an earlier one.

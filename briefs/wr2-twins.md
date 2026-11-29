# wr2-twins: one record kind per fact; the twin kinds go (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3, item 3's "Twins" bullet. This is one root at four sites: a fact is spelled by two
kinds.

**Old code.** Account for every item. Locate each one with `git grep -n "class <Name>\b"` first:
- `ForkStart` and `CycleStart` (≈40 lines each): one start kind, a fork being a start with a parent;
- `RebaseRequest` and `ForkSpec` (≈20 and 10): one spec;
- the two tombstone records (≈18 and 14);
- `CampaignRefusal` (≈10), where it restates a refusal another kind already carries.

**The collapse.** At each site one kind survives, and the other kind's writers and readers move onto it. A
variant is a value on the survivor, never a second kind.

**Data:**
- This is a wipe for the stored kinds. Name each one.
- A tombstone may be ACCOUNT data. Read its row in `infrastructure/store/data_root.py` first. If it is a
  SURVIVOR, ship a one-shot migration under the landing (`docs/decisions.md` § 0011). Never wipe it.
- No re-key.
- Fork, rebase and resume legs are unmoved.

**Owns:** each pair's defining files and their readers. If a twin lives in `domain/hierarchy.py`, wr2-shared
gives you only that twin's region.

**Done when:**
- every item is accounted for;
- each pair has one kind;
- the fork, rebase and resume legs are unmoved;
- package lines are measured;
- the full gate is green.

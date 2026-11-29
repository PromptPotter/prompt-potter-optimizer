# wr4-hub: each store part types the seam it reads, and none imports the hub back (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why (map N6r, row "The layering is fictional at runtime").** Four of the ten type cycles pass through the store
hub. A part the hub composes types the hub itself:
- `infrastructure/store/account_trail.py` imports `stores.Stores`;
- `infrastructure/store/dataset_access.py` imports `stores.Stores`, in ten signatures;
- `infrastructure/store/session_pointer.py` imports `campaign_store.CampaignStore`;
- `infrastructure/llm/spend_book.py` imports `campaign_store.CampaignStore`, for `LiveCycle`'s field.

**Old code. Account for every item: deleted, or re-homed (where, and why).** Each of those four `TYPE_CHECKING`
imports, and each signature that types the whole hub where it reads one part of it.

**The collapse.** A part types the seam it reads: the narrowest object that carries what it calls.
- Where that object already exists (a store the hub holds), type it.
- Where it does not, name its protocol after what tells it apart. Put it beside or inside
  `domain/run_handles.py`, as wr3-scope did, and narrow it at its owner.
- No part imports `stores.py` or `campaign_store.py` for typing.

Prefer passing the part itself over a protocol: a protocol is growth, so justify each one in the report.

Narrow the row **The layering is fictional at runtime** to what still stands. Its text is stale: `account_spend`,
`archive_queries`, `run_scope` and "bench ↔ the plugin contract" hold no cycle now. Name the six that remain
(`recon-b4.md` § 3).

**Data.** None. Every leg is unmoved.

**Owns:**
- `account_trail.py`, `session_pointer.py`, `dataset_access.py`'s signatures;
- `spend_book.py`'s `TYPE_CHECKING` import and `LiveCycle`'s field type;
- `domain/run_handles.py`, or one new protocol module;
- the import and signature lines in each caller you retype;
- `scripts/complexity_ledger.py`'s baseline.

You land last. Every other brief owns the bodies of the files you touch.

**Done when:**
- every item is accounted for;
- `scripts/complexity_ledger.py` reads `type_cycles` 6, with the baseline edited and its reason given;
- `git grep -nE "import (Stores|CampaignStore)" -- promptpotter/infrastructure/store/{account_trail,dataset_access,session_pointer}.py promptpotter/infrastructure/llm/spend_book.py`
  is empty;
- every leg is unmoved;
- package lines are measured;
- the full gate is green.

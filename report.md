# x26-money3: a replay's price is filed once; one door moves a coupon

Arc `39620a7dc`, base `3ccb52043`; `origin/main` dated 2026-12-03.

**Links** (`promptpotter`):
1. `d4c4bcf21`: a replay's price lives on `ReplayMetered` alone. +98/−85.
2. `39620a7dc`: one door, `ChargeBook.grant`. +13/−12.

Arc +110/−96. `package_lines` ceiling 100174 → 100188. The commit bodies give the reason: the join key and the door's signature.

**Ruling:** a replay's price is the charge to its run's ceiling, which is money a delete must not reach. So the book holds it, and the ledger line names it (`ReplayPart.replay_id`), as a send's line names its bill. `RootFiling.kind` goes.

**Facts:**
- Writers of a replay's price: 2 → 1.
- `GrantStore.set` callers: 18 → 1 (the door; a store `CLAUDE.md` probe holds it).

**Wipe:** `token_usage` and `replay_metered` lines change shape, so every campaign and draft goes (0 here). Grants, users and keys stay. Landing key `75975620` → `9515665e`.

**Gate:** green per link, and the full gate is green at the tip (31 checks).

**Equals-main:** 59 of 59 legs UNMOVED, derived files included. Digests are equal. The base home was translated first: 222 replays paired, 0 unpaired.

## Rows closed
- **A replay's price is kept twice**
- **Two doors move a coupon** (both from the x26-limits2 report)

## Rows to file
- none

## Symptoms
- `wallet_store.py::ChargeBook.grant` saves `grant.json` before the book line. A crash between the two leaves the book's face stale, and `_grants_on_books` restates it only where the book names none.
- `telemetry.py::emit_replay_usage`: a replay with no book files its line unpriced.
- `webapp/e2e/fake_issuer.ts:105` hand-writes both files (not owned).

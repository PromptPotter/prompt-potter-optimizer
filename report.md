# x26-money3: a replay's price is filed once; one door moves a coupon

Arc `arc/x26-money3` at `39620a7dc`, base `3ccb52043` (`origin/main` dated 2026-12-03 16:18 +0100).

**Links** (`promptpotter` shortstat):
1. `d4c4bcf21` fix(money): a replay's price is filed once, on the book's `ReplayMetered`. +98/−85.
2. `39620a7dc` fix(money): one door moves a coupon, `ChargeBook.grant`. +13/−12.

Arc: +110/−96 (+14). `package_lines` ceiling 100174 → 100188. The reason is in each commit body: the join key `ReplayPart`/`BookedPrice`, and the door's signature.

**Ruling:** a replay's price is money, because it is the charge to its run's ceiling, and a delete must not reach it. So the book's `ReplayMetered` holds it alone, and the ledger line names it (`ReplayPart.replay_id`), the same way a send's line names its bill. `RootFiling.kind` goes: the book's spawned hold files it.

**Facts:**
- Writers of a replay's price: 2 → 1 (`spend_book.py::file_replay`).
- `GrantStore.set` callers: 18 → 1 (the door). A probe in store `CLAUDE.md` holds this.

**Wipe:** the shapes of the `token_usage` ledger lines and the `replay_metered` book lines move, so every campaign and draft is wiped (this home held 0). `grant.json`, users and keys stay. Landing key `75975620` → `9515665e`.

**Gate:** `--changed` was green per link. The full gate is green at the tip (31 checks).

**Equals-main:** 59 of 59 legs are UNMOVED, derived files included, and digests are equal. The base home had to be translated first (`replay_id` paired in filing order: 222 paired, 0 unpaired).

## Rows closed
- **A replay's price is kept twice**
- **Two doors move a coupon** (both from the x26-limits2 report)

## Rows to file
- none

## Symptoms
- `wallet_store.py::ChargeBook.grant` saves `grant.json` before the book line. A crash between the two leaves the book's face stale, and `_grants_on_books` restates it only where the book names none.
- `telemetry.py::emit_replay_usage`: a replay with no book files its line unpriced.
- `webapp/e2e/fake_issuer.ts:105` hand-writes both files (not owned).

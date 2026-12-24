# ac1: who an account is, is a log

Base `81e7d346c` (on `release/next`). `origin/main` is dated Fri Dec 18 12:00:05 2026 +0100. Tip `arc/ac1` = `7ac1a54`.

| link | commit | `promptpotter/` | tests | re-test before → after |
|---|---|---|---|---|
| 1 coupon | `01134ce` | +12 -16 | 0 | `grant.json` write fails: book read 1.0 → 9.0, the new face |
| 2 deleted account | `d68781a` | +16 -14 | 0 | raises `NotFoundError`, leaves no directory: already so at base (`io.py::_ANCHORS`); `erases_filing` 4 files → 0 |
| 3 `UserStore` | `3607dce` | +13 -28 | 0 | `write_lock` 3 lines → 0 |
| 4 R08 | `7ac1a54` | +42 -29 | 0 | `load_campaign` in `quota.py` 1 → 0; second `me` `unknown` → PyPI's answer |

**LEAN:** package +83 -87; `package_lines` 110,904. `test_lines` 16,912 and `test_facts` 231 do not move. No fact added or
deleted: throwaway probes, not committed, ran the re-tests. Link 4 grew by the release check's thread and its lock. Link 2 grew
by the one end door that replaced three ack calls.

**Gate:** `--py --web --against 81e7d346c`: 32 checks green, 738 s (15 of them "unchanged since green"). It ran at `6f23396`; the
tip differs from that by one comment in `complexity_ledger.py`, after which `surface-ledger` and `ruff-format` re-ran green.
**equals-main:** every leg UNMOVED, for every optimizer. **Digests:** the same on both. Behaviour keys and landing key: unmoved.
**Wipes:** none. A `user.json` written by the base's code loads, and is saved again byte for byte.

## Decided in-run
- **The quota reads the ASKED line, not the LAND line the row named.** The box log is a survivor, so a new LAND field would have
  needed a reader of two shapes. The asked line already tells a mint from a fork or a resume (`Job.mints`).
- **The count moves in two corners.** A mint that landed and died before its manifest now counts. An older campaign resumed or
  forked, then deleted the same day, no longer does.
- **A coupon's window is read off the book**, since `grant.json` may be the stale one.
- **`p_unread_fields` 0 → 1**, raised in `scripts/complexity_ledger.py` (gt1's directory): no code reads `CouponGrant.granted_at`
  now, and a survivor's shape stays.
- **An unreadable `user.json` refuses as `stored_config_invalid`**, before `file_unreadable`.
- The server keeps its periodic release step, so its first `/me` is answered as before.
- `wip/ac1` holds link 1 with an earlier wording of that ledger comment; `arc/ac1` is the one to land.

## Files shared with other chains
`scripts/complexity_ledger.py` (gt1: one row), `domain/records/money.py` (mc1: `Granted`'s docstring), `domain/job.py` and
`domain/records/box.py` (`mints_campaign`, `Job.mints`, `asked_job`). Holdout files: untouched.

## Rows closed
**A coupon's face is saved before its book line** · **An append into a deleted account re-makes its tree** · **`UserStore` keeps
its document by hand** · **The quota reads one thing off the box log** · **The stdio MCP door's `me` never learns its release** ·
the nit on `consent_trail`. R07 stays PARTLY at 0 rows: its probe `_append_audit` still reads 5 / 1.

## Rows to file
- **`grant.json` is a second holder of the coupon** (ac1, 12-24), root R07: `free_tier.py::on_free_tier` asks whether the file
  exists, while admission reads the face off the book, so a first grant cut between the two raises the face and leaves the
  account fenced to the free tier. Root: the tier reads `Money.granted`, and the file goes, once every standing `grant.json` is
  known to have its `Granted` line. **Re-test:** `git grep -c "stores.grant" -- promptpotter/application/free_tier.py` 1 → 0.

## Symptoms
- `scripts/complexity_ledger.py::_unread_fields`: a comment that spells `Model.field` counts as a read of the field, so prose
  can hide an unread one (it hid this one, 1 → 0, until the comment was reworded). Suspected root: facts matched on raw text.

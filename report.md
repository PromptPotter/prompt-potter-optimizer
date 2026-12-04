# x25-store report

Base `93006d946` (release/next); `origin/main` last commit Thu Dec 3 16:18:56 2026 +0100. Tip `b35e226c5` on `arc/x25-store`.

| link | commit | promptpotter +/− |
|---|---|---|
| 1 `Doc[M]` | `b691a9776` | +122 / −104 |
| 2 one refusal rule, one tail | `b35e226c5` | +85 / −95 |
| chain | | +207 / −199 (net +8: `store/doc.py`) |

**Facts.** GrantStore, `grants.py` (grants + blocklist), `tokens.py`, `bulletin_board.py` read and edit through `store/doc.py::Doc`; a base-written file of each loads and round-trips byte for byte (test). `class (LineIndex|_Feeder)` 2 → 1; `line_view` serves line files.

**Rule.** A bad line is refused at its offset naming the folds it blocks, and blocks exactly those from that line on; other folds read on. Chosen because a per-fold block keeps spend readable past a reshaped kind, and reporting the first blocking line means no later fault hides it. Moved: a ledger fold's double fault now reports the first line (test red at base).

**Gate.** Full gate green (31). Equals-main: 59 legs UNMOVED, derived UNMOVED; digests equal. surface-ledger raised 99958→99966 (Doc). No wipe; landing key unmoved.

## Rows closed
- **Five JSON-document stores each write their own load and save**
- **`LineIndex` and `_Feeder` refuse a bad line two ways**

## Rows to file
- **`UserStore` keeps its document by hand** (x25-store, 12-04): `store/user_store.py::UserStore` reads, locks and rewrites `user.json` beside `doc.py::Doc`, dumping `model_dump()` (not JSON mode). Root: it is a `Doc`, once its bytes are proven unmoved (SURVIVOR). **Re-test:** `git grep -cE "write_lock" -- promptpotter/infrastructure/store/user_store.py` 2 → 0.

## Symptoms
- `read_model.py::_fold_code`: the fold snapshot key left out `read_model.py`, whose pickled refusals it caches; a changed feeder could restore a stale shape. Fixed in link 2.

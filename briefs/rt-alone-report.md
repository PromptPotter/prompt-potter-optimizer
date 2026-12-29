# rt-alone: sign-in, users, tokens and bulletins stand on nothing of a campaign

**Done**, one link, one commit on `arc/rt-alone`. Base `4af1e7926c` (`base/roots52`); `origin/main` last commit Mon Dec 28 15:51:58 2026 +0100, an ancestor of the base.

**The graph** (module-level imports, `TYPE_CHECKING` left out; modules / lines reached, itself included)

| | base | tip | what still ties it |
|---|---|---|---|
| all fourteen together | 123 / 32,007 | **40 / 8,705** | |
| grants · bulletin_board | 106 / 29,850 · 106 / 29,682 | 15 / 4,399 · 15 / 4,080 | `store/doc.py`, `lines.py`, `io.py` |
| tokens | 106 / 29,773 | 17 / 4,883 | the same, and `domain/command_kinds.py` (a refusal's next act) |
| accounts | 113 / 31,019 | 31 / 7,791 | the folder, `command_kinds.py`, `root.py` |
| user_store · visit_records | 107 / 29,769 · 106 / 29,721 | 21 / 5,792 · 20 / 5,719 | `root.py`, which names `spend.py::KeySource` |
| outbound · app_visits | 109 / 29,866 · 107 / 29,991 | 23 / 5,864 · 21 / 5,989 | `root.py` |
| sealing · oidc · private_root | 11 / 3,519 · 12 / 3,871 · 11 / 3,423 | +2 lines each | `io.py` alone; they were already free |
| middleware visits · oidc · headers | 119 / 31,662 · 114 / 31,092 · 1 / 84 | 36 / 8,360 · 32 / 7,864 · 1 / 84 | the folder, `command_kinds.py` |

Two files of the 40 still speak of campaigns: `command_kinds.py` (505 lines, every kind's row) and `domain/spend.py` (797).

**What moved where**
- `store/lines.py` (new): the half of `read_model.py` that knows no cycle. `domain/units.py` (new): a number in its unit, out of `paired_reading.py`; `ArmKey` to `domain/cycle_paths.py`.
- `store/root.py`: `tenant_workspace` and the walk over inner trees, out of `layout.py`.
- `infrastructure/identity/`: `user_store`, `visit_records`, `private_root`, `outbound`, `app_visits`.
- **My choice on record types:** `_ARM_MODELS`, `ledger_record` and `ledger_log` stay on the cycle's side; a `Feeder` takes the record types from the folds handed to it.
- `_LADDER`: rank `access` before "store" (the folder, `store/{doc,io,lines,root}.py`). The infrastructure layer now opens there.
- No import inside a function was there to break a cycle this dissolves. The folder's name: it now also holds visits and notices; I propose `access`, and kept `identity`.

**Size** (base → tip): package lines 105,957 → 105,952, functions 6,603 → 6,599, types 1,798 → 1,796; scripts 8,242, tests 9,907 and `ladder_edges` 5, all unmoved. Whole diff +963 −968 over 143 files, most of it import lines.
Gone: `feed_fold`, `_Feeds`, `_ledger_row`, `_places`, `_signed`, a second maker type. Come: `lift_number`. The rest lost its underscore, being named from another module now.

**Proof**
- Full gate at the tip: 28 checks green, all offline legs among them, `potter/upgraded` (a home the release wrote) too. An earlier wip was red there once: I had re-aimed an import that runs inside the released engine; put back, `offline_run.py` is as at the base.
- Landing key `94e92877a7cad5db` at both; the six `--digests` are the same at both; `assets/` and `webapp/` are untouched.
- A data root written at the base (the nested leg's home plus a user, consent, tokens, a grant, a block, a bulletin, a notice, a visit), opened at the tip: 881 of 881 files byte for byte the same (lock files not compared), every read the same.
- `-X importtime`, three runs each: `middleware/oidc.py` 0.60-0.62 s → 0.34-0.35 s (126 → 42 of our modules). **`routers/auth.py` does not move**: 1.01-1.09 s → 1.02-1.04 s (334 → 332), because it imports `application/account.py`.

**A user notices** nothing. **Owed:** nothing of this chain.

**The second landing, in five lines**
1. `application/account.py` (782 lines) splits: opening, sign-in, `me`, terms, settings, tokens, grants and blocks on one side; trail, keys, coupon and deletion on the other.
2. The first side takes an `Account` (identity, workspace, `UserStore`, root) that `Stores` holds, so it stops importing `Stores` (153 modules / 39,845 lines).
3. An opening still needs the admission gate (`JobRegistry`, 46 / 10,320) and the spent coupons (`wallet_store.py`, 115 / 31,115): the caller has to do both around it. This is the hard part.
4. `KeySource` leaves `root.py` with the send pacing: `spend.py` and the four modules only it brings, about 1,500 lines, leave the fourteen.
5. It would remove most of the 175 modules / 44,707 lines `account.py` reaches from the sign-in route; I have not built it, so that is a ceiling and no measurement.

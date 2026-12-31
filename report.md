# nx-house: accounts, keys and grants stand on one shape and stand alone

`arc/nx-house` = `ce79acd`, four commits on `base/roots84` (`f898891`). Not landed: it waits for the server update. No paid call.
**Size (`complexity_ledger.py`): package 104023 → 103828 (-195), tests 9771 → 9676 (-95): 290 hand-written lines fewer.** Functions 6524 → 6515, types 1761 → 1759, facts 110 → 109, ladder edges 4 → 4.

| link | commit | package +/- | tests +/- | gone → come |
|---|---|---|---|---|
| 1 coupon off the book (R07) | `b18f7d5` | 38/56 | 2/8 | `GrantStore`, `CouponGrant`, `stores.grant` → a landing refusal |
| 2 host = `default` | `7e39cbb` | 128/238 | 29/92 | `claim_box`, `claim_default`, `rekey`, `host_user_id`, `is_host_account`, `derive_user_id`, `registered_or_default_identity` → `account_id`, `drop_account`, `_reaches` |
| 3 `campaign.hands_on` | `76a40fd` | 82/139 | 19/45 | six pass-throughs of `account.py`, `block_email`/`unblock_email`, `_normalize` → `set_blocked`, `torn_rows`, `_identity` |
| 4 imports | `ce79acd` | 32/42 | 0/0 | `domain/bulletin.py`; `visit_device.py` moved into `identity/` |

**Largest by file (+/-):** `account.py` 4/63 · `accounts.py` 10/59 · `browser_sign_in.py` 23/72 · `grants.py` 30/54 · `wallet_store.py` 10/30 · `domain/bulletin.py` 0/22 · grown: `landing.py` 26/8, `bulletin_board.py` 22/11, `account_acts.py` 19/9.

**Does the new code read each file as it stands?**

| file | |
|---|---|
| `user.json` | yes; the declared host's outside `projects/default` refuses the landing |
| `consent.jsonl` (accepted terms), `money_book.jsonl` | yes; the host's move with the step |
| `api_keys.json` | yes; **the host's are sealed to the old account name, so the host deletes and adds them again after the step** |
| `grant.json` | no longer read, kept as it is; refuses only where the book holds no such coupon |
| `identity/grants.json`, `tokens.json` | yes; one that says `campaign.babysit` refuses, as does any token row that does not load |
| `identity/bulletins.json`, `blocklist.json`, both audits, `spent_coupons.json`, `oidc.json` | yes |
| `identity/sessions/` | yes; a session whose host standing no longer matches `HOST_ADMIN_EMAIL` signs in again |

**The one step on a server** (server stopped, in the data root, a standing `projects/default` moved aside first; the refusal names ID; also in CHANGELOG § Breaking):
`ID=…; mv projects/$ID projects/default; for d in .inner/*/$ID; do [ -d "$d" ] && mv "$d" "${d%/*}/default"; done; grep -rlIZ "$ID" . | xargs -0r sed -i "s/$ID/default/g"`
Only where a grant or token is refused: `sed -i 's/campaign\.babysit/campaign.hands_on/g' identity/grants.json identity/tokens.json`

**What `identity/` still imports.** Cut: `domain.bulletin`, `domain.visit_device`, `cycle_paths.validate_path_component`. Left:
- `shared.*`, `domain.strict_model`, `store/{doc,io,lines,root}`: the file layer; a fork takes it along.
- `config.settings` (host's e-mail, box key, bot and webhook secrets), `config.paths` (`DELETED_DIR`, `short_form`), `log_redaction.REDACTED`: each is a setting or a constant shared with the rest.
- `domain.command_kinds` (`NextAct`, `CommandKind`, `Door`): a refusal names the act that mends it; **the one real tie to PromptPotter's commands.**
- `cycle_paths.WorkspaceDir`: a type name the store hands out. `store.root.inner_parts`: deleting an account takes its part of nested runs.
- The key ring (`llm/wallet.py`) also needs providers, prices, the charge book and the run scope: it decides who pays a send, so it does not lift out; `sealing.py` does. Bulletins lift out with `identity/`.

**What imports `identity/`:** 25 files, before and after. Account layer (`account`, `account_holdings`, `browser_sign_in`, `bulletins`, `caller`, `account_acts`); doors (`main`, `deps`, `auth`, both middlewares, `admin_bot`, `worker`); files and landing (`data_root`, `landing`, `stores`, `wallet_store`, `account_trail`); limits and lists (`capacity`, `install_spend`, `registry`, `exhibit`, `hierarchy_listing`); notices (`health`, `notices`). Each asks who somebody is or where a file lies.

**A user notices:** the signed-in host's key reads "your key", not "host key"; its account id is `default`; the refusals of a claim are gone; the right is spelled `hands_on`. No change of look.

**Checks at the tip:** full `gate.py` 28 green (journeys, offline run, delegation, sign-in and exhibit facts with two accounts among them). `--digests`: all six equal the base. This base has no `equals-main`, so I compared the leg stores by hand: 29 of 29 request folders equal, 29 of 30 `trace.json` equal. The other, `potter/capped`, moves on the base alone: three base runs gave three traces, two of which the tip gave too. A made-up data root written by the base (host, two accounts, a delegate, a token, terms, a bulletin, a coupon): refused, stepped, then landed with all of it standing. Not tried on a real server's data, nor on Windows.
**Re-tests:** `gate.py --changed` was green at links 1 and 2, and at 3 and 4 before I moved the `grants.py` cut between them; after that, link 3 had ruff, mypy and its four test files, green.

## Decided in-run
- The host signs in as `default`, rather than `default` being renamed, so a box of one person needs no step.
- No reader of the old names: the landing refuses and names the edit. A torn token row, until now only its bearer's 401, therefore stops a landing too.
- `RESTATED_COUPON` stays a row of `data_root.py::KINDS`: a holdout leg wants `grant.json` kept.

## Owed
- The step above, by the operator, at the update. The host adds its saved keys again.

## Rows closed
- **R07** and its root (`code-debt-cleanup.md`).

## Rows to file
- None.

## Symptoms
- `scripts/offline_run.py`, leg `potter/capped`: its `trace.json` differs from run to run on the base. Suspected: which calls are out when the cap falls.

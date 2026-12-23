# h1f4: the link is built and proven

Base `8196c48ed` (`origin/arc/h1f3`; not yet an ancestor of `release/next`, as the brief names it). `origin/main`: Fri Dec 18 12:00:05 2026 +0100. Tip `arc/h1f4`, one commit, `ace8ebecc`.

**Link 1.** `promptpotter/` +59/-56, tests +3/-4. `package_lines` 114876 -> 114879, `test_lines` 17557 -> 17556, `test_facts` 240 -> 240. LEAN: no, +3: the hold itself. Baseline `package_lines` raised, the reason in the body. No fact added.

- **One hold.** `claim_box` is a context manager: gate, accounts lock, claim, and the lock stays held while `sign_in` writes the host's record. `arrive` makes the workspace past the ceiling, for a sign-in alone.
- **One order: the admission gate, then the accounts lock.** The gate-first side has two callers (`claim_box`, and `quota.py::check_launch_quotas`, which opens the account under `request_jobs`' gate); `delete_account` was the one reversed, and is turned.

**Probes (`h1f4-throwaways/`)**

| Probe | Base | Tip |
|---|---|---|
| A, record yes / no | ok / ok | ok / ok |
| B, record yes / no | ok / **refused, "both exist"** | ok / ok |
| Ceiling's refusal | leaves an empty workspace | leaves none |
| Delete beside a host's claim | **claim raises TimeoutError after 5 s** | both end, 1 s |
| Delete beside a launch's quota check | **launch raises TimeoutError after 5 s** | both end, 1 s |

`race.py` is h1f3's rows re-driven through `sign_in_oidc`: its B called `claim_box` and `sign_in` apart, which is no longer a path. The 1 s in `locks.py` is the probe's own parking. Its launch row runs `account_of` under the gate, not a whole `request_jobs`.

**Server boot, empty home, `MAX_ACCOUNTS=2`** (Google's code exchange stubbed): `default/` stands; host in: `179d…/user.json`; second in: `4796…/user.json` beside it; third: `accounts_full`, tree unchanged; both sign in again.

**Gate `--py --against 8196c48ed`:** 27 checks, one red, the allowed `test_a_waiting_send_names_holds_that_were_open`. `equals-main` ok: 102 legs UNMOVED, the interrupted and gated legs compared on what they derive, UNMOVED; `behaviour_keys.json` unchanged. `--digests` equal. No step, landing key or wipe.

**Decided in-run**
- `config/paths.py` is outside the file set: one comment, since decision 2 wants the order stated where the locks are defined.
- `tests/edges/test_sign_in.py`: `claim_box` re-pointed (`with`), one message shortened. No assertion changed.
- **For the lander to weigh:** a claim that times out on a lock used to escape `sign_in_oidc` as a 500. It now falls in the existing "any fault refuses" branch: `signin_unavailable`, session dropped, operator rung.

**Not run:** the web lane at the tip's last trim (no web file moved), the bot, Windows.

## Rows closed
None in the ledger. Neither of h1f3's two rows is filed; its CHANGELOG line stands.

## Rows to file
None.

## Symptoms
- `accounts.py::claim_default` (read, not run): a process killed between the rename and the host's record, where the terminal held no `user.json`, still leaves an account directory naming no host, so the next entry makes an empty `default`. Suspected root: the claim commits by a rename and the record by a second write. A crash window, not an interleaving.

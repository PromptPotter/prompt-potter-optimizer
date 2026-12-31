# nx-house: accounts, keys and grants stand on one shape and stand alone

Base: `origin/base/roots84` (its whole history is the operator's collecting branch; not `release/next`, not `main`). Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md` and the `CLAUDE.md` of each layer you touch. Also `docs/operations/access-model.md`, `docs/operations/persistence-and-state.md`, `docs/specs/code-debt-cleanup.md` § R07. Work on `arc/nx-house`. It lands after the next server update, which the operator does; you build it now. You own `promptpotter/infrastructure/identity/`, `application/account.py`, `application/browser_sign_in.py`, `application/free_tier.py`, `infrastructure/llm/wallet.py`, the key ring, their docs and page parts without any change of look.

**Why.** The operator will fork sign-in, keys, users and bulletins for other webs, and wants "every unnecessary adapter, line and indirection" gone from them. It is also the last open row of the debt ledger.

1. **R07:** `free_tier.py::on_free_tier` reads the money book's granted amount; `grant.json` and `stores.grant` go, the row and its root go from the ledger.
2. **The host is the terminal's account.** Whoever runs the server and whoever types in its terminal are the same person, held as two accounts that are then claimed and re-keyed into each other (`identity/accounts.py`, the claim code). End state: the declared host signs in AS the account `default`; the claim, the rekeying and their words go. Say in one line what the operator types once on a server where the two stand apart.
3. **The right `campaign.babysit`** takes the name of what it permits: a hands-on steer of a running campaign (the mark on a branch is "hands-on"). One name in rights, docs and page.
4. **Census: could this part be lifted out?** List what `identity/`, the key ring, grants and bulletins import from the rest of PromptPotter and the reverse. Cut each import that one move or one parameter closes; list the others with the reason. No new layer, package or interface for it.

**Must hold.** Accounts, sign-ins, keys, accepted terms, grants and money survive: say for each file whether the new code reads it as it stands; where it cannot, the landing refuses and names the step (no migration code). No leak between accounts: the served legs with two accounts green. Smaller than the base by at least 150 hand-written lines, or say what stands against it.
**The repository is public:** no weakness a released version also has goes into a commit, comment or report: say "one finding held back, ask me".
**Report** (at most 40 lines): lines by file; the file table; the import list; the one step on a server.

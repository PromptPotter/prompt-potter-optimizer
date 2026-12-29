# rt-account: opening, signing in and settling an account asks no campaign

Base: `8012d7fb54` on `origin/base/roots53`; the first landing of this root stands in it. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-lean-report.md` § Part 2, `briefs/rt-alone-report.md` (its last part outlines this landing), `application/account.py`, `infrastructure/store/{account,stores,root}.py`, `infrastructure/identity/`, `presentation/api/{deps.py,routers/auth.py}`, `application/caller.py`, `application/bulletins.py`. Work on `arc/rt-account`.

**Why.** The operator will take sign-in, users, tokens, grants, blocks and bulletins to other sites that have nothing to do with prompts, and wants every needless adapter, line and indirection gone. The storage half stands alone now; the use cases on it do not: the sign-in route still loads 332 of the program's modules, because `application/account.py` takes `Stores`, which opens every store there is.

**After.**
1. `application/account.py` is two files by what they need. One holds what an account is: arrival, sign-in, `me`, consent, settings, tokens, grants, blocks. The other holds what an account has here: its trail, its keys, its coupon, its deletion. Names say which is which; the first stands beside bulletins on the same rank of the ladder, under everything that knows a campaign.
2. `infrastructure/store/account.py::Account` exists and nearly nobody reads it. Make it the one thing the first file takes: who asks, the root, their workspace, their user record. `Stores` holds it and repeats none of it. If that makes `Account` a second name for something that already stands, delete it instead and say so.
3. **The hard part:** opening an account asks the admission gate and the spent coupons of a deleted one. The caller that knows both does that around the opening; the opening itself knows neither. No callback, no protocol, no hook registered from above: if the plain order of two calls does not do it, stop, leave that function on the campaign side, and say what ties it.
4. `KeySource` and the send pacing leave `store/root.py`, if that takes `domain/spend.py` out of the access side's reach.
5. The API's sign-in route and its dependencies import the first file only. Give `python -X importtime` of `presentation/api/routers/auth.py` before and after, three runs each.

**What it is not.** Nothing of R07 (no file's shape moves). No second user model, no service class, no interface, registry or plugin. The charge book, free tier, command list stay tied to campaigns; do not loosen them here.

**Look out for:** two sign-ins at once at the ceiling of accounts; a sign-in of a deleted address; an account whose terms moved; the first sign-in that takes over the terminal's campaigns; an exhibit's follower; the host door. Walk each on the base and on the tip and show that they answer alike.

**Prove it.** The landing key, every optimizer's behaviour key and the offline legs do not move; a data root written at the base opens at the tip with the same files. The import graph of the first file and of the sign-in route, before and after.

**Size.** Package lines and functions no larger than the base. If the split cannot be had without growth, build the part that shrinks and report the rest.

**Rules.** Nothing on the page changes. No line in `CHANGELOG.md`. No migration, no new test. Two other chains run: `rt-quick` (start-up imports of the terminal, the server and the chat host's door) and `rt-door` (the page); do not edit `webapp/`, `presentation/cli/main.py` or `presentation/mcp/`. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-account-report`, at most 50 lines): the two graphs and timings; what stayed tied and why; the walk of the six cases; lines + and −; what a fork still has to cut by hand, counted.

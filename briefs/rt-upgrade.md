# rt-upgrade: a real folder of the last release, taken to today's code

Base: `3b26bc6a86` on `origin/base/roots45`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/decisions.md` § 0011, `docs/operations/persistence-and-state.md`, `promptpotter/infrastructure/landed.py`, `application/maintenance/landing.py`, `deploy-linux/update.sh`.

**Why.** Around 45 commits separate `v0.9.3` from today, and hosts run `v0.9.3`. The rule: accounts, sign-ins, keys, terms, grants and money survive a landing whole; runs of an earlier release are set aside and stay listed; no code migrates anything. Nobody has taken a folder that `v0.9.3` itself filled to today's code since the money, the keys and the starts were rebuilt. The one leg for it (`potter/upgraded`) holds a small folder.

**Do it:**
1. Check out tag `v0.9.3` in a worktree of its own with its own locked environment. On its offline world (fake models, no spend) fill one data folder with everything a host's folder holds: three accounts (one on the free tier, one with a key of its own, one the host), terms accepted, a key set, replaced and deleted, grants, a cap by day; runs of all five optimizers, finished, paused, stopped by a cap, killed; a comparison of two starts and one of two optimizers, each with its held-out pass and a verify; a fork and a rewind; an L4 run; an open draft, a dataset sent in, a start that waits in line; answers deleted.
2. Keep a copy. Then with today's code: `land-data --dry-run`, `land-data`, and the steps of `update.sh` in its own order as far as they run without a box, **the old code answering what the script asks before the switch**.
3. Compare, account by account: who can sign in, which key answers and which is the default, terms, the grant and what is left of it, money spent today and in all, the caps. Every number against the old code's own answer.
4. Open the app and the terminal on the landed folder: old runs listed and deletable, a new start on each account, the draft, the dataset.
5. Break it as life does: the landing killed halfway and run again; a last line torn in a log; a file of another program in the folder; run twice.

**Look at this first:** `v0.9.3` files a comparison's hold in `money_book.jsonl` with `"on": "campaign_name"`, and today's `domain/records/money.py` no longer knows that word. If one such line refuses a whole account's folder, that is the finding of this chain. Say what the smallest true root is: which facts of an old book must survive, and in what form a book outlives a change of its lines, without a converter and without a second reader beside the first. Weigh two shapes against each other and refute your own first.

**What you may change:** nothing in the engine. You write a report, and on `wip/rt-upgrade` the script that fills the old folder, so the same rehearsal runs again before the release in one command. Say what it takes and whether `potter/upgraded` could be filled by it instead.

**Rules.** No line in `CHANGELOG.md`, no judge. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me", with the file's name.
**Report:** at most 80 lines: does it land, yes or no; what was lost or refused, worst first, each with the file and line; the table of accounts; what you did not reach.

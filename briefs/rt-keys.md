# rt-keys: an account's key may carry a name, and a campaign may say which one pays

Base: `c37e5fb877` on `origin/base/roots37`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/infrastructure/llm/` (`wallet.py::paying_key`), `infrastructure/store/wallet_store.py`, `docs/operations/access-model.md`, and `git show origin/out/rt-tree-report:report.md` § The named key. It is built already, on `origin/wip/rt-tree`: take what holds.

**The operator, 28 December:** "we wanna be able have user to assign keys at topmost levels down to lowest level, very agnostic, is that possible with only a little code … super nice to have … IF it doesn't bring code soup."

**What it is.** A key is stored under `openrouter/team` beside `openrouter`, sealed the same way. A campaign says `keys: {openrouter: team}`; L4's inner campaign may say its own, else it takes the outer's: the nearest one upward counts. A name the account does not hold refuses the start and never falls back to another key. Nothing named: today's rule, word for word. No optimizer, fork or rebase can set it. One rule still answers who pays for every send, `paying_key`.

**Not:** a key on a single node (the trial says why: a second way down to each send). No second store, no resolver class, no new command kind.

**One thing is missing:** choosing the name for a campaign on the page. It is one row among the campaign's settings, drawn by what draws the others; if it needs a part of its own, leave it out and say so. The terminal's way is `--set config.keys.openrouter=team`.

**Dies if** it ends above +60 hand-written lines over package and page together, or if any reader but `paying_key` learns that a key can have a name.

**Prove** by the offline world: two keys, two campaigns, each billed on its own; an L4 run with an inner name; a held-out pass started by hand; a check-in; a fork; a removed key refused at the next start and at the next send. Nothing may ever print or log a key. No optimizer's request, decision or key moves.

**Rules.** No line in `CHANGELOG.md`. Edit no file with a script to get round a hook that refused you. The page keeps its look; a picture before and after. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 50 lines.

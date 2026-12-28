# rt-tree: one shape for everything that runs, and money that is never shared (design)

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/decisions.md` § 0003 and § 0009, `docs/specs/backbone-v2.md`, `docs/operations/persistence-and-state.md`, `docs/concepts/l4.md`, and `briefs/rt-tryone.md` (a trial that runs beside you; its report comes to `out/rt-tryone-report`, read it if it is there).

**This chain designs; nothing of it lands.** Its report is the product. Try things on `wip/rt-tree`.

**Why.** A scout proposed "a campaign is one run": one log, and money no longer divided ahead. It named a risk: two runs under one ceiling can both stop halfway. The operator's answer: "good opportunity detected, but your *then* is dumb yet, because the risk is showing you didn't go for a unification, a larger root refactor." He is right: the risk exists only where two running things draw on the same money. Find the shape in which that cannot be said.

**My first sketch, to be beaten and not confirmed.** Everything that runs is one kind of thing: a run stands under a parent and has four parts: its settings as a change against the parent, its own log, its own purse, and what it read from the parent (up to where). An account, a campaign, a root of a comparison, a steered fork, an L4 inner run and a held-out pass differ in those values, not in kind.
- **A purse is filled by moving money, never by sharing it.** Opening a run takes its whole amount out of the parent's purse; closing gives back what is left; raising a cap takes more; a parent that has not enough refuses the opening, before anything is paid. A run sends only out of its own purse. Then no two running things draw on one amount, nothing is divided or divided again, and none can stop because of another. "Admitted whole, or refused; never clamped" (§ 0003) becomes true by construction, at every level.
- **A purse names the key that pays, or takes its parent's.** The operator wants to assign keys "to the topmost level down to the lowest level, very agnostic … a super rare feature that wouldn't even be absolutely required, but super nice for me personally, almost like a trophy, IF it doesn't bring code soup". Today `infrastructure/llm/wallet.py::paying_key` decides for every send, by provider alone. Show the smallest change: a key gets a name, a purse (a campaign, L4's outer or inner level) or a node's call target may name one, the nearest name upward counts, nothing named means today's rule. Say how a person sees and sets it in the terminal and on the page with what is there. Count the lines honestly. If it takes a second mechanism anywhere, say no.
- **One act opens a run,** whatever asks for it: Start, fork, a comparison's root, L4's seat.

**The questions.**
1. Where does the sketch fail? Unknown bills held at their bound; a bill that lands after its purse was closed; a crash between taking and giving back; a parent whose child died; two processes; a coupon that lasts an account's life; a campaign that is continued after its end; the money the held-out pass at the end needs; a comparison whose roots must have equal money; L4 with ten seats at once on a small budget, where taking whole purses ahead leaves some seats unopened that today would have run.
2. That last one is the price of not sharing. Measure it: on the offline L4 runs and the money model of the tests, how much money lies taken and unspent, and how many runs that start today would wait or be refused? What is the plainest rule that makes this harmless?
3. Which kinds, files, readers and words go because five things are one? Name them and count: shares, reserves, claims, nested books, `reserve_is_own`, superseding, the rules for which logs a reader folds, `.inner` homes, `CycleKind`-like distinctions, the comparison's special cases. What comes?
4. What does the person see? The list, the sidebar tree, the page's address, the terminal, the run folder read without a browser (the folder is the dashboard on small machines: it must stay plain files in plain folders, and a run's children may simply be folders inside it). The page keeps its look.
5. Does it fit where he wants to go: campaigns joined, split, copied and duplicated after the fact; many campaigns pooled into one, recursively; a comparison as one campaign of several origins?
6. How to get there: landings, each good without the next and each deleting more than it adds; the first one small. The named key should be a landing of its own that can come before all others.

**Then attack your own design:** three ways it could be wrong in money, and for each the check that would see it. If the honest answer is that today's sharing is better for some case, say which.

**It dies** if it does not end clearly smaller than today in kinds and lines, or if it can spend past a limit where today it cannot.

**Rules.** The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me", and that holds for money above all. Edit no file with a script to get round a hook that refused you.
**Report:** at most 180 lines, plain words, the recommendation first, then the picture of the one shape, then the table of what goes and comes.

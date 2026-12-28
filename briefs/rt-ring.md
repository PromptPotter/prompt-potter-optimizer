# rt-ring: one key system for an account, its campaigns and each part of them (design, working trial, pictures; nothing lands)

Base: `c66be11e45` on `origin/base/roots40`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/backbone-v2.md` (the three laws), `docs/operations/access-model.md`, `infrastructure/llm/wallet.py`, `infrastructure/llm/registry.py`, `infrastructure/store/wallet_store.py`, and the report of the first landing: `git show origin/out/rt-keys-report:report.md` if it still stands, else commit `aca1d79108`.

**The operator, 28 December:** "it seems our bring-your-own-key system is very broken … users being able to assign keys to campaigns as well as managing multiple for multiple parts of campaigns, as well as managing their defaults. We want one capable, well integrated system, unified!" And earlier that day: "assign keys to topmost levels down to lowest level, very agnostic … if it doesn't bring code soup."

**First, use it as he would,** offline, on the page, in the terminal and as a chat host: add a key, a wrong one, a second one for the same provider; make one the default; put one on a campaign, one on the optimizer's calls alone, one on the answers alone, one on an L4's inner runs; replace one, remove one while a run stands on it; hold an own key and the box's allowance at once. Write down each thing that cannot be done, is not said, or is said in two ways. One table: what he wants to do, what happens today.

**The shape to try** (refute it if it is wrong): a key is one named thing of the account: its provider, its name, its secret under the seal, when it was added, whether it was last taken or refused, what it has paid. WHICH key pays a call is one more setting of that call, laid by the same layers that lay its model and its host, nearest wins: the account's default, the campaign, a part of it (the optimizer's calls, the answers, the graders, the check-in, an inner campaign), one node. Then `CampaignConfig.keys` and `Stores.naming` go, the box's own key is one row of the same ring, and nothing asks "whose key" in a second place. `paying_key` stays the one reader.
- An account's defaults are a layer every new campaign starts from; a campaign keeps what it was made with, as its other settings.
- A key's name is no part of what a measurement IS: no cell address, no treatment, no optimizer key moves with it.
- A call sent by another backend (TermNorm) goes out on that backend's own key. Say that where the setting is offered; offer no key there. The built-in connector that sends plain prompts itself is on its way (`briefs/rt-direct.md`): it is an ordinary call to this system.
- Paid by whom decides two meters: the allowance counts only the box's.

**On the page** (`webapp/CLAUDE.md`; the look stays, few words): the keys page lists the keys, one marked as the default of its provider, with what each paid and whether it was last refused; the setup of a campaign shows one line "Paid by", its default named, opened only by who wants to split it; a run says which key pays it. Phone and desk. Bring pictures of each, and of the same acts today.

**What to bring:** the working trial on `wip/rt-ring`, all in offline runs with two or more keys, the key read off each request; its size against the base, by what goes and what comes (it is a unification: the engine must not end larger than the base by more than 60 lines, the page by more than 120, and say where the rest of the old way still stands); what a second provider or a new part of a campaign costs to add afterwards; the landings you would make, each good alone. Where two ways are equal, name the one with fewer concepts.

**Rules.** No key in clear in any file, log, answer or picture. No line in `CHANGELOG.md`. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "findings held back, ask me".
**Report:** at most 90 lines, the recommendation first, then the table of what cannot be done today.

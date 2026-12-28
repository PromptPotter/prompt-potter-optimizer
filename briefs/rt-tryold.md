# rt-tryold: a trial. Old data is shown as old: no proof, no refusal, no wipe

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/decisions.md` § 0011, `docs/operations/persistence-and-state.md`, `deploy-linux/README.md` § updates.

**This is a trial: nothing of it lands.** It answers one question, and its report is the product. Work on `wip/rt-tryold` as you like.

**The idea.** At an update the program loads every file of the data folder. One run file that no longer loads makes it refuse to start, and the only way on is `land-data --reset`, which drops all runs. Yet the readers already cope: a campaign that does not load is listed as unreadable, and a banked answer that does not load is dropped alone. So the proof may protect twice. After: a run made with an older release stays in the list, marked so, its folder readable, deleted like any other. Only what must never be lost is proven at start: accounts, keys, bills, own datasets, uploads. An update never says no because of a run, and never wipes one. No migration and no compatibility code comes with it: the code reads one shape, and what is not of that shape is old.

**The trial.**
1. Make real old data: with the tags `v0.9.1`, `v0.9.2` and `v0.9.3` in their own folders, run each one's offline world (`scripts/offline_world.py` or that tag's way; fake models, no spend) and keep the data folders: finished runs, a paused one, a fork, a comparison, an L4 campaign, own datasets.
2. Point the base's readers at a copy of each, with the landing's proof of run files switched off. List everything that breaks more than its own campaign: files shared by all runs of an account come first (the command log, the ruler, the answer archive, the job log, stamps).
3. Walk it as a person: the list, an old campaign's page, `cycles`, `evidence`, `export`, `resume` on an old paused run (it must refuse in one plain sentence), delete, a new run on a dataset that old runs used, a comparison that names an old run.
4. For each shared file: what "put aside, begin a new one, and say so" would mean, and what is lost. The bill book never does that.

**The answer wanted,** at most 80 lines: does the idea hold, yes or no, and why. What breaks outside its own campaign, as a table. What would go (functions, lines, files, in the package, the tests and `deploy-linux/`), what would have to come, counted from your trial and not guessed. Which refusals a user would no longer meet and which they would meet instead. What would be silently wrong, and what would notice. A plan of landings if yes.

**It dies** if a run file of an old shape can make a wrong number appear anywhere without a word, or if more than about five readers need a special case.

**Rules.** The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me". Edit no file with a script to get round a hook that refused you.

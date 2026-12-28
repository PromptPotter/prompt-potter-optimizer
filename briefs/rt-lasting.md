# rt-lasting: a finished reading outlives the process that made it (the first landing decides)

Base: `d02108e222` on `origin/base/roots44`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/code-debt-cleanup.md` § R45 (your root), `infrastructure/store/CLAUDE.md`, `infrastructure/CLAUDE.md` lines 9 to 12, all of `infrastructure/store/read_model.py`, `application/hierarchy_subtree.py` (`_outline`, `_place_lines`, `_deep`), `infrastructure/store/family_ray_queries.py`, `store/campaign_store.py::CycleIndexProjection`.

**What the operator meets.** He opens the page of a running L4 campaign and waits a minute, each time he was away for a while; after a server restart, three minutes. Measured on that home (Windows desk, one server process):
- 215 inner logs, 471 MB in all, 2.2 MB each. Reading one whole takes 0.4 to 1.8 s, nearly all of it Python feeding lines to folds, one thread at a time.
- A visit pays for every log that moved since the LAST LOOK, some 20 to 40 after half an hour, and requests beside it wait 5 to 30 s.
- A restarted server reads all of them: 90 to 128 s for the tree, then 17 to 28 s for the account's charge book (113 MB; `money_book.jsonl`).
- With the page left open, and every open log on the shelf, the same page answers in 1 to 2 s.

**What is wrong in the shape.** The run's own process has folded each line as it wrote it, and lays `index.json` (2 KB) beside the log at each step. Everything the tree draws of an inner run stands in that fold: standing, rounds closed, the origin's crown, what it rests on. The server throws that away and folds the log again, since a kept answer lives in one process's memory only.

**After.** What a look costs depends on what was written since the last WRITE of the answer, by whichever process, never on who looked when. A cold server draws the tree of that home in seconds.

**Ways to weigh, by measurement, before building any; you may find a better one:**
1. The answers a tail leaves (`_parting`, `derived`) stand on disk too, each signed by its log's mark and by the code that made it, so another process takes them. One mechanism for every log, the charge book included: its fold resumes at a mark, reading only the lines past it.
2. The writer lays the reading: the run's process holds the fold, so `index.json` carries what an outline needs and its mark, and a reader takes the file where its mark is the log's end.
3. The outline asks for less: which facts of `_deep` need the arms at all, and whether a finished run's can be asked at its own address.
A follower that reads in the background so a visit finds it warm is a patch, not an answer.

**What must stay true, and the check for each:**
- An answer is never served past its log: a line appended, a log re-created, a rewind, a fork cut on a parent, a torn last line, a second process writing at the same time. A wrong signature reads the log, silently right, never an error.
- Code that reads differently never takes an older code's answer: name what signs it, and show one changed fold voiding exactly its own answers. No migration, no version kept beside another.
- The ledger stays the one truth: every file you add can be deleted at any time with no loss, and `land-data`, a campaign's delete and `delete-answers` know it.
- The folder stays readable by a person: no opaque pile beside each log if one file per campaign or account does.
- A run's own write gets no slower: time a round of the offline L4 leg before and after.
- An unknown stays unknown. No optimizer's request, decision or key moves. The landing key may move once.

**Your home.** You have no L4 home of that size: make one from the offline L4 leg (`scripts/offline_run.py`, the nested legs), its inner campaigns copied under new ids until some 200 logs of 2 MB stand, and a charge book of 100 MB. Say how you made it, and time the base on it first: the base must show the slowness, or the home is wrong.

**First landing, alone:** the one mechanism, with the inner outlines and the history window on it. It dies if the cold tree does not fall by at least ten times on your home, or if it needs a second way to keep an answer beside the one that stands. Then the charge book on the same mechanism. If it dies, push what you measured and stop.

**What should fall, by name:** the shelf of answers, `ASKS_MAX`, `PREFIXES_MAX`, `_MAKING`, the split of two shelves, where the new way does their work. Say which stayed, and why.

**Not yours:** what the money rules are (`domain/money_admit.py`, `domain/money_fold.py`'s meaning, `application/jobs/launcher/admission.py`): another chain moves them now, so ask nothing new of them; `ActMenu` and the served acts (another chain).

**Numbers.** `scripts/complexity_ledger.py` at base and tip: the package ends no larger, or the report says line by line what the growth buys. Every time printed by a command, three runs each, base and tip on the same machine.

**Proof.** The bodies of the tree, the dashboard, the history window and the campaign list are byte for byte the same from base and tip, cold and warm, on your home and on every offline leg's.

**Rules.** No line in `CHANGELOG.md`; R45's rows and any sentence this replaces are rewritten in the same commit. A size count that rises is stated in the commit's body as the check prints it. You write no judge: name what should be guarded as a patch file beside the report. Edit no file with a script to get round a hook that refused you. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 60 lines, the decision first, then the table of times.

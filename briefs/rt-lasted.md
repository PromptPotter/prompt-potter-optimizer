# rt-lasted: the kept folds, attacked, then halved

Base: `4df87b587a` on `origin/base/roots46`, with the one commit of `origin/arc/rt-lasting` (`740f83431`) laid on it first (cherry-pick; `landing_key.json` is rebuilt, never merged). Read `briefs/common.md`, `briefs/roots_common.md`, `git show origin/out/rt-lasting-report:report.md`, `promptpotter/infrastructure/store/CLAUDE.md`, `docs/specs/backbone-v2.md`. Work on `arc/rt-lasted`. You did not write this code; read it as somebody who wants it not to land.

**What it is.** A log's folds, and the answers read off them, stand on disk at their log's mark, so a restarted server need not read every log again. On a home of 200 inner runs the tree falls from 19 s to 1.2 s and the campaign list, even warm, from 8.4 s to 0.5 s. It costs +308 package lines, 241 of them `kept_folds.py`.

**First, attack it.** A stale answer here is a wrong number that nobody notices. Try, by running it, not by reading:
- two processes at once on one home: one run writing, one server keeping, one more server started in the middle; a keep in the middle of an append; two keepers of one log;
- a process killed at any point of a keep, then started again; a full disk; a folder without write permission; a cache file cut short, of zero bytes, of another home, of another account;
- a log that is rewound, cut, re-created at the same length, copied with its campaign, moved by the landing, restored from a backup with an older time stamp;
- code that changed: a function a fold calls through a table, a registry or a late import, a constant in a YAML the fold reads, another Python or pydantic;
- a clock that goes backwards.
Compare every served body with the same read on an empty cache. Report each difference before you mend it.

**Then halve it.** The bar: the package grows by at most 150 lines over `4df87b587a`, with the table's gains kept to within a factor of two. Ask of each part what is lost without it:
- the signature by the modules a fold reaches (about half of the 100 lines): what does one signature over the whole package's bytes, taken once at the start, cost in practice? A release then voids all kept answers once; a run or a server started a second time on the same code loses nothing;
- the checked unpickling: does one plain form the models already have (their JSON) do, and how much slower is it?
- one SQLite file per campaign, draft, account and inner tree: is one file beside each log less to own, to delete and to move?
- the two shelves in memory beside it: where the disk answers in a millisecond, does the shelf still earn its lines?
- what else in `read_model.py`, `io.py` and `wallet_store.py` was only there because nothing was kept (`TAILS_MAX_BYTES`, `PREFIXES_MAX`, marks, partial reads)? The old way goes with the new one.
If the bar cannot be met without losing the gain, say which three parts hold it up and what each buys, and stop there.

**Also:** a run must not be slower for it: time one round of the L4 leg, not the whole leg, five times each. The changed helper in `tests/world.py` loosens a check: find a form that does not.

**Files another chain holds:** `infrastructure/data_root.py` and the landing: rt-aside; touch your one row. `domain/money_fold.py`: being changed elsewhere; do not edit it.

**Tests:** none new, unless a stale answer could come back silently and one generic check of a few lines would show it.

**Report** (`out/rt-lasted-report`, at most 70 lines): land or not, first; every attack and what it gave; the table of times, three runs each on one machine; lines + and − against `4df87b587a`; what stays open.

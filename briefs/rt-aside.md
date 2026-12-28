# rt-aside: the landing sets aside what does not load, and nothing else

Base: `4df87b587a` on `origin/base/roots46`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/decisions.md` § 0011, `docs/operations/persistence-and-state.md`. Work on `arc/rt-aside`.

**The root.** When a new version starts, `application/maintenance/landing.py` sorts a data root: what loads stays, a run with a file that does not load moves to `older_runs/`, a file no row of the data root's table names is set aside by itself. Today three different cases end in the same move, and two kinds of leftovers have no owner and no end. After this chain each file has one answer, read off the one table (`infrastructure/data_root.py`), and nothing is kept that no one can see or delete.

**Symptoms; reproduce each first on the offline world (`docs/developer/offline-run.md`), and again after:**
1. **The important one.** One stray file in a run's folder (`.DS_Store`, `notes.txt`, a picture somebody saved there) makes the next update move the whole run to `older_runs/`. `cycles`, `resume`, `evidence`, `edit-campaign` and `archive-campaign` then all say it "was made with an older release", and no verb brings it back. `_older_runs` treats "no row names this file" like "this file does not load". § 0011 already says it right: the file moves, the run stays. Try it with a stray file at every depth: the account's folder, a campaign's, a run's, a round's, an inner run's.
2. A home of `v0.9.3` with one run lands with 47 files in `.unnamed/<time>/`, 46 of them `.cache/fold-checkpoints`, a cache no code reads any more. `data_root.py` files them as a survivor and no verb deletes them. A cache of a kind that is gone is deleted, not moved.
3. An open check-in made by `v0.9.3` moves to `.unnamed/` because its shape changed, and only the landing's own output says so. Older runs are listed and can be deleted, older check-ins cannot. One answer for both, on the channel older runs already have; no new list, no new page element. If that needs more than it is worth, say so with the numbers and leave it.

**The rule that stands** (operator): nothing is converted, no old shape is read, accounts, keys and money stay. You write no converter and no fallback reader.

**Judge yourself hard on loss:** nothing of a person's may be deleted by this but a cache our own table names as one. Try: a landing killed at any step and started again; two processes starting at once; a file held open on Windows (read the code, you are on Linux); a folder without write permission.

**Files another chain holds:** `infrastructure/store/campaign_store.py`, `infrastructure/data_root.py`, `store/io.py`, `store/read_model.py`: rt-lasting adds a kind of kept file there; touch only the rows and functions you must and list them. `application/hierarchy_listing.py`: rt-steer. `scripts/rehearse_upgrade.py`: rt-upgrade writes it; do not make a second one.

**Size:** more goes than comes. The existing landing tests may change with a reason; no new test file.

**Report** (`out/rt-aside-report`, at most 60 lines): per symptom before and after, the table of cases (kind of file, where it goes, who can delete it), lines + and −, what stays open.

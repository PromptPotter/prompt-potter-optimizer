# rt-stamp: a change is heard where it is written (R37)

Base: `d2137b2f11` on `origin/base/roots3`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-io-report.md` (its census and "Rows to file"), `promptpotter/infrastructure/CLAUDE.md`.

**The symptom.** One scored answer costs 28.9 file openings; about half are `.stamp` files: every append of a run's log, and of each projection beside it, opens its campaign's stamp and its workspace's `campaigns/` stamp, each to write one byte. `store/io.py` carries a compaction with an epoch file for them.

**The root to test.** A log that grows already says that it changed. Who listens: `hierarchy_listing.py` (the tree's version), `exhibit.py`, `jobs/reaper.py`. Find for each what it must hear and what it could read instead: the length of the file that moved, one subject's version instead of two, one mark per act. **The end state: an append costs its own opening and at most one more, and the compaction is gone or has one reason left.** No timer, no polling that is not there today, no version read from a clock.

**What must hold.** A page that waits hears a change made by another process, on Linux and on Windows, where a directory listing does not carry a file's new size. A version never repeats: not after a deletion, a move of a campaign, or a rewind. A sealed or moved tree carries no left-over file a landing would refuse. The cost of a waiting page with 50 campaigns stays where it is (count its stats before and after).

**Links, one commit each:** 1 the listeners read the new version; 2 the writers stop marking what nobody reads; 3 the compaction and its file go, with `data_root.py`'s rows and the docs. Lines end below zero, or you stop after the reading and report why the marks earn their place.

**Proof.** Openings and stats per answer, per round close and per waiting page, before and after, counted as rt-io counted them. Two processes, one writing and one waiting: no change missed over 1,000 writes.

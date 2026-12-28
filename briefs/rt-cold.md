# rt-cold: the answer archive has one stored shape, and its second, compressed store goes

Base: `f535d27e4e` on `origin/base/roots22`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, `infrastructure/store/CLAUDE.md`.

Every paid answer is one row in a file per cell. A maintenance verb can move four fields (`reasoning_trace`, `turns`, `step_phases`, `total_time`) into a gzipped file beside it, put them back, or delete them. On a real archive of 10,130 answers (113 MB) the four are 3.4% of the bytes, so it frees about 2%, and it costs a second shape that every reader has to know.

**Goes:** the modes `compact`, `restore` and `purge-cold` of `compact-archive` (`application/maintenance/archive_maintenance.py`); in `infrastructure/store/measurement_archive.py` all that moves, rejoins or reads cold fields; `infrastructure/store/io.py`'s replacing of two files as one, which only this store uses; `domain/evaluator.py::reads_cold` with the seven reads that ask it or pass it on; `archive_queries.py::load_population(cold=)`; the two stamps on a stored row; the web control's modes; the test. `archive-inventory` and `reindex` stay, with one size column.
**Stays:** deleting one dataset's answers whole, after naming the runs that would break (today's `reclaim`). It becomes its own verb with a small payload and report, on all five entry points where it stands today, still a dry run unless applied. Name it for what it does.
**Then look again:** with one shape left, what in the archive's module only served the two? A type or function with one caller and no rule of its own folds into it.

**Size:** a trial cut on copies read 528 package lines, 11 types and 32 functions gone net. Expect about that.
**Known:** the landing key moves (run data is reset once in this wave anyway). No optimizer's key, request or decision; no number a page shows but the archive's size.
**Shared with a chain that runs beside you (rt-kept, the keeper of kept answers):** `scoring/closed_rounds.py`, `application/read_model.py`. Touch only the lines that name a cold field.
Root `CLAUDE.md` § Non-negotiables names `compact-archive purge-cold --apply` and `reclaim --apply` as asked for: keep the rule for the verb that stays, by its new name.
Pictures, desktop and phone: the account's storage page before and after. One link.

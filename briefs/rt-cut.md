# rt-cut: what the operator crossed out goes, engine side

Base: `f74d150477` on `origin/base/roots56`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-lean-report.md` § Part 1 (the rows and their places; line counts there are estimates). Work on `arc/rt-cut`. `rt-cut-page` runs beside you on the page, uploads, export and scripts: a file only it names is not yours.

**The operator read the list and said yes to each of these.** They go whole: code, settings, reads, texts, docs, and the checks that guard only them. No shim, no refusal kept for the old name, no comment that something was here.

| row | what goes |
|---|---|
| 6 | Lives: `LivesConfig`, `StoppingRule`, the hearts in `run_standing.py` and on the page (`TopStrip.tsx`), the stop reason. `budget.rounds`, `halt_at_fitness` and pause stay |
| 13 | `archive-inventory`: the command, its render, its read |
| 18 | the second copy of each archive configuration, and `reindex` (`measurement_archive.py`, `io.py::replace_lines` if nothing else calls it). The index is then the only description of a paid answer: its write must be as safe as the answer's own |
| 22 | `SHARED_ARCHIVE` (`layout.py::ArchiveHome`): an account's archive is the only one. `docs/decisions.md` § 0008 names it as a policy: strike what no longer holds there, in the fewest words |
| 23 | the "early abort off" lens (`mask/`, `race.py`, its toolbar entry) |
| 24 | `retrieval_shortfall` |
| 25 | the race texts `cuts_on` and `bound_on`; `stops_on` stays |
| 27 | the `home:warm` probe; the storage kind "connector" |
| 28 | the three `*_capability` bits and `n_variants_steer_cap` |
| 29 | the catalogue's `ranges`; `completion_check` |
| 30 | `dataset_split.validation` |

**Then look once more:** what stood only for one of these (a helper with one caller left, a parameter always given one value, a type with one field, a branch no value reaches) goes with it. Follow it as far as it leads inside the files you touch; name what leads outside them.

**What may move, and is allowed to:** potter's behaviour key (25, 28) and the landing key and the filed split (18, 22, 30: run data is dropped at the next landing, accounts, keys, grants and money stay). Move each key once, in one commit. What must not move: any request an optimizer sends, any election, any price. Show it with the offline legs, base against tip: every request byte for byte the same, but where a removed text stood in one, which you name.

**A row that turns out to be needed** (another part reads it, or a user would lose more than the list says) stays, and the report says why. A row is never replaced by something smaller.

**Commits:** two. One for what moves a key, one for the rest.
**Size:** no floor and no target; report the count per row, planned and real.
**Rules.** No line in `CHANGELOG.md`. No new test. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-cut-report`, at most 50 lines): the table of rows with real lines and what else went with each; what stayed and why; keys moved; the offline comparison; what leads outside your files.

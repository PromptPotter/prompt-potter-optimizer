# rt-cut-page: what the operator crossed out goes, page, uploads, export and scripts

Base: `f74d150477` on `origin/base/roots56`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `briefs/rt-lean-report.md` § Part 1 (the rows and their places; line counts there are estimates). Work on `arc/rt-cut-page`. `rt-cut` runs beside you on the engine and also edits `TopStrip.tsx` and the candidates' toolbar: those two are not yours.

**The operator read the list and said yes to each of these.** They go whole: code, settings, reads, texts, docs, and the checks that guard only them. No shim, no refusal kept for the old name, no comment that something was here.

| row | what goes |
|---|---|
| 12 | the stale-page check by a hash of `webapp/` (`webapp_bundle.py`, `vite.config.ts`). The contract check stays, and still tells a reader whose page is older than the server |
| 17 | the About tab's provenance pill, "How this works" and the JSON-LD. Version, licence and links stay |
| 19 | `.ods` and `.xls` uploads, with `xlrd` out of the dependencies and the lock. `.xlsx`, CSV and the rest stay; dropping one of the two is refused in one sentence that says what to save it as, by the refusal that exists for an unknown file; the welcome text no longer names OpenDocument |
| 20 | the export tier `notebook` |
| 26 | the empty vitest `dom` project, `budgetAxis`, the grouping of wrong-way imports in the size check, `--stage-only`, the wheel test's always-on switch, the unused branches of the doc-claims check |

**Then look once more:** what stood only for one of these (a helper with one caller left, a parameter always given one value, a type with one field, a stylesheet rule nothing wears) goes with it. Follow it as far as it leads inside the files you touch; name what leads outside them.

**Stays, do not touch:** the stage page, the page a chat app draws (`app/boxes`), the Storage and Activity tabs, the running-jobs button, the coloured tab icon.

**A row that turns out to be needed** stays, and the report says why. A row is never replaced by something smaller.

**Nothing else looks different:** pictures of the About tab, the empty chat, the files pane and the dashboard, base beside tip, desk and phone, light and dark, compared by pixels; only what the table names may differ.

**Size:** no floor and no target; report the count per row, planned and real. The lock file changes by the removed package alone.
**Rules.** One commit. No line in `CHANGELOG.md`. No new test. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-cut-page-report`, at most 45 lines, pictures beside it): the table of rows with real lines and what else went with each; what stayed and why; the pixel table; what leads outside your files.

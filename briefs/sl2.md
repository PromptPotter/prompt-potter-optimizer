# sl2: a slider pulled back to 0 is no weight, no typed text is lost, and an upload keeps a fifth of its rows for the final check

You are chain **sl2**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over both.

- **Model: Opus. BASE: `e6aa9a9dcd7ad97327d5542b230b9f746a79279f`** (`origin/arc/ck19b`): `git fetch origin arc/ck19b && git checkout -B arc/sl2 e6aa9a9dcd7ad97327d5542b230b9f746a79279f`. It is the base and the `--against` everywhere. **You land BEFORE the release, so be quick and small.**
- **Beside you: `hh1`** holds `application/evidence/head_to_head.py`, `domain/campaign.py`, `application/initialization/mint.py`. Do not touch them.
- **The operator's page stays as it looks**: nothing removed or hidden. The visible changes are the ones named here and no other.

## Commit 1 · the sliders say and write what the run is graded by
A reader with fresh eyes ran these. **Reproduce each first** with a small script under `/tmp`; one that does not reproduce is dropped and named in your report. The root named is a proposal; take a better one if today's lines show it.
1. **Back to 0 brings the dataset's old weighting back.** Upload a file, pull tokens to 30%, Start (which writes the weight into the dataset). Open the same dataset again, pull tokens to 50%, then to 0: the page sends a null, which drops only the draft's own text, so the dataset's 30% shows through and a Start runs weighted. The same on `justlogic/d234`.
   Cause: `datasets/draft_build.py::setup_schema` computes `clears` from whether the draft holds its own text, so `required` loses the composite part once the draft writes one, and `ScoringSection.tsx` then picks null. Root: serve the composite part's `blank` (the fitness part's name) wherever a layer below the draft writes that part, as
   `halt["blank"]` already does; the page sends that served blank and `unweighed` goes.
2. **The mask of a pinned run scored under a weighting shows "fitness" and 0 on every slider** (`components/searchpoint/PinMask.tsx` hands `LensEditor` no `own`), though its values are the weighted ones. Serve the composite's text beside `graded_parts` on `domain/hierarchy.py::CycleEntryFacts` (`CycleIndex.composite_formula` holds it)
   and hand it on.
3. **A formula typed under "Formula and more" is lost when a slider is clicked before the first edit is answered** (`components/criterion/Criterion.tsx::setWeight` spells over a text no slider wrote). A slider writes only over a text the sliders spell; else the edit leaves the text as it is.
4. **A dataset whose shipped text no slider spells (`justlogic/d234`) shows no slider and no way to get them**, where v0.9.2 drew them. The start form offers the same way back the run's page has (`LensEditor`'s Dials/Expression control): one press that writes the fitness part's name, after which the sliders stand.
5. **An untrue sentence:** `webapp/CLAUDE.md` (line 8), `domain/cell_bindings.py` (about 37), `Criterion.tsx` (about 99), `ScoringSection.tsx` (about 15) and `criterion-text.ts` (about 19) say the sliders write "the part elections read". Potter and CAPO elect on `fitness`; GEPA and LEVI on `objective`. They write the composite part
   (`graded_parts.composite`): say that.

## Commit 2 · an upload keeps a fifth of its rows for the final check (operator, 2026-12-25)
Today an upload's campaign holds no row out, so nothing can say how its winner does on rows the search never read.
- **The rule:** a fifth of an upload's distinct samples, at most 100, from 100 samples up; below that none. One def beside `domain/bench.py::DatasetSplit` holds the two numbers and is the one place that counts it.
- **Laid once, as a value of the draft** (`config.dataset_split.bench`), where the upload's columns are known (`datasets/draft_patch.py`, beside `drafted_part`), counted anew when the columns change, never over a number the person set. Start writes it into the dataset as every other draft value, so every door has it: page, REST, terminal,
  a host. A dataset that is no upload keeps what its definition says.
- **No held-out row reaches the check-in's model or the page's preview**: today an upload's `sample_preview` is its first rows (`datasets/ingest.py`), while a dataset's check-in already takes the search side alone (`partition_bank(...).search`, "The check-in model reads the preview's labels, so no bench row may reach it"). One way for both.
- **Shown in the start form** as one number field of the served schema (`setup_schema`), drawn by the form as its other number fields are: title "Rows kept for the final check", said in one sentence: the search never reads them, and grading on them is a press of its own, so a start costs nothing more. 0 is allowed.
- **Nothing is spent on them unasked**: `bench_trigger` stays `manual`; the run's page and `held-out` grade them when asked, as they do for a shipped dataset.
- `CHANGELOG.md` gets one line under Changed; `docs/operations/datasets.md` and the manual's pages say it where they describe an upload, except `docs/manual/02-install.md` and `03-first-campaign.md`, which the operator is editing: name in your report what they should say.

## How
- **Two commits, each one subject, each green on its own**; they are folded into the release's commits that own them. Shortest root fix: no new concept, no flag, no second path. A raised ceiling of the surface ledger is edited with its reason in the commit body. A test only where the charter (`tests/CLAUDE.md`) admits one, in the file that
  holds the rule today: that no held-out row reaches the check-in's model is such a rule.
- **Pictures** of each visible place before and after, 1440 and 390 px wide, light and dark, by `briefs/stage/` (its README first; copy it to `/tmp`, never into the repository); every other moment of the kit unchanged by `same.mjs`. Put them as one `pictures.html` under 4 MB on your report branch.
- **Proof:** each reproduction red at the base and green at your tip, its output line in the report. `python scripts/gate.py --changed` a commit; at the tip the full gate `--py --web --against e6aa9a9dcd7ad97327d5542b230b9f746a79279f` once. Name every digest that moves and why.
- **Push** `wip/sl2` after every commit, then `arc/sl2` and `out/sl2-report` (`report.md` under 40 lines). No pull request, no paid call. The repository is public: say what a change does for a person, nothing about any running installation. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

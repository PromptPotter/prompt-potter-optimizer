# hh1: a comparison's offered command grades as its roots did, and two roots weighted at their origins get a verdict

You are chain **hh1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over both.

- **Model: Opus. BASE: `e6aa9a9dcd7ad97327d5542b230b9f746a79279f`** (`origin/arc/ck19b`): `git fetch origin arc/ck19b && git checkout -B arc/hh1 e6aa9a9dcd7ad97327d5542b230b9f746a79279f`. It is the base and the `--against` everywhere. **You land BEFORE the release, so be quick and small.**
- **Beside you: `sl2`** holds the start form, `datasets/{draft_build,draft_patch,ingest}.py`, `domain/{bench,hierarchy,cell_bindings}.py` and `webapp/`. Do not touch them.
- A reader with fresh eyes ran both findings on the offline world. **Reproduce each first** with a small script under `/tmp`; one that does not reproduce is dropped and named in your report. The root named is a proposal; take a better one if today's lines show it, and say so.

## Finding 1 · the command an answer offers runs under another formula than the one the person picked
Two roots on `justlogic/d234` started with `em_match` and a prompt-length weight laid by the act. The answer reads "Not comparable yet" and offers two paid passes. Neither sends the campaign's `evaluator`, so both run on the dataset's own `label_match` and its own objective, and each ends `verdict … Controlled.` with no word that the criterion
changed. (`embedded_run.py::run_roots`, `mint-campaign`.) `CHANGELOG.md` promises "a verdict or the command that would give one".
Root as proposed: `application/evidence/head_to_head.py::_rows_asks` (about lines 1161 and 1175) sends split, budget and seed alone; it sends the roots' own `evaluator` and `graded_parts` in the act's `campaign_config` wherever the dataset does not declare the same, as it already does for `run_seed`. Look for every other setting of the roots an offered
command leaves out and would silently change the answer (matcher, `fixed_answers`, `panel_gate`, models): one rule for all of them, not one more key in a list.

## Finding 2 · two roots weighted by a value measured at each origin never get a verdict
Two roots with different origin prompts and `target_prompt_chars` at 30%. The mint admits them as alike, both run to their end, each origin has its own median, so the evaluator ids differ, and the answer reads "were graded by different evaluators", though the headline reads the `fitness` part, whose id is the same in both. Each offered pass ends
there again and offers a wider one, at a rising price. All four sliders shown at once are written this way.
Root as proposed: `domain/campaign.py::graded_apart` calls itself one rule "asked by the mint before money and by every read", but the mint (`initialization/mint.py::_graded_on`) compiles unbound while `head_to_head.py` (about line 733) passes the bound `evaluator.id`. `bench_set_of` takes the closure id of the part the headline reads
(`evaluator.role("fitness").id`, as `_origins_read` already does) from both, so the two give one answer. A figure the answer shows that is NOT comparable between the two (the weighted objective, each on its own anchor) says so and enters no verdict.

## How
- **One commit a finding, each green on its own**; they are folded into the release's commit that owns comparisons. Shortest root fix: no new concept, no flag a caller passes to steer a callee. A raised ceiling of the surface ledger is edited with its reason in the commit body. A test only where the charter (`tests/CLAUDE.md`) admits one, in the
  file that holds the rule today.
- **No visible change of the web app.** The repository is public: say what a change does for a person, nothing about any running installation.
- **Proof:** each reproduction red at the base and green at your tip, its output line in the report: for finding 1 the offered pass's `evaluator` and `graded_parts` equal the roots'; for finding 2 a verdict, and no second offer. `python scripts/gate.py --changed` a commit; at the tip the full gate `--py --web --against
  e6aa9a9dcd7ad97327d5542b230b9f746a79279f` once. Name every digest that moves and why.
- **Push** `wip/hh1` after every commit, then `arc/hh1` and `out/hh1-report` (`report.md` under 40 lines). No pull request, no paid call. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

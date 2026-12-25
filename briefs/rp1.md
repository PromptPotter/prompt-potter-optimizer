# rp1: a setting typed for a whole start is used or refused, a reply that left nothing is a miss, and names stay names

You are chain **rp1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over both.

- **Model: Opus. BASE: `e6aa9a9dcd7ad97327d5542b230b9f746a79279f`** (`origin/arc/ck19b`): `git fetch origin arc/ck19b && git checkout -B arc/rp1 e6aa9a9dcd7ad97327d5542b230b9f746a79279f`. It is the base and the `--against` everywhere. **You land BEFORE the release, so be quick and small.**
- **Beside you:** `hh1` holds `application/evidence/head_to_head.py`, `domain/campaign.py` and, in `application/initialization/mint.py`, `_graded_on` alone; `sl2` holds the start form, `datasets/{draft_build,draft_patch,ingest}.py`, `domain/{bench,hierarchy,cell_bindings}.py` and, in `webapp/components/criterion/Criterion.tsx`, `setWeight` and what draws the start form's
  control. Touch nothing of theirs; keep your hunks in the shared files small, they are joined after you.
- A reader with fresh eyes ran these beside the code before the last repairs. **Reproduce each first** with a small script under `/tmp`; one that does not reproduce is dropped and named in your report. The root named is a proposal; take a better one if today's lines show it, and say so.
- **Late words:** before your last gate, `git fetch origin brief/wave-5` once more and read `briefs/rp1-late.md` if it stands.

## Commit 1 · a setting typed for the whole start (the serious one)
`new justlogic/d234 --set config.dataset_split.bench=30 --max-usd 5 --set config.optimization.nodes.minibatch.config.size=4 --root a:config_overrides.optimizer=gepa --root b:config_overrides.optimizer=gepa` (the dataset runs potter): both roots start and are paid for on GEPA's own minibatch size, without a word; before the last repairs both ran at 4. The same over REST, with a
`--config` file, with one such root alone, and with two roots `from` a finished gepa campaign. A potter knob (`l1_generate`) or a misspelt node (`l1_generatr`) beside two gepa roots is accepted and dropped too, where it was refused by name.
Cause: `mint.py` (about line 428) takes `layers.addressed()`, and `authored.py::ConfigLayers.addressed` names the optimizer of the folded BASIS, not of any root; the typed node is then cleared as each root names its own.
Root as proposed: `mint.py::root_plans` is the one place that sees every root. A node typed for the act stands on each root whose own optimizer declares it; one that no planned root's optimizer declares is refused by name (`optimizer_overlay`), as before. `laid_over` then guises no addressee from the basis, and `addressed` serves the check-in's edit alone. The case the
last repair was made for (a on potter, b on gepa, a knob of each) stays right.

## Commit 2 · what a cell that brought nothing back counts as
1. **A target reply cut at its token limit, or not valid JSON, under a grader that reads the trace** (the shipped `answer_grounding`, `evidence_retrieval`): the backend answers 422 with `output_truncated` or `json_parse_failed`, `sample_measurement.py::_send_cell` takes it as answered-nothing with `data = {}`, `answer` binds as empty text but `trace` stays unbound, so the origin
   and each round with such a cell stop (`panel_hole`), and the resume leaves the cell out: a candidate whose own prompt gets its replies cut is not charged for them and can win. `docs/concepts/scoring-and-memory.md` says such a reply is graded. An answered-nothing cell of a connector whose cells carry a trace binds an empty `answer` and an empty `trace`
   (`fitness_fold.py::_trace`), and the grader marks the miss. No longer limited to one backend's words, no flag.
2. **Rows without labels, graded by a judge, every origin reply empty, on a backend that files no warning with an empty reply:** the origin reads healthy (`domain/results_health.py::compute_round_health` takes "no label" for "a verifier graded it") and the whole budget is spent. A reply without an answer counts wherever a part that a role reads takes the answer
   (`PartFacts.reads`), not where the row has a label.
3. **The words of a round that goes on with cells nobody could grade:** with `objective: clamp(fitness - 40 * cost)` and three rows without a price, the readout says "Round 1 elects without the cells nobody can grade" and names them, though potter elects on `fitness`, which they hold, and the next line says 20 of 20. The pass files which part each cell lacks
   (`CellSheet.lacks`), and the line says "without" only where that part is the elected one; the words of `PANEL_HOLE` (`phases.py`) and of `panel_gate` (`campaign_config.py`) follow.

## Commit 3 · names stay names, and three small ones
1. A run listed as `justlogic/d234 ·ffd376` that is moved into a campaign is then listed by its raw id (`commands/campaign_acts.py::_edited_membership`; `mint.py::file_root` holds the same fallback `or root.campaign_id`); clearing a label inside a campaign does it too. The rule of `roots.py::root_name` names it, in both places.
2. Duplicating a run whose name has no Latin letter gives the heading `campaign`, the next one `campaign-ecb83975`; `Prüfung Zürich` becomes `Pr-fung-Z-rich` (`roots.py::campaign_asked`). Accents fold to their base letters, and where nothing is left the heading is the dataset and its id suffix, never the word `campaign`.
3. Labels that are JSON objects: the pick list offers one matcher and, once it is picked, never again the share per graded key the check-in had drafted. `matchers.py::fitting_texts` returns that text too, by the rule `draft_build.py::drafted_part` drafts by.
4. A pinned candidate of another campaign reads as its whole address until its values arrive (`webapp/lib/hooks/useLeaderEvidence.ts`, about line 112): `reads.ts::pinnedRead` already read the entry and keeps only its subject and refusal; it keeps the label too.
5. The head line over a pinned run's sliders is read with the names of the run on screen (`Criterion.tsx::CriterionLine`, about line 83), so a weight that only the pinned run has prints as a raw formula: it takes the names of the `Criterion` that draws it.

## How
- **Three commits, each one subject, each green on its own**; they are folded into the release's commits that own them. Shortest root fix: no new concept, no flag a caller passes to steer a callee. A raised ceiling of the surface ledger is edited with its reason in the commit body. A test only where the charter (`tests/CLAUDE.md`) admits one, in the file that holds the rule today,
  replacing what it covers.
- **No visible change of the web app but the ones named.** The repository is public: say what a change does for a person, nothing about any running installation.
- **Proof:** each reproduction red at the base and green at your tip, its output line in the report. `python scripts/gate.py --changed` a commit; at the tip the full gate `--py --web --against e6aa9a9dcd7ad97327d5542b230b9f746a79279f` once. Name every digest that moves and why; `CHANGELOG.md` only where one of its sentences would else be untrue.
- **Push** `wip/rp1` after every commit, then `arc/rp1` and `out/rp1-report` (`report.md` under 40 lines, finding by finding, net lines by kind). No pull request, no paid call. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

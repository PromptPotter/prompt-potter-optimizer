# Gate readings: measurements, flakes and sightings

One line each: the reading, what is owed. Nothing here is debt: a reading enters
[`code-debt-cleanup.md`](../specs/code-debt-cleanup.md) only when a root is named (its rule 5); a line naming R<n> is
that root's evidence. A line goes when its owed reading is taken and acted on.

## The gate and the suite

- **Vitest's start meets load inside the gate** (R30, Windows desk): its workers meet a hard-coded start limit (60 s,
  90 s; vitest 4.1.12, no option lifts either) under the other checks' load. **Re-test, on the desk:** five looping
  builders plus one gate reap no worker.
- **An ad-hoc `mypy` run poisoned the gate's `.mypy_cache`** (12-10): `gatehouse has no attribute doors` until it was
  cleared; the gate's mypy now owns its cache. Never reproduced on Linux. **Re-test, on the desk:** a bare
  `mypy scripts`, then `gate.py --only mypy`, is green.
- **A round's cost sits in the run's write path** (r30c, 12-12, the old suite under cProfile): a run's job led,
  `read_model.py::Log.append` next; a CAPO round on 16 rows walks in ~0.7 s, a tenth of it one `fsync` of
  `charges.jsonl` per send. b8-home-3 refuted both one-stat roots for an append: the path stat catches another
  process's move, the pre-write fstat an unterminated tail. Operator, 2026-11-26: removing indirections closes it,
  never added complexity for seconds.
- **The offline world's label hits all came through `extract_last_bold`'s fallback** (12-02), because the world answered
  bare labels; it answers the form now, so this decides nothing about keeping the fallback. **Owed:** count
  `answer_form=fell_back` on a paid TEXT-asked run's hits first.

## Flakes and unreproduced sightings

- **Both SIGINT legs' `resume` once exited 1 with no output** (12-09): three reruns did not reproduce it.
  **Re-test:** the legs' exits are logged with their stderr.
- **A cold dashboard read races its facts' first write** (11-29; R25): `served_dashboard.py`'s `ServedDashboard`
  raised 34 `extra_forbidden` errors on a launch's read while starting up; green on rerun. r25 replayed 7,651 reads
  and none raised; a read files nothing now, so no half-written file is a read's. Left: a model built before its class
  completes. **Re-test:** a dashboard read during a launch's first write answers the starting state, never a 500.
- **A re-score under the served formula disagrees with the served tree** (12-04, PLAUSIBLE; R25): `lens=score:fitness`
  flipped one candidate's divergent mark in the same measurement. Owner: `mask/tree_lens.py::lensed`. **Re-test:**
  under `lens=evaluator:<part>=<its served text>`, every candidate's value and mark equal the unlensed read's.
- **A wiped campaign answered two failure kinds:** a still-open tab's `/campaigns/<wiped>/pipeline` read 400 beside
  404s, and only a 404 stops the asking. Unreproduced (w7-small, every hop shape). **If it recurs:** capture the exact
  `at` the tab sent; an absent campaign is a 404 at every read.
- **The running indicator hides behind another element** (operator, 12-02): not reproduced at 390 px, where both dots
  are on top. **Next:** the page and width of the operator's own screen.
- **An uploaded draft's roots are not priced until its dataset lands** (12-03). Suspected root: the price reads the
  archive by dataset name, not by the draft's hash. **Re-test:** they are priced before it is committed.
- **Unverified, for the next change to each file:** `shell/CriticalAlertBanner` builds `Said` rows in the browser and
  orders them by `TONES`; `cycle_files.list_cycle_files` walks all of `.runtime/` and filters after; a `/hierarchy`
  200 replaces every entry object `lib/hooks/useRegistry.ts::useRegistry` indexes.
- **An `l1_critique` spent its whole output budget before any content** (12-11): `minimax/minimax-m3.1-flash`,
  `finish=length`, 16,000 output tokens, 0 visible, `reasoning_chars` 63,020, then a full `clean_reask`; 1 of 466
  calls on the desk. A second sighting names its node, model and `reasoning_chars` here.

## Run and store timings

- **On Windows a replace is refused while a reader holds the file:** one thread looping `write_bytes` and four looping
  `read_bytes_optional` for 20 s has 86 of ~210 writes refused past `store/io.py::_atomic_replace`'s three tries. Live
  2026-11-19 it cut an L4 outer cell (`WinError 32`). Reads sharing delete refuse more (95 of 99); a POSIX rename lands
  every write but reads then see the file absent, a silent wrong read. **Decided 2026-11-27:** keep the retrying reads;
  Linux is untouched. **Re-test:** that loop, 0 refused writes and 0 absent reads.
- **`infrastructure/store/io.py::write_json` indents every file**, which forces json's pure-Python encoder. **Decided
  2026-11-27:** a run folder is read by people and stays indented; only `dashboard.json` is a candidate for compact,
  once priced. **Re-test:** a cProfile of one run ranks `json.encoder` low, or the format is a decision.
- **A resume's wait is unattributed:** up to 72 s on the box, about 0.3 s offline, so it sits on the backend's network
  edges. The press waits for the backend once, bounded (`domain/run_handles.py::PressWait`); a longer wait is its job's,
  which asks again as it opens. **Owed:** time `probe_backend`, `served_pipeline`, `ensure_model_capabilities` and the
  term push there for one paused cycle, then drop what the job re-does.
- **The first verify after a pause started 38 s late** (2026-11-06, live; a warm one 1 s):
  `commands/measuring.py::verify_candidate` opens the session, scans the archive (`measurements_for_config`) and fits
  the ruler (`judging_ruler`). **Owed:** time the three on a cold verify, `command` → the `verify` phase's `enter`,
  then cut the one that holds it.
- **A cold process folds each log it reads again** (12-27, a desk home of 18 runs, medians of 3): the first dashboard
  of its largest run (16 MB, 7,609 lines) is 2.3 s, the campaign list 5.9 s, a `resume` to its first send 12.1 s; with
  the folds' copies on disk, since deleted, 0.7, 3.3 and 14.2 s, and each round close wrote for 0.4 s.

## Trials and decided leads

- **The default host pin is a trial with no verdict:** `domain/pipeline_overlay.py::pin_default_routes` pins every
  node's model, and `bench/llm_call.py` the optimizer's own calls. **Decided:** a model keeps its pin only where its
  realized cache share and effective $/M beat running uncached. **Re-test:** the `spend by node:` block at each twin's
  `readout.log` stop (`render/ansi.py::render_spend_breakdown`).
- **A fork cannot narrow a dead param axis:** a rebase applies `ForkProposal.unlock_schema_field_rename` alone.
  **Decided 2026-11-27:** a narrowed `param_allowed_values` is fork-only: one `ForkProposal` member mapped to one
  path of its `ConfigPatch`. **Re-test:** `git grep -n "class ForkProposal" -A20 -- promptpotter`.

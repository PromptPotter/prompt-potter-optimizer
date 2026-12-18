# ev1: a judge is one model call a part makes, its verdicts re-derive from filed replies, and its archive re-files without the judge key, proven on banked legs

**ROOT:** the evaluator root (no ledger section yet; its number is the lander's): "A campaign's evaluator is one map of
named expressions over the run's record. Every number a reader ranks, cuts or reports on is a named part; a reader
keeps only its choice among named values. Every key reads the closure ids of the parts its reader names, and nothing
else." This is a proof link, like ev0 (`origin/out/ev0-report`). It builds nothing that lands.

It answers what **the call link (B2)** rests on, stated here whole so the checks stand however B is cut. Today:
- `measure_sample` runs every judge inside the cell and banks the verdict in the answer's row
  (`scoring/sample_measurement.py:514-522`);
- a replayed row never reaches a judge: `scoring/walk.py:240` grades `cached.replayed()` with the sync scorer;
- one hash over all of a campaign's judges keys the archive (`judges/registry.py:50-53`;
  `initialization/wiring.py:237`, `:256-258`).

B2 makes a judge a `model(...)` call inside a part, made after acquisition for fresh and replayed rows alike. Its
reply is read from `judge_reuse`, keyed by the request alone (`judges/call.py:18-50`), and judged rows re-file
without the judge key. **CHECKS A, B, C, D** each gate B2. **Your report also gates B1's landing.** The object link
B1 builds while you run and lands only once your report is pushed. Green and pushed in time, B lands as two landings,
B1 then B2; red, or not pushed when B1 is ready, B lands as one landing built as two pushed stages. The report states
the facts that choose (§ Report, "For B's cut").

**FILE SET:** none in the tree. You write three files, on the report branch alone:
- `report.md`
- `ev1/proof.py` (the throwaway; one file, subcommands `census`, `a`, `b`, `c <data root>`, `d`, and the internal
  `leg` entry the patched runs start through)
- `ev1/printed.txt` (everything the script printed, whole, appended per subcommand)

**ROWS IT DISSOLVES:** none. A proof closes no row.

## House rules
**Model: Opus.** One link: a census, then four checks, each with a verdict line.

**BASE: `<BASE>`** = `ef9b0bda2`, chain evj's landing on `origin/release/next` (evj's own commit: `ba3e1a6b1` on
`arc/evj`; the landing adds doc rows, a `scripts/metering.py` cap base and a ledger row, and moves no line cited
here). It holds link A (eva: one function table, `class Function`, `ABSENT`) and evj's two judged legs,
`potter/every-judge` and `potter/graded-fitness-resumed`. Every `promptpotter/` `file:line` below was read at
`064d685f3`, and each cited line still stands at `ba3e1a6b1`. evj moved `scripts/offline_run.py` and
`scripts/offline_world.py`, so their lines are from `ba3e1a6b1` where marked and from `064d685f3` elsewhere.
Paths are under `promptpotter/application/` unless they start with `promptpotter/` or `scripts/`, or with
`domain/`, `infrastructure/` or `config/` (each under `promptpotter/`). **Cite defs; recount every line at your
base.** `briefs/common.md` binds you. Where this brief differs, this brief wins. **It differs:**
1. **Read-only on the tree.** No file under `promptpotter/`, `scripts/`, `tests/`, `docs/` or `webapp/` takes a hunk.
   Before the last push, `git status --porcelain -- promptpotter scripts tests docs webapp` prints nothing; print it.
2. **No `arc/ev1`, no `wip/ev1`.** You push one branch, `out/ev1-report`, and nothing else. These parts of
   `common.md` do not apply, because there is no diff: § Git arc push, § THE CODE AND THE SUITE SHRINK, § Proof at
   the tip, and § CENSUS FIRST (its holder census of a diff). Its SPEC line does not apply: your spec is this brief.
3. **A patched run is not a scenario.** `common.md`'s "add no scenario; stop and report" binds the leg table and the
   journeys, which you never edit. The runs below (§ Shared mechanics) are process-local. They live under `/tmp/ev1/`
   and are never filed in the leg store. Every result they carry is labelled **constructed** in the report.
4. **Durability without a wip branch:** build `out/ev1-report` off `<BASE>` at once (`git checkout -B out/ev1-report
   <BASE>`). Commit `ev1/proof.py` as soon as `census` runs. Push `HEAD:refs/heads/out/ev1-report` after every commit,
   after every verdict line, and at least every ~20 minutes. A successor continues from `origin/out/ev1-report`,
   running only the checks that have no verdict line yet.
5. **Verdict lines are written last and exactly.** `report.md` opens with four lines, each alone on its line, in this
   order, each written only once its check has fully run:

   ```
   CHECK A: PASS
   CHECK B: PASS
   CHECK C: PASS
   CHECK D: PASS
   ```

   or `CHECK X: FAIL <one sentence naming the first differing case>`. Until a check has run, its line is absent. B2's
   guard is `git show origin/out/ev1-report:report.md | grep -cE "^CHECK [ABCD]: PASS$"` printing `4`. Write nothing
   else that matches it. Right after the verdict lines come the `NOT PROVEN:` lines, one per claim a check could not
   prove on banked data: `NOT PROVEN: <check> <claim>: <reason> (<homes searched>)`. A NOT PROVEN line never turns a
   verdict red. It tells B2's brief what still stands on constructed or absent evidence.
6. **No new test, no fact, no gate run.** The proof is the script's printed output. The only tree scripts you run are
   the offline run that builds the legs and `--digests`; the patched runs below start through your own
   `ev1/proof.py leg`.
7. **No paid call, ever.** Every reply is read from a filed `judge_reuse` or from the offline world. A reply the proof
   cannot find makes the part absent and is counted; it never causes a send. The session holds no provider key; do
   not add one (`scripts/offline_run.py:4114` at `ba3e1a6b1` refuses a real key in any leg).
8. **Every home you write is a copy under `/tmp/ev1/`.** Never write into the leg store (`.gate_cache/`) or any
   banked home in place: copy it first (`cp -a`). `ev1/proof.py c` refuses a path inside the leg store or equal to
   the data root `Root.from_env()` names.
9. ENV as `common.md`, whole. The co-author line names the model you run as.

**NOT LANDED:** `git ls-remote origin refs/heads/out/ev1-report` printed nothing at `064d685f3`'s publish. If it prints a
ref: read `report.md` there. Four verdict lines present means this chain is done: say so and stop. Fewer means
continue from its `ev1/proof.py`.

**WAITS-ON** (content checks at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print | At `ef9b0bda2` |
|---|---|---|---|
| eva landed | `git grep -c "^class Function:" <BASE> -- promptpotter/application/scoring/formula/functions.py` | 1 | 1 |
| **evj landed: a judged leg for each of the four shipped judges exists in `scripts/offline_run.py`** | `git grep -ohE "\b(SIMPLEQA\|SEALQA\|EVIDENCE_RETRIEVAL\|ANSWER_GROUNDING)\b" <BASE> -- scripts/offline_run.py \| sort -u \| wc -l` | 4 | 4 (1 at `064d685f3`) |
| the judge path stands | `git grep -c "^async def ask" <BASE> -- promptpotter/application/scoring/judges/call.py` | 1 | 1 |
| four shipped judges | `git grep -cE "_BUILTIN.*SIMPLEQA, SEALQA, EVIDENCE_RETRIEVAL, ANSWER_GROUNDING" <BASE> -- promptpotter/application/scoring/judges/registry.py` | 1 | 1 |
| the verdict is banked in the row | `git grep -c "judge_readings=terms.judged" <BASE> -- promptpotter/application/scoring/sample_measurement.py` | 1 | 1 |
| a replay never reaches a judge | `git grep -c "ctx.scorer.grade(cached.replayed())" <BASE> -- promptpotter/application/scoring/walk.py` | 1 | 1 |
| the judge keys the archive | `git grep -c 'JUDGE_INSTRUMENT_KEY = "judge_instrument"' <BASE> -- promptpotter/application/initialization/wiring.py` | 1 | 1 |
| the resume replays decisions | `git grep -c "def resume_with_divergence_check" <BASE> -- promptpotter/application/bench/resume.py` | 1 | 1 |
| the comparator | `git grep -c "^def trace_moved" <BASE> -- scripts/gatehouse/offline_legs.py` | 1 | 1 |

(The `\|` in a table cell is a plain `|` in the command.)

**evj's two legs.** Every check below points at them (lines at `ba3e1a6b1`):
- **`potter/every-judge`** (`Leg` row `EVERY_JUDGE`, `offline_run.py:3976`): potter's warm leg under the four
  `SHIPPED_JUDGES` (`:349`), each its own term named by the judge. Its knobs:
  - `--varied-grades`: the graders answer `"A"`, `"B"`, `"C"` or `"not A, so C"` by call, the last being the reply
    on which the first-letter and last-letter parses split;
  - `--varied-answers`: one row in `READ_APART_EVERY` (`offline_world.py:81`) answers padded, blank or empty;
  - `--varied-traces`: three turns, turns past the grounding pair's 6000-character tail, or no trace
    (`offline_world.py::FakeBackend.read_apart`).
- **`potter/graded-fitness-resumed`** (`Leg` row `f"{GRADED_FITNESS}-{RESUMED}"`, `:3982`; knobs `--graded
  --varied-grades --graded-fitness` and `--pause-in-walk=2`): one `simpleqa` term, `graded`, as the fitness.
  `Knobs.config` lays `scoring` as `{"per_sample": "graded"}` (`:940`). The run pauses inside **round 2's** walk and
  resumes, so its decisions read a verdict, one replayed cell reads its archive row, and **round 1**, the closed
  round, re-grades off its banked verdicts.

Find both with `git grep -nE "EVERY_JUDGE|GRADED_FITNESS" <BASE> -- scripts/offline_run.py`, and read evj's report,
`git show origin/out/evj-report:report.md`, its "Appendix: for ev1" above all. Print each id with its home.

**Three facts a trial measured before this brief.** Re-check each at your base, and print where it differs:
- `per_sample: graded` resolves with no matcher;
- the ledger files no `graded`: read a decision's verdict from its `result.fitness`, or join it to its archive row by
  `result.answer`;
- the archive drops `reasoning_trace: ""` at filing, so an empty trace reads back as no field.

**RUNS BESIDE: anything.** It edits no file. A link that lands on release/next while you run does not move your base.

## Shared mechanics

**The legs.** Build them at `<BASE>`: `python scripts/offline_run.py --optimizer potter --optimizer gepa --optimizer
capo` (evj's two legs run under `potter`). It prints `leg <name> <home>` per entry.
Lines in this section are at `ba3e1a6b1`.
- A leg's data root is `<home>/data` (`offline_run.py:560`).
- Its ledger is `data/projects/*/campaigns/*/cycles/*/.runtime/cycle_events.jsonl`, its archive
  `data/projects/*/measurements/`, its judge replies `data/projects/*/judge_reuse/<hash_call>.json`.
- Every request the world answered is captured as `<home>/requests/<node>_<call>.json`
  (`scripts/offline_world.py:594`, `:608-618`). A judge's call is `sha256(prompt[len(prefix):])[:12]`, prefix =
  `rubric.split("{question}")[0]` (`:560`, `:574-575`). Its reply is `grader_replies[draw("grade", node, call) % n]`
  (`:590`). **A content hash, so the capture holds no arrival order.**

`tests/edges/step_homes/` are old-key landing fixtures: never read them. **Print the path of every file each check
read.**

**A patched run** (D's R1 and R2, and R0 where built) is one leg's child process started by you, never by the offline run's pool.
`ev1/proof.py leg <patch set> <workspace> -- <child argv>` runs under the env `serve_legs` lays
(`scripts/offline_run.py::serve_legs`, `:4035`: `child_env() | leg_env(data_root(workspace))`, cwd the workspace).
It imports `scripts/offline_run.py` as a module, applies its patches in its own process only, then calls
`run_child_leg(parser().parse_args(argv))` (`:4113`). That call files `trace.json` and the derived files
(`file_derived`). The child argv is the one `run_legs` builds (`:4394`, `:4473`): `--child potter --rounds=<R> --rows <N>
--bench-trigger <B> <knobs>`, with R, N and B the offline run's own defaults (`parser`). Compare two runs only by
`scripts/gatehouse/offline_legs.py::trace_moved(now, then)` (`:212-227`: world, decisions two levels deep, requests);
`[]` means unmoved.

**Today's judge path, driven without a send** (A, B, D): run the real code, `judges/registry.py::_compute` →
`Judge.grade` → `judges/call.py::graded` → `ask`, with two replacements in `call.py`:
- its `account_stores` becomes a stub whose `judge_reuse.answer(send, *, node, kind, provider, request)` records
  `request` and answers the reply a home's `judge_reuse` holds under `hash_call(request, provider=provider)`
  (`infrastructure/llm/reuse_cache.py:34`). It never calls `send`: a miss raises;
- its `keyed_client` becomes one that raises.

The recorded `ChatRequest` is "what today's path sends".

**The language.** Start from ev0's script (`git show origin/out/ev0-report:ev0/proof.py`). It already holds:
- `render` (`{name}` only, never `str.format`) and `score_of`;
- a `model` that reads a filed reply and never sends (`ReplyBank`);
- the evaluator, the ledger and archive readers, and the cell-to-archive join.

Where eva's landed table now holds a row ev0 wrote by hand (`ABSENT`, `average`, `field`, `same`, `keys`), call the
tree's (`scoring/formula/functions.py`). One rule from ev0 binds: **generic functions only**. A row is generic when
its arguments are fields, row sets, references, numbers and strings, and it holds no judge's name, rubric, parse or
default model. `score_of(reply, table, pick="last")` is generic; `grounding_parse(reply)` is not. Name every function
and every record field you needed beyond eva's table, with its signature and the check that needed it: B2 builds
exactly that list.

## The census (first; print it whole)
**D's leg is `potter/graded-fitness-resumed`.** Before it, no banked leg's decision read a verdict:
`potter/capped-graded`'s formula reads no `graded` (`offline_run.py:928`, at `ba3e1a6b1`). `run_one` (`:1048`) pauses
the leg and resumes it in the same process under `OnDivergence.HALT`, so the resume replays the filed decisions
(`bench/resume.py:157-190`). Print, from its ledger, one round where the election or the race compared two arms whose
`result.fitness` differ: the evidence that its decisions read a verdict.

**R0, a fallback only (constructed).** Build it in `/tmp/ev1/runs/judged-r0/` only if that leg shows no such round
(the world grades every cell alike) or holds no replayed judged cell:
- argv: `potter/graded-fitness-resumed`'s own, from its `Leg` row;
- one patch: the world's grader answers a letter fixed by the request, e.g. `"ABC"[int(sha256(prompt), 16) % 3]`. One
  request always answers one letter, and the verdicts vary across cells.

R0 must exit 0 and show the round above. Each claim it stands in for gets its `NOT PROVEN:` line, and every R0 number
in the report is labelled constructed.

**The census** (`ev1/proof.py census`), per built leg and R0 (counted apart, constructed):
- archive rows; rows whose `grading.judges` is non-empty (judged), **by judge name**; judged rows carrying the
  term's value in `pipeline_data` (ev0 read `pipeline_data.graded`); rows with non-empty `judge_readings`;
- judged cells whose `predicted` has surrounding whitespace, is blank, is `""`, or is `NO_RESULT`; judged cells with
  `pipeline.question` set; cells with non-empty `turns`, with a `reasoning_trace`, and with neither;
- cold files (`ArchiveFile.COLD`, `<file key>.jsonl.gz`, `measurement_archive.py:65`) and their lines, by moved
  field;
- `judge_reuse` files, and every file under the data root naming `judge_reuse`; captured judge sends (`requests/<judge name>_*.json`); ledger lines filed per judge send, if
  any kind does (`llm_call` records, `domain/records/llm_calls.py:135`, labelled `<judge>:<role>`). Name the kind;
- ledger `sample_scored` lines, and how many are replays: the field the ledger files for `MeasuredCell.replayed()`'s
  `cached=True` (`domain/scoring.py:284-287`), which evj read as `cached`;
- banked legs whose formula reads a judge term, and the distinct verdict values their decisions compared;
- every file under the data root holding the literal `judge_instrument`, by kind;
- static: `git grep -nE "judge_instrument|JUDGE_INSTRUMENT_KEY|cell_identity|instrument_of" <BASE> --
  'promptpotter/**/*.py'`.

## Expected readings (evj's report, measured on its two workspaces per leg at `ba3e1a6b1`)
The census should reproduce these. Print each beside what you read. A difference is not by itself a FAIL. Name it,
and the check reading that leg says what it moved.

**`potter/every-judge`:**
- 326 archive rows, 783 grader captures, 783 `judge_reuse` files, so A's multiplicity expects 783 distinct part keys
  over fresh rows;
- cells by answer: as is 232, padded 24, blank 36, empty 34. Cells with turns: 122;
- all 24 padded cells have `simpleqa` graded on the stripped text;
- on blank and empty cells only `evidence_retrieval` sends (32 and 30): it needs no answer and asks with
  `predicted_answer=""` (`judges/grounding.py:113`). The other three judges are absent there;
- 161 requests render turns, 26 of them cut to the tail. 46 no-trace cells have both grounding judges absent. No cell
  with a trace lacks its verdict.

| Judge | Captures | Replies A / B / C / "not A, so C" | Labels banked | Absent | "not A, so C" banked as |
|---|---|---|---|---|---|
| simpleqa | 157 | 33 / 42 / 40 / 42 | CORRECT 121, INCORRECT 69, NOT_ATTEMPTED 66 | 70 (no answer) | CORRECT 18 |
| sealqa | 157 | 31 / 42 / 44 / 40 | CORRECT 111, INCORRECT 73, NOT_ATTEMPTED 72 | 70 (no answer) | CORRECT 16 |
| evidence_retrieval | 259 | 66 / 64 / 67 / 62 | SETTLED 71, PARTIAL 70, MISSING 139 | 46 (no trace) | MISSING 9 |
| answer_grounding | 210 | 43 / 48 / 68 / 51 | GROUNDED 45, PARTIAL 51 (0.5), UNGROUNDED 122 | 46 (no trace), 62 (no answer) | UNGROUNDED 6 |

**`potter/graded-fitness-resumed`:**
- `campaign.json` reads `"per_sample": "graded"`;
- 208 grader captures and 208 `judge_reuse` files. Replies: A 52, B 51, C 45, "not A, so C" 60;
- `graded` values: 1.0 × 201, 0.0 × 161;
- the first run ends PAUSED inside round 2's walk, and the resume ends SUCCESS after 4 of 4 rounds;
- one replayed cell, filed `cached`, in round 2. Its archive row carries `graded` 1.0;
- round 1's election read a verdict, its arms' mean fitness 0.559, 0.65, 0.6 and 0.55. Arms differ on fitness in
  every round. **So D runs on this leg, and R0 is not expected to be built.**

**evj's Symptoms 1-3 are ev1's, and each has one fate here:**
1. `offline_run.py::synthetic_rows` (`:626`) sets no `question`, so the question rule's first branch
   (`judges/call.py:70-71`, `pipeline.question`) is banked on no leg. B proves the `query` branch on every banked
   cell, and writes `NOT PROVEN: B question rule, pipeline.question branch: no leg's rows set question`. The root is
   a rows knob that sets `question`, which is a leg change: it is for the lead, never ev1's.
2. `domain/results_health.py:222`: a `NO_RESULT` origin cell grades the origin `degraded` (`origin_incomplete`), so
   no leg builds a judged `NO_RESULT` answer, and the answer rule's `NO_RESULT` branch (`judges/call.py:65-67`) is
   banked on no leg. B proves the rule on its answer table (no reply needed). If the census finds no judged
   `NO_RESULT` cell, B also writes `NOT PROVEN: B answer rule, NO_RESULT branch on a banked cell: no leg builds one`.
3. `judges/call.py:80-82`: an unparseable reply banks an absent verdict, its `error` reading "grader returned no
   verdict in ...". No leg holds one, because every reply the world gives parses under both rules. B's letter-map
   table proves that the parse misses and the part goes absent. B writes `NOT PROVEN: B an unparseable reply banked
   absent: no leg's grader answers one`. Whether the part's `ABSENT` keeps today's `error` text is B2's call: print
   both, and list it under "What did not fit" if no generic row can hold it.

Symptom 4 (`judges/grounding.py:36-86`: the grounding rubrics quote the question, answer and trace unfenced) is B2's.
ev1 carries it into "For B2" and does not test it.

## CHECK A: a judge's call, rebuilt as a part, is the request today's path sends, for fresh and replayed rows
On `potter/every-judge`, `potter/graded-fitness-resumed` and `potter/capped-graded`, and on R0 where built (apart,
constructed). Work per judged ledger row, joined to its archive
line by `result.answer` (ev0's `cell_of`), and per term the row's `grading.judges` lays:
1. **today's request:** today's path driven without a send, its source the home's `judge_reuse`, on the row's cell,
   under the row's own filed `JudgeSpec`;
2. **the part's request:** your `model(...)` row builds `ChatRequest(messages=[{"role": "user", "content": prompt}],
   model, temperature, max_tokens)` from the part's `render`, and its `hash_call` key;
3. **the filed request:** `judge_reuse/<key>.json` exists. For a key the world was asked, the capture
   `requests/<judge>_<id>.json` holds a body whose `messages[0].content` is byte-equal to the part's prompt, with
   `model`, `temperature` and `max_tokens` equal.

Classes, each counted and printed:
- **fresh** rows;
- **replayed** rows (the census's field; `potter/graded-fitness-resumed`'s replayed judged cell): today they never
  reach a judge (`walk.py:240`), so "today's request" is what today's path sends for that cell when driven;
- **errored** rows (`potter/capped-graded`'s two, where the cap refused the judge's send): no verdict filed. Print
  whether an answer is banked, and that the part's key is not in `judge_reuse`;
- **absent-by-rule** (term, cell) pairs on `potter/every-judge`: no answer (blank or empty) for `simpleqa`, `sealqa`
  and `answer_grounding`; no trace for both grounding judges. Today's judge returns absent without asking. The part
  is absent and calls `model` zero times. `evidence_retrieval` on a blank or empty answer with a trace is
  **fresh**, not absent: it asks with an empty answer.

Then, per home:
- **multiplicity:** the distinct part keys over fresh rows equal the `judge_reuse` keys, no orphan either way, and
  equal the count of captured judge sends. Compare by key with multiplicity (ev0: 84 keys for 121 cells);
- **order:** where the census found ledger lines filed per judge send, their order, cap refusals included where
  filed, equals the order of first occurrence of each key over the fresh rows in `sample_scored` order: the order a
  call stage after acquisition sends in. Where no ordered source exists, write `NOT PROVEN: A send order: ...`. The
  capture names are content hashes, and the world answers by identity (`offline_world.py::ByCallIdentity`, `:515` at `ba3e1a6b1`);
- **a part added to banked answers:** a part for a judge the home never laid finds none of its keys filed. Its
  misses equal its distinct prompts, with zero backend cells re-bought: "adding a part buys only that part's calls".

If `potter/graded-fitness-resumed` holds no replayed judged row, write `NOT PROVEN: A replayed rows on a banked leg`
and take the class from R0, constructed.

PASS: every fresh and replayed row has today's key == the part's key ∈ `judge_reuse`, with captures byte-equal;
every absent-by-rule row makes no call; the multiplicity and, where measurable, the order hold on every home; the
added part's misses equal its distinct prompts; sends 0.

## CHECK B: each of the four shipped judges is one part, and re-derives its filed verdicts on evj's legs
The four (`judges/registry.py:23`), and the facts each part must reproduce, read at `064d685f3`:
- **simpleqa, sealqa** (`judges/simpleqa.py`): prompt `rubric.format(question=, target=ground_truth,
  predicted_answer=answer)` (`:127`). Parse: the **first** standalone `A`/`B`/`C` of the upper-cased stripped reply
  (`:110-116`). Scores `A` 1.0, `B` 0.0, `C` 0.0 (`:105-108`). Absent where no answer (`:123-125`). The two
  differ only in `{extra_rules}` (`:120`).
- **evidence_retrieval, answer_grounding** (`judges/grounding.py`): prompt `rubric.format(question=,
  predicted_answer=answer or "", trace=)` (`:113`). The trace is `_render_turns(turns)` if any turns, else
  `reasoning_trace`, stripped, keeping the **tail** 6000 characters (`:10`, `:15-33`). Parse: the **last**
  standalone letter (`:93-96`). Scores 1.0, 0.5, 0.0 (`:91`). Absent where no trace (`:100-105`); grounding is also
  absent where no answer (`:107-112`). No gold: `needs_gold=False`, so `ground_truth` stays out of the closure.
- **the answer and question rule** (`judges/call.py:65-71`): the answer is `predicted` stripped, absent where `""`
  or `NO_RESULT`; the question is `pipeline.question`, else `query`.

Write each judge as one part:
- `render` over a text part holding the judge's rubric, read off `SIMPLEQA.rubric` etc. and never copied into the
  script;
- `model`, with the stage the row's `grading.judges` filed;
- `score_of` with a constant dict.

Print each part's text, and how you bound `answer`, `question` and the trace.

On every banked judged cell of `potter/every-judge`, `potter/graded-fitness-resumed` and `potter/capped-graded`, with
that home's own `judge_reuse` as the only reply source, compare per (term, cell):
- the part's request key equals today's path's;
- absent exactly where the filed term is absent;
- the score equals the filed one, `==` with the same type;
- the part's matched key, through the judge's letter table, is the filed `judge_readings` label.

On `potter/every-judge` this covers:
- the padded answer (the prompt carries the stripped answer); the blank and empty answers (absent with no call for
  the three judges that need an answer, and sent with `""` by `evidence_retrieval`);
- each trace branch: turns rendered, `reasoning_trace`'s tail, and none (absent for the grounding pair). A trace
  filed as `""` reads back as no field, so it lands in "none"; print that count;
- the reply `"not A, so C"`, which `simpleqa`/`sealqa` score by its first letter and the grounding pair by its last.

ev0 saw 121 / 121 for `simpleqa` on `potter/capped-graded`. R0's verdicts, where built, are printed beside, not in
the verdict.

Print per judge the letter-map table: `score_of(reply, map[, pick])` beside `to_score[parse(reply)]` (or absent).
The replies are ev0's eleven (`"A"`, `"a"`, `" B\n"`, `"A."`, `"The answer is A"`, `"C, because B"`, `""`, `"D"`,
`"AB"`, `"CORRECT"`, `"(B)"`) plus `"not A, so C"`, `"A or B? B"`, `"A\nC"`, `"C. A"`. First-match and last-match
disagree on those four. The rows that parse to nothing (`""`, `"D"`, `"AB"`, `"CORRECT"`, or whichever your base's
parse misses) are evj's Symptom 3: beside each, print today's absent verdict and its `error`.

Print an answer table too: `judge_answer` (`judges/call.py:65-67`) beside the part's answer binding, on `"x"`,
`" x "`, `"  "`, `""`, `"NO_RESULT"` and `" NO_RESULT "`. It needs no reply, and it is where Symptom 2's branch is
proven.

Anything a judge or rule needs that no banked cell exercises gets its own `NOT PROVEN: B <judge or rule>: ...` line.
Expect the three that § Expected readings names (the `pipeline.question` branch, a banked `NO_RESULT` cell, a banked
unparseable reply). Nothing is ever stood in for by an invented reply.

PASS: for each of the four judges, every banked cell and every table row is equal, each is one part over generic
rows, and sends are 0. A FAIL names the first cell (judge, leg, cell, filed vs part) and what a generic row could not
hold.

## CHECK C: judged rows re-file without the judge key, every holder re-pointed, on home copies walked twice
**The copies** (under `/tmp/ev1/homes/`, never in place):
- **C1:** `potter/capped-graded`'s data root;
- **C2:** the data roots of `potter/every-judge` (all four judges' keys in one home) and
  `potter/graded-fitness-resumed` (a replayed judged cell, closed round 1 re-graded), one copy each;
- **C4, the cold copy:** a second copy of `potter/every-judge`, compacted before the re-file, so its judged rows'
  traces and turns sit in cold files. Use a banked home's cold files if the census found any. Otherwise compact
  the copy in-process with `compact_measurement_archive(<stores on the copy>, apply=True)`
  (`maintenance/archive_maintenance.py:412`). It moves `reasoning_trace`, `total_time`, `turns` and
  `step_phases` (`domain/scoring.py:353`), the grounding pair's input among them. If it refuses the copy's home as the
  install's (`:403-409`), build the stores with a host identity, and name what you did;
- **C3, the union:** C1 with an unjudged twin's archive filed in beside it, making a home where one configuration was
  measured with and without the judge. Each leg owns its own data root, so C1 alone collides with nothing.
  - The twin is `potter/capped` (`offline_run.py:3926` at `ba3e1a6b1`, its knobs `capped`'s plus `--read-aside`), if its laid chain
    equals `potter/capped-graded`'s but for `judge_instrument`. Print the diff.
  - Otherwise build the twin with `ev1/proof.py leg` from `potter/capped-graded`'s argv without `--graded`, with no
    patch.

**The holders** (print per copy, before): every file holding the literal `judge_instrument`, and every key that
hashes it:
- each archive config key and file key whose laid chain holds it (`infrastructure/store/measurement_archive.py`
  `config_key`, `chain_keys` `:111-114`, `_file_of` `:121-128`); the answer address is `{file_key}.{uuid12}`
  (`:350`);
- each `PartitionRecord.instrument_id` (`domain/records/partition.py:21-22`). Verify it is
  `paired_reading.py::instrument_of` over the params keyed by the identity, as `session.py:160` computes it;
- **each `PartitionRecord.cell_identity`** (`:23-24`; compared at `initialization/mint.py:315` and
  `initialization/open_cycle.py:212`);
- each `Group.cell_identity` (`groups/{id}.json`, `domain/campaign.py:225-237`; compared at `mint.py:355`);
- each cold file: it is named by its file key, and each of its lines holds an answer address (`{"k": address, "pd":
  moved fields}`, `measurement_archive.py:200-220`).

Then list every file holding each such key or address string, by kind: cell files, config files, index lines, cold
files and cold lines, ledger `result.answer`, sample folds, rulers and bench caches, and any other kind the copy shows.
Print kind → files → references.

**The id a judged part reads, per term.** Today one hash covers all of a campaign's judges (`registry.py:50-53`:
`stable_hash` over `[term, fingerprint(spec)]` for every term). B1 keys a judged part by the fingerprint of each
`grading.judges` key its closure names, and no other: `Judge.fingerprint(spec)` (`domain/judges.py:74-83`: name,
version, rubric, stages). Per judged row:
- derive, from the row's own `grading.judges`, each term's fingerprint (`JUDGES.get(spec.name).fingerprint(spec)`);
- recompute `judge_instrument` from them by `registry.py:50-53`, and show it equals the one in the row's laid chain.

Print the count of distinct per-term fingerprints per copy, and every row whose grading and key disagree: such a
row's per-term ids are not recoverable from its own filing.

**The re-file** (written in the throwaway, as a landing step would be):
- strip each judged value (`pipeline_data.<term>` for each term the row's `grading.judges` names) and
  `pipeline_data.judge_readings`. Leave `grading` as filed (its per-term specs carry the ids above), and count the
  rows whose `grading.judges` is non-empty: B2's step translates those;
- strip `judge_instrument` from every laid chain, every `PartitionRecord.cell_identity` and every
  `Group.cell_identity`;
- recompute config keys, file keys, addresses (each keeps its uuid tail) and instrument ids;
- re-point every holder above. A cold file moves to its row's new file key, and each of its lines' `k` takes the new
  address; a judged value found in a cold line's moved fields is stripped as in its row;
- **rename the reply cache as B2 does:** move `data/projects/*/judge_reuse/` to `evaluator_reuse/`, file names
  unchanged (a reply is keyed by its request alone, `infrastructure/llm/reuse_cache.py:34`). Rename every other holder of the name the
  census found in the copy. The tree's own holders (`config/paths.py:168-170`, `infrastructure/store/stores.py:49`,
  `:146`, `infrastructure/data_root.py`, `infrastructure/landing_key.json`) are B2's: list them, and edit none;
- a cache that only derives from rows is either re-pointed or listed "dropped, re-derived", with its count.

**The archive's rule for a held key, stated from the code.** Filing has none: `file_answers` (`:334-371`) appends
each answer under a fresh `uuid` address, whether its (file key, sample key) is already held or not, and drops
nothing. The rule lives on the read side, in two readers:
- `ReplayFeed.advance` (`:537-554`) serves the lowest `(is_deprecated, provenance, created_at)`, the oldest live
  row;
- `standing()` (`:164-172`, read by `infrastructure/store/archive_queries.py:19`) serves the last live row.

If your base differs, state what it holds. Count the (file key, sample key) groups holding more than one row, before
by old key and after by new key. Per group, print which row each rule serves, whether the two rules agree, and
whether the rows' `predicted` differ. A row no rule serves any more is counted as shadowed, never deleted.

**Read-back on the re-filed copy:**
- `answer_of` every cell line, and `MeasurementArchive.list_all()` reads;
- every ledger `result.answer` resolves through `MeasurementArchive.answer`: dangling 0;
- **cold rows:** every cold line's `k` names a row in the cell file of the same new key, and
  `MeasurementArchive.whole` rejoins each compacted row to its moved fields. Check B's parts, re-derived on C4 through
  `whole` with `evaluator_reuse` as the only reply source, equal the filed verdicts, with 0 misses;
- **the renamed cache:** check B's parts, re-derived on every copy from `evaluator_reuse`, have 0 misses, and no
  `judge_reuse` directory remains;
- `ReplayFeed(archive, <the stripped chain>).advance()` serves one answer per sample key (count printed);
- **the resume drift probe:** for each judged campaign, `moved_leaves(<stripped filed cell_identity>, <what a launch
  without the judge key lays>)` is empty, and likewise for each `Group`. The comparand is the unjudged twin's filed
  `PartitionRecord.cell_identity` (C3), or `identity_layer(..., judges=None, ...)` (`wiring.py:241-259`) where you can
  build its arguments. Name which you used.

**Walk twice:** the re-file run again on its own output changes 0 rows, 0 keys and 0 files; a byte hash of the
copy's tree is equal.

`ev1/proof.py c <data root>` takes any data root, so the lead can run it on a desk copy later. Print that command in
the report.

PASS: on C1, every C2, C3 and C4: every row's per-term fingerprints recompute its key; 0 `judge_instrument` left; 0
dangling references, cold lines included; the read-back is clean; the parts re-derive from `evaluator_reuse` with 0
misses; the drift probe is empty; the second walk is a no-op; C3 has more than zero colliding groups; and C4 has
more than zero cold lines. Zero in either of the last two means the fixture failed: FAIL. Collision and shadow counts are reported, never a
FAIL by count. Where the two read rules serve different rows for one group, the report names it under Symptoms: two
rules for "the standing answer".

## CHECK D: a decision that reads a verdict replays the same from re-derived verdicts, and refuses without them
On `potter/graded-fitness-resumed`, the banked leg whose decisions read a verdict. Where the census found it fell
short (no round compared two arms whose verdicts differ, or no replayed judged cell), run D on R0 instead. Then write
`NOT PROVEN: D on a banked leg: <what it lacked>`, and say so in the report's first paragraph. **The base run** is
the leg's argv started through `ev1/proof.py leg` with no patch (R0's own argv and patch where R0 stands in).
`trace_moved(base, <the leg's banked trace.json>) == []` comes first; if it moves, the wrapper moved the run, not
the patch: write D's FAIL saying so.
- **R1:** the base run's argv and patches, plus the call stage simulated. Every `Scorer.grade` (`domain/scoring.py:636`)
  first replaces the cell's judged value, and its reading's label, with what check B's part re-derives from the
  run's own `judge_reuse`, never from the row. A miss leaves the term absent, never a number. This covers fresh rows
  (their reply was cached by today's send in the same cell), replayed rows, and the resume's re-grade of closed
  rounds. Errored rows keep the row rule.
  PASS needs:
  - `trace_moved(R1, base) == []`;
  - the resume's divergence check passed;
  - re-derived values > 0, with the replayed cell and closed round 1's re-grades counted apart;
  - misses 0;
  - the world's judge call count equal to the base run's (the simulation adds and removes no send).
- **R2:** R1 with the run's `judge_reuse` moved aside between the pause and the resume (wrap `Knobs.resumed`,
  `offline_run.py:1013-1031` at `ba3e1a6b1`). PASS needs:
  - the run stops at the resume by name, `ResumeDivergenceError` (`bench/resume.py:177-183`, round and kind
    printed) or a refusal naming the missing replies;
  - the patch's misses equal the absent terms it produced, with no number emitted for a missing reply.

PASS: the base run equal to the banked trace, its decisions reading verdicts, R1 unmoved, R2 refused by name. FAIL names the first moved decision (round,
arm, field) or how R2 went on.

## Stop-ifs
- A WAITS-ON guard false (evj not landed reads here).
- `potter/every-judge` or `potter/graded-fitness-resumed` absent at your base, with no leg of its shape named in evj's
  report: stop. evj has not landed what this brief reads.
- The offline run at `<BASE>` is red before you read anything: stop, name the leg. Nothing here can make it red.
- A provider key in the env, or any path in `ev1/proof.py` that could reach a client's send: stop.
- Any urge to edit a tree file to make a check read: stop. The report says what was unreadable.
- R0 needed and red at `<BASE>`: CHECK D is `FAIL` naming it, and A writes its replayed class NOT PROVEN.
- A check fails its proof twice (`common.md`'s stop rule): write its FAIL line and go on to the next check.

## Keys
None. Nothing lands, so no landing key, served contract, behaviour key or digest can move. Print `python
scripts/offline_run.py --digests` once at `<BASE>`.

## Report (`report.md` on `out/ev1-report`; at most 500 words after the verdict and NOT PROVEN lines, then appendices)
1. The four verdict lines, first, in the exact form above; then every `NOT PROVEN:` line.
2. The base sha, `git log -1 --format=%cd origin/main`, each WAITS-ON as read, and evj's leg ids.
3. The census, as one table.
4. Per check: the homes and files read, the counts, the first disagreement if any, and which inputs were constructed.
5. **For B's cut.** This report gates B1's landing: B1 builds meanwhile, and lands as its own landing only on a green
   report pushed in time. Red or late, B lands as one landing built as two pushed stages. State each fact with its
   check:
   - (i) every filed judged row's per-term fingerprints recompute its key (C), so B1 can key a judged part from the
     row alone while the judge send stands;
   - (ii) the re-file is one step over shapes today's code writes, cold rows and the `judge_reuse` → `evaluator_reuse`
     rename included, and needs nothing B1 changes (C);
   - (iii) the call stage keeps every request and every decision (A, D);
   - (iv) every judge-path line a part's id or the re-file had to read besides `grading.judges` (census), by def.

   Then one line: "The facts point to two landings", when (i) and (ii) hold and (iv) lists nothing; otherwise "The
   facts point to one landing in two pushed stages", naming the fact that failed. A false (iii) re-plans B2 and is
   named, but does not by itself choose the cut.
6. The command for the lead's desk copy (`ev1/proof.py c <data root>`), and `git status --porcelain -- promptpotter
   scripts tests docs webapp`, empty.

**Appendices** (no limit):
- **"For B2":**
  - A's classes and counts;
  - every function and record field beyond eva's table, with its signature, and the AST node types you added;
  - C's holder table, per-term fingerprint counts, collision table and the two read rules' disagreements;
  - C4's cold lines moved and re-pointed, and every holder of `judge_reuse` the rename touched or listed;
  - D's re-derived counts and R2's refusal text;
  - the cap-refused rows' fate;
  - today's `error` text on an unparseable reply beside the part's `ABSENT` (evj's Symptom 3), and evj's Symptom 4,
    the unfenced grounding rubrics (`judges/grounding.py:36-86`), carried as read.
- **"What did not fit":** each construct you wanted and did not allow yourself, with the part that wanted it.
- **"Symptoms":** `file:line`, symptom, suspected root, for anything in the judge, archive or scoring stack that read
  wrong while you were in it.

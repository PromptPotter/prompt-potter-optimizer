The findings of the fresh readers of the last nine chains, each tried again by a second agent that set out to refute it. Numbers are theirs; 9 fell away at the join.

# sweeps

## 1. [important] Whoever reads a candidate's lift in the web app or over the REST API is told it is "vs parent", while it was measured against the last crowned candidate, which need not be its parent.

I ran the real election with the shipped settings (a script). Round 2 crowned C2.1 and round 3 moved on to C3.2 without a crown, so round 4 mutates from C3.2 while its arms are read against C2.1. The name served for that pair was `vs parent on the round's cells`; the sidebar's figure for the same pair says `adopted`. Lines: domain/arm_reading.py:211 `lift_versus("parent", ...)` and runner/measure.py:238 `against = member(adopted)`. The web app shows it at SearchpointDocument.tsx:178 and RoundFileView.tsx:27. The repo's own rule says a parent is what an individual was mutated from. The number is right; only its name is wrong. The chain left it rather than introduced it: 2c1eebe15 moved the pairing and kept the word, and v0.9.2 has it too. The report names phase.py:136 for the same word, but not this line. The same wrong word also stands at race.py:1030 and 1037 (its `parent` is `lineage.adopted`), domain/ruler.py:159, docs/developer/stable-api.md:99 and docs/concepts/the-loop.md:50-51. domain/arms.py:195 prints it for any reference the run never walked as an arm, the adopted included. The report's hold on render/candidate.py:62 is mistaken: that line prints a stage gate's reference, which is the arm's one lineage parent (node_context.py:757-772).

**Root:** `ArmReading.vs_reference_name` says `adopted` and is the one name of that reference. `hierarchy_listing.py:219` reads it instead of spelling the word itself, and `phase.py::round_verdict_basis` says the same. Regenerate webapp/lib/served-values.generated.ts; the two doc sentences follow. The stored texts (race.py's reasons, ruler.py's prompt text, the label at arms.py:195) go with the next change that moves keys. Leave render/candidate.py:62 as it is.

## 2. [important] Whoever hovers a candidate's rate or lift in the web app reads that it is set against the candidate's parent, "the prior round's winner", though the program compares it with the last crowned candidate.

I read SearchpointDocument.tsx:216 ("The candidate's PARENT — the origin at round 0, the prior round's winner after") and :222 ("candidate − parent"), measurements/columns.tsx:60 and 75-76, and webapp/CLAUDE.md:19 (rule I8). The run for the first finding shows the pair is read over the adopted. After a round that held or moved on uncrowned, the prior round has no winner and the comparison still stands on the last crown. OuterSignalPanel.tsx:25 already says ADOPTED. The text is the same in v0.9.2, so the chain left it. One part of the finding is out of date: the waiting chain wk2 already rewrites webapp/CLAUDE.md:28, so only line 19 is open there.

**Root:** Same root as the first finding, closed in one change: the reference of `vs_reference` is the adopted, the last crowned candidate. The two `ArmFacts` hints, the `lift` label and its comment in columns.tsx, and rule I8 say so. Leave webapp/CLAUDE.md:28 to wk2.

## 3. [important] Whoever turns `per_round_resubset` off to compare rounds on the same rows gets new rows every round, and pays for them, against what the setting's own text promises.

I ran the real `AdaptiveQueue.draw` (a script and refute3_cold.py) with a pool of 40, a budget of 10 and the origin on rows 0-9. With the setting off, the rounds draw rows 10-19, 20-29, 30-39, then 0-9. With it on over a cold ruler, which the text calls FROZEN, the same moving rows come out. The rows stay the same only where the pool is no larger than the budget. The cause is `members.py::unseen_prefix`, which puts the line's unread rows first on both paths. The node pane serves this text, and docs/methods/verdict-resolution.md:291-293 repeats it ("that prefix all campaign, so accuracies compare directly") in a file this chain edited. On cost: new candidates pay for their own cells either way, so the extra is the adopted's re-read. Older than the chain. Two neighbours are stale too: knobs.py:150 "highest θ first" (the pool is sorted by lift level) and row_policy.py:52 "the parent's" (it is the adopted's).

**Root:** The description of `AdaptiveQueueKnobs.per_round_resubset`: off, or on a cold ruler, the draw keeps the bank's order with the line's unread rows first. The "Warm-gated" paragraph follows it, and the two neighbours go in the same edit. Then regenerate docs/specs/data-root.generated.json; no landing key moves, because the key strips descriptions.

## 4. [important] Someone deploying by `deploy-linux/README.md` is sent to edit a sign-in file the service never reads, and is stopped at step 2 because no step names the data folder that is now required.

I walked the README on a scratch copy with exactly the values its step names. install-service.sh stops with `DATA_DIR unset`, then, once the example's line is uncommented, with `DATA_DIR=/var/lib/acme does not exist`. The table at README:138 marks DATA_DIR as required, but no step sets or creates it, and deploy.config.example:8 says a commented line uses its default. For sign-in, the unit sets PROMPTPOTTER_HOME to $DATA_DIR, and the program then reads <home>/identity/oidc.json (a script). So the README's `.promptpotter/identity/oidc.json` (lines 68, 326, 450) is read by nobody, and nothing says so; line 75 has the same old path. Also found: the README's first step copies this folder alone, and bootstrap.sh then stops in uv.sh on the missing ../pyproject.toml. All of this is already in v0.9.2. The waiting chain jl1 edits this README and leaves these lines.

**Root:** The README's steps are the def. They run from the checkout, and one step sets DATA_DIR in deploy.config and creates the folder with `sudo install -d`, as the preview section already does at line 290. Every path on the box is written `$DATA_DIR/identity/...` and `$DATA_DIR/projects/...`. deploy.config.example:8 says that a value marked REQUIRED has no default. Do not make a script create the folder: the refusal is what keeps a box with campaigns under $INSTALL_DIR/.promptpotter from starting on an empty root.

## 5. [important] In the candidates' family tree, every candidate that was not selected is a black dot on a nearly black ground, because its style hangs on a class name the page stopped using.

I drew the dots offline in a headless browser with the tree's own stylesheets (a script). `.unselected` computes to fill rgb(0,0,0) and no stroke on a ground of rgb(31,31,31), a contrast of 1.27:1. Under the old class name `eliminated`, with the stylesheet from before the chain, the same dot is a ring in rgb(181,175,165), 7.57:1. No surrounding element sets a fill. The black dot is older than this chain: 43c484413 renamed the class in the component only, so v0.9.2 draws it black too. This chain (16bbca704) then deleted the orphaned `.eliminated` rule as dead instead of renaming it. wk2 keeps the class and adds no rule for it.

**Root:** In candidates.css, bring the deleted rule back under the name the component writes: `.cand-dendro-dot.unselected{fill:var(--color-background-primary);stroke:var(--color-text-secondary)}`. Drop `.cand-dendro-dot.fork`, which no element carries.

## 6. [minor] A first-time user reads in the manual that 9 samples won and 3 lost out of 50 clear zero; for those counts the program prints that they do not.

I printed the manual's round through the readout's own renderers (a script). 9 won, 3 lost, n=50 prints `lift +12.0 pts [-1.6, +25.6]` and `spans 0`, with p=0.146. The manual shows `[+3.1, +20.9]` and `clears 0`. The interval was already wrong in v0.9.2; ef0f79ec9 rewrote the block and kept it, though the report says it was compared with the renderers. The second half holds too: `→ MOVED C3.1, uncrowned` is a round ending potter's shipped `next_parent: not_lost` can produce, and no page of docs/manual mentions it.

**Root:** In docs/manual/04-reading-the-output.md, use counts that separate and copy what the renderer prints. 9 won, 1 lost gives `74% against 58%`, `lift +16.0 pts [+4.0, +28.0]`, `clears 0`, with Delta +16.0 pts. Add `→ MOVED` to the round endings explained below the block.

## 7. [minor] An assistant supervising a run by the `/potter-run` skill looks for a rate-limit line the readout no longer prints, and tests two fields that do not exist.

I fed two hold records to the real narrator (a script) and read the readout's writer (readout.py:161). The line is the warning sign followed by `rate-limited · openrouter`, or `still rate-limited · ...`. The skill's `RATE-LIMITED` differs only in case, so a reader still recognises it, while a case-sensitive search misses it. `panel` exists on none of the arm, pair or round models (refute7_fields.py, properties included). The finding's replacement is the wrong one, though: `panel.scored` and `panel.expected` were the arm's own counts, now under `ArmReading.samples`, not the pair's coverage. potter-self/SKILL.md:49 also names `election.fit`, which `Election` does not have; ar1's report handed that line to ar2, whose report does not mention it. All of it is older than the chains, and no waiting chain touches these lines.

**Root:** In potter-run/SKILL.md, quote `rate-limited · <provider>` and test the served flag `partial_panel` (the arm's own walk is shorter than asked). In potter-self/SKILL.md:49 and 69, name the lift over the adopted (`election.vs_reference`).

## 8. [minor] Someone who reads how a round orders its samples is told, in the architecture contract and three more documents, of a hard-sample ranking that no longer orders anything.

`hard_sample_sorter.py` is imported by two views alone (measurement_log.py and readout.py). The round's order is `row_policy.py::send_rows` over `rasch.py::most_informative`, and the `hard_sample_order` setting itself says it never decides what the engine scores. So architecture.md:242 ("the round order it feeds") is false, and roadmap.md:706 names `build_round_order`, which has been in no code since 0cc3180ec. The other two are weaker than the finding says. verdict-resolution.md:10 rightly says the score serves the ranking alone, and only its word "persisted" is stale, since line 326 says no file holds it. the-loop.md:23 points at the right section under an old name. paper/README.md:148 also names `build_round_order`, outside ar1's half. All of it is older than the chain.

**Root:** architecture.md § 0.5 names `row_policy.py::send_rows` as the load-bearing round order and drops the sorter, which is a view. roadmap.md:706 names the same def, the-loop.md:23 says "ordering by information", and verdict-resolution.md:10 loses "persisted".

## 10. [minor] A developer who follows the dispatch document, the elimination document or the L4 fixture's README into the code looks for names and numbers that are not there.

I checked each name on the loaded models and with a syntax scan of the package (a script). `Round.critique` does not exist: the critique is the `Critique` output in domain/optimizer_state.py, read by `OptimizerState.feedback`. The chain edited dispatch-hub.md:278 itself and left it. No code holds `L3_ESCALATION_TRIGGER` (the class is `L3EscalationTrigger`), `p_better`, `spans_by_round` or `encoded_path`. smoke/README.md:8 says one outer round, while smoke/dataset.yaml sets `rounds: 2` and the offline run keeps both (`l4_world`), except in its origin-only replay. The finding missed a sixth place: the comment at race.py:342 also names `p_better`. All of it is older than the chain.

**Root:** Each sentence names what stands: `OptimizerState.feedback` for the critique, `L3EscalationTrigger`, `p_best` as the smallest `outscored_p` over the rivals, and two outer rounds. The comments at cycle_state.py:1318, family_ray_queries.py:15 and race.py:342 lose the dead names.

## 11. [minor] A developer reading `money_on` finds a cut-off parameter that none of its 17 callers passes, the kind of leftover this chain set out to remove.

I ran my own syntax scan (a script). It finds 17 calls in ar1's tree, none with a second argument or a keyword, and the function is never handed on as a value. No call in any of the eleven other waiting trees passes it either. The parameter was already there in v0.9.2. cf5fa5641 removed unused parameters in this very file, and the report's list of those left on purpose does not name this one.

**Root:** `money_on(subject: Path) -> Money` returns `LedgerIndex.of(subject).view(MoneyFold)`.

## 12. [minor] Someone who installs from PyPI cannot build the image the `dbllmbench` connector asks for, because the patch files its Dockerfile copies are not in the package.

I built a wheel offline from a copy of the connector folder under the tree's own pyproject.toml (a script). It carries dbllmbench.Dockerfile and neither of the two .patch files. There is no MANIFEST.in and no source-control plugin that would add them. The `-search` image, which the Dockerfile's header describes, applies those two files by name, so its build must fail at `git apply`. I did not run Docker, so whether the plain image still builds with nothing to copy is untested. No shipped dataset uses the connector, and a checkout has the files. The gap dates from 5237f9b57 (2026-10-05).

**Root:** In `[tool.setuptools.package-data]` of pyproject.toml, the one list of what ships, add `"connectors/resources/*.patch"` beside the Dockerfile's entry.


# connectors-and-engine

## 13. [blocks_release] A DSPy user whose program's own retriever or tool is down gets a zero scored against the prompt, once the model has replied.

RAN, whole cell through `BackendClient.run_query`, chain's base against tip (a script). After one reply, `requests` ConnectTimeout, ReadTimeout, 503, 429, 401 and 404, `urllib` URLError, a locked sqlite3 and `subprocess.TimeoutExpired` go from UNKNOWN (a hole) at base to REPLY_UNPARSED (charged) at the tip. httpx errors, the builtin TimeoutError and ConnectionError, and urllib's HTTPError 503 stay holes.
RAN, whole `PromptPotterOpt.compile`, twice, with DSPy's own `dspy.ColBERTv2` (t1_compile*.py). With four 503s, base stops `panel_hole`, names the 503, measures again on the second compile, and every arm reads 0.75. The tip does not stop: it banks four charged rows and cuts one arm at 0.0. A second compile with a healthy retriever makes 0 tool calls and replays the same zeros. With fifteen 503s the tip cuts all five candidates, in both compiles.
GROUND FOR THE SEVERITY: it is worse than the chain's base, silent and permanent in the archive. The release's own words promise the opposite: docs/developer/dspy-optimizer.md:31 (`because its own tool is down ... leave the example unmeasured`) and CHANGELOG.md:172 (an error nothing names is no 0).
READ: v0.9.2 charged it too (a bare `raise`, filed UNKNOWN, a charged kind there), so it is no regression against the last release.

**Root:** `connectors/dspy_module.py::_ProgramCalls.program_raised`: turn the default round. Charge only DSPy's `AdapterParseError`, or, after a reply, what Python raises on a value (ValueError, TypeError, LookupError, AttributeError, ArithmeticError, AssertionError) and that is no OSError. Everything else is a hole. As an in-process prototype this made all 16 tool failures I tried holes and kept `int('about 40')` and a KeyError a miss.
The reader's fix (the status off `exc.response`, plus any OSError) still charges sqlite3 and subprocess errors, because it lists the world's faults instead of the reply's.
Two limits I saw. A tool that answers 200 with an HTML page (httpx) or `{'error': ...}` still raises ValueError or KeyError and stays a miss under either fix. DSPy's `ProgramOfThought` gives up with a bare RuntimeError, which becomes a hole; do not add RuntimeError to the charged list, since any library's own fault can carry it.

## 14. [important] A user who writes a cell's own name beside a race's term pays for a race that never cuts a candidate, and neither the start nor any round says so.

RAN, whole campaigns through the real entry, two rounds each, base and tip alike (a script).
Potter: the shipped text cut 1 and 3 arms over 46 and 30 cells. `p_best(objective, over=entrants) * (1 - degraded)` and `... if not errored else 0` were both accepted, cut nothing and bought 60 and 60 cells. No round filed an unread fact, and the readout says `4 raced, none cut, 4 survive`, which reads as an honest race.
CAPO's `beaten_on ... * (1 - degraded)`: 0 cut, 120 and 120 cells, against 85 and 55 for the shipped text.
Potter's `crown ... and not degraded`: an arm at 90% against 30% is `MOVED, uncrowned`, the run ends `Nothing kept`, and the bench stays at 30%; the shipped crown reached 80% on the same rows. GEPA's `stages ... and not degraded` drops every child after 3 cells.
READ, the cause: `_reading` binds only the rows-fold parts outside a term, `_unvalued` looks only inside terms, and the start asks `proven_text` alone.
Not blocking: the chain's base does the same and no shipped text is hit. But brief point 1 asked for exactly this (`If a race text can still go unread, the round files that it did`), and it costs money silently.

**Root:** `scoring/formula/compiler.py::proven_text`: refuse, by name, any name that stands outside every term and is no rows-fold part, as `_rows_fold` already does for the evaluator's own parts. My prototype refused all of the texts above. It spared every shipped text and `p_best(fitness - degraded, ...)`, `... and error_rate <= 0.1`, `... and mean_cost < 0.01`.
Ask it where the text's own scope is not the cell, never by the knob marker's scope: that would refuse LEVI's shipped descriptor `objective`. `_unvalued` then needs no widening.

## 15. [important] A DBLLMBench or n8n user whose key is rejected meets something other than the changelog promises `with every backend`.

Both halves hold, and both are the same at the chain's base, so the untrue part is the new line CHANGELOG.md:173.
n8n half, RAN (`measure_sample` on an n8n session, a script): a webhook 403 `Authorization data is wrong!` is filed CLIENT, charged, with no stop, at base and tip. A 401 becomes KEY_REJECTED at the tip. READ: CLIENT also ends that arm's walk at once (`walk.py::_ABORTS_AT_ONCE`), so every candidate is marked broken for the user's wrong secret. This half carries the severity.
DBLLMBench half, RAN (a whole cell with a stand-in container, t3_dbllm.py): harness exit 1 gives CONNECTION, stop `backend_unreachable`, and the advice to restore the backend or the network. The log lines were my own stand-ins. What decides it is READ: `_failure` has only the branches PROVIDER_THROTTLED, PROVIDER_CREDIT and CONNECTION, so no harness text can reach KEY_REJECTED. It is a hole that stops with the wrong advice, so alone it would be minor.
READ: the author filed the n8n row and the installed Harbor agent in the report. DBLLMBench is named neither there nor in code-debt-cleanup.md.

**Root:** One reader of a refusal's status, `infrastructure/llm/spend_book.py::_status_failure`. `connectors/dbllmbench.py::_failure` should hand it the status the harness reports instead of matching words in a log, which the brief forbids (`nothing is guessed from a text`). n8n should declare on its `Connector` that its 403 refuses the credential, read where `backend.py::_post_once` judges the reply. Until both are done, CHANGELOG.md:173 must name the backends it holds for instead of `with every backend`.

## 16. [minor] A DBLLMBench question that was billed but got no verdict files no cost, so the candidate's mean cost still reads lower than its bill.

The first half holds; the second holds only in part.
RAN, a whole cell with a stand-in container (a script). Three runs billed, one without a verdict: the book holds (2100, 900) tokens, the row is UNSCOREABLE with `step_tokens={}` and `step_timings={}`. The row is just as empty when two of three runs come back, or when the harness fails after two billed runs; the book then holds (1400, 600). The chain's base does the same.
RAN, the fold (t4_fold.py): `arm_fold` skips such a cell (n=3 of 4). The mean is therefore unchanged when the lost cell cost what the others did, and reads low only when it cost more ($0.001 against $0.002 with one $0.005 cell).
READ: under the default `panel_gate: strict` the hole stops the run and is measured again on resume, so the low mean stands only with the gate off. `dbllmbench.py` is not among the chain's files; what the chain made untrue is CHANGELOG.md:177, `An errored cell files what it cost`, which excepts nobody.

**Root:** `connectors/dbllmbench.py::_in_process_run`: build the cell's bill once, where `container_send` returns `usage`, and judge the records in one def whose raise carries that bill. That covers `_failure`, the stall and `project_records` together, instead of adding `spent=` at three raises. Where the harness reported nothing, it stays unknown.

## 17. [minor] An API client that renames `fitness_terms` to `criterion_reads`, as the changelog says, gets a display text where it had numbers.

RAN over the published OpenAPI of v0.9.2 and of the tip (a script, t5_arm.py). `ArmReading.fitness_terms` was `{str: number}`, `Round mean of each formula term`; `criterion_reads` is a string, and no other schema at the tip serves an arm's per-term numbers.
RAN on a real reading (t5_said.py): the field reads `latency 2.65s (n=14)  tokens 1.1k tok (n=14)` where the round holds 1106.5, so the value cannot be recovered from the text.
Two of the other three `renamed` fields changed shape as well. `cell_bindings` rows drop `dial`, `direction` and `primary`. `refused_roots` rows hold `label` and `campaign` where `refused_arms` held `arm_key` and `head_to_head_id`. Only `unit` kept its type.
READ: the next line (CHANGELOG.md:137) names three of a refused launch's four fields; `released_at` now stands only inside the text of `label`.
Minor: only the document is wrong, and a client in a typed language fails loudly.

**Root:** CHANGELOG.md:136-137 must say what each field now holds: `fitness_terms` and its numbers are gone and `criterion_reads` is one display text; which keys a `cell_bindings` and a `refused_roots` row lost or gained; and that a refused launch's time stands in its `label`. If clients are meant to keep the numbers, the one def is `domain/arm_reading.py::ArmReading.criterion_reads`: serve the levels as numbers and let the reader word them.

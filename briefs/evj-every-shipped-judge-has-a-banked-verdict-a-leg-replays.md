# evj: every shipped judge has a banked verdict a leg replays, and one leg's decisions read a verdict and replay it

**ROOT:** the evaluator root (`briefs/evaluator-root-plan.md` § 4 "evj", D18; its ledger number is the lander's, no
ledger section exists yet): "A campaign's evaluator is one map of named expressions over the run's record. Every
number a reader ranks, cuts or reports on is a named part; a reader keeps only its choice among named values. Every
key reads the closure ids of the parts its reader names, and nothing else." The root's call link (B2) turns each of
the four shipped judges into a part and must re-derive every filed verdict from the replies `judge_reuse` keeps,
sending nothing. Today one judge, `simpleqa`, has banked verdicts, on one leg (`potter/capped-graded`), and every one
of its replies is the letter `"A"`. No leg banks `sealqa`, `evidence_retrieval` or `answer_grounding`; no leg banks
the strip-and-skip rule (`judges/call.py:65-67`), the grounding pair's turn rendering or its 6000-character tail; and
no leg's decisions read a verdict. This chain is the **holdout** that banks all of that on today's code, at $0 (the
offline world answers every grader), so the proof link ev1 (checks B and D) and B2's own proof read banked verdicts
instead of NOT PROVEN lines. The old mechanism files the "before".

**FILE SET** (every file this chain edits; § File set names each def and line):
- `scripts/offline_run.py`: two import lines, constants after `CAPPED_GRADED`, five `Knobs` fields with
  `__post_init__`, `config` and `world`, two `Leg` rows appended last in `potter_legs`
- `scripts/offline_world.py`: `ByCallIdentity` (`__init__`, `grading`, one line of `__call__`, `off_script`);
  `FakeBackend` (`__init__`, one added method, one added line in `matches`); one constant
- `tests/journeys/served_leg.py`: one rule's skip (`no_bank_row_outside_the_fence`) and its import
- Regenerated on your branch only if a gate asks: `scripts/complexity_ledger.py::BASELINE` (a raise names its reason
  in the report)

**ROWS IT DISSOLVES:** none. No ledger row names a judged leg; this serves the evaluator root's proof (ev1 checks B
and D, B2's proof). It files no row: § Symptoms ride the report, each to the link that owns it.

## House rules
**Model: Opus.** One link: two legs, the world doors they need, one rule's skip.

**BASE: `<BASE>`** = `origin/release/next` at claim; record its sha after a fresh fetch and use it everywhere. Every
`file:line` below was read at `b3c08fa44` (evd landed: `BENCH` at `scripts/offline_run.py:588-591` states
`"validation": 0`, so every line of that file past `:588` sits 3 below its `064d685f3` number). **Cite defs; recount
every line and count at your base.** `briefs/common.md` binds you; where this brief differs, this brief wins. **It
differs:**
1. **This is a HOLDOUT chain** (`tests/CLAUDE.md` § The holdout: "a new or changed scenario or invariant is its own
   change ... it lands first where it holds on the code as it stands"). common.md's "THE HOLDOUT IS NOT YOURS" is for
   code chains; you write legs, world doors and one rule's skip. You edit **no file under `promptpotter/`, `webapp/`
   or `examples/`**, nor `CHANGELOG.md`, `docs/`, `scripts/gate.py`, `scripts/gatehouse/`, `scripts/leg_store.py`:
   the doc lines ride your report, verbatim.
2. **No new test.** A leg is not a test. No `Invariant` row, no fact, no rule test. The one journey hunk (§ D8) moves a
   rule's skip to the scope its own docstring states; it asserts nothing new. A leg that lays a judge the world never
   answered fails in its own process (§ D7), as `--read-aside` does: a leg premise, never a fact.
3. **Trialled once, by hand.** At brief time a $0 trial laid these doors on a scratch copy of `b3c08fa44` (4 rounds,
   200 rows): both legs exited 0 and built byte-equal twice, and only D8's rule read red. **Your first step is still
   the trial, on your own code** (§ The link, First step), with exact Stops. Every reading that is not a Stop is
   reported beside the brief-time one (§ The link, Expected), and you go on. Never bend a leg to a reading, and
   never reach into `promptpotter/`.
4. **No existing leg moves; no key moves.** Every new door is off by default, and `potter/capped-graded`'s grader
   still answers `"A"`.
5. **$0.** No paid call, no installs. Every judge's send goes to the offline world (`groq`, as `potter/capped-graded`'s
   do). § Stop-ifs holds the one paid question.
6. The co-author line names the model you run as. No xdist, no WSL gate.
7. **`--against <REV>` builds the base's legs itself:** no `/tmp/base` worktree, whatever `common.md` § Proof says.

**NOT LANDED** (on `origin/release/next`; otherwise say so and stop; each command as written, its pipes plain):
- `git grep -cwE "SHIPPED_JUDGES|EVERY_JUDGE|GRADED_FITNESS|GRADER_REPLIES" origin/release/next -- scripts/offline_run.py`
  prints nothing at `b3c08fa44`.
- `git grep -ohE "\b(SIMPLEQA|SEALQA|EVIDENCE_RETRIEVAL|ANSWER_GROUNDING)\b" origin/release/next -- scripts/offline_run.py | sort -u | wc -l`
  prints 1 at `b3c08fa44` (ev1's guard; 4 once you land).

**A FRESH BUILD:**
- `git fetch origin && git checkout -B arc/evj <BASE>`. If `origin/wip/evj` exists, continue from it (read its
  `git log` and `git show` first).
- ENV as `common.md`. Push only `wip/evj`, `arc/evj` and `out/evj-report`. Never `scn/`, `main` or `release/next`.
- Commit as soon as your first edit compiles. Push `wip/evj` after every commit, and a `wip:` commit at least every
  ~20 minutes.

**The link ends** with the trial's readings printed, `python scripts/gate.py --changed` green, the tip proof of § Keys,
one commit whose body names `evj` and the journey hunk, and `git push origin HEAD:refs/heads/arc/evj`.

**WAITS-ON** (content checks at `<BASE>`, each `git grep -c -F "<text>" <BASE> -- <path>`; any false: stop, build
nothing, say which):

| Guard | Text | Path | Must print (at `b3c08fa44`) |
|---|---|---|---|
| the four shipped judges | `_BUILTIN: tuple[Judge, ...] = (SIMPLEQA, SEALQA, EVIDENCE_RETRIEVAL, ANSWER_GROUNDING)` | `promptpotter/application/scoring/judges/registry.py` | 1 |
| a formula may name a judge's term | `judges = NameOwner("a judge of this campaign"` | `promptpotter/application/pipeline_resolve.py` | 1 |
| the wire keeps both traces | `{"total_time", "diagnostics", "reasoning_trace", "turns", "outcome_note", "step_phases"}` | `promptpotter/application/scoring/sample_measurement.py` | 1 |
| the grounding pair reads turns, else the trace | `_render_turns(pd.turns) if pd.turns else pd.reasoning_trace` | `promptpotter/application/scoring/judges/grounding.py` | 1 |
| the tail cap | `_TRACE_CAP = 6000` | same | 1 |
| the strip rule | `predicted = result.predicted.strip()` | `promptpotter/application/scoring/judges/call.py` | 1 |
| the grader door as written | `self.graders[judge.name] = "A"` | `scripts/offline_world.py` | 1 |
| its one answer line | `content = self.graders.get(node) or self._text(node, call, prompt)` | same | 1 |
| the world fakes a trace | `"reasoning_trace": f"offline trace for k={k}"` | same | 1 |
| the candidate line | `"candidate": self._said(label, terminal, node_cfg)` | same | 1 |
| the world's version | `WORLD = "5"` | same | 1 |
| the one judge knob | `graded: bool = False` | `scripts/offline_run.py` | 1 |
| its one world call | `harness.llm.grading(SIMPLEQA)` | same | 1 |
| the fence rule's skip | `p.name.startswith(f"{SIMPLEQA.name}_")` | `tests/journeys/served_leg.py` | 1 |

- **BASE green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
  `capo/interrupted` and `interrupted/new` may read a moved derived `cached` across builds: that is R29's "a terminal
  leg's derived files race its interrupt" (r29c′ link 1's), named, not yours. Any other red at base stops you, named.
- **Print, never assume:** `--digests`; `promptpotter/assets/behaviour_keys.json`'s `world` and each fingerprint;
  `promptpotter/infrastructure/landing_key.json`'s `key`; `served_contract.py::SERVED_CONTRACT`.

**RUNS BESIDE (the holdout lane, serial; you wait on none).** The lane lands r29c′ link 1 · **evj** · B1's lander
patch · the later links' legs (B2, C1, E1, E2) and r22g's and r24g's hunks · **r19d last, before F**.
**`scripts/offline_world.py` is a serial file:** evj's grader door first, then r16h's web node, then r24g. evj keeps
`WORLD = "5"`: its doors are off by default and move no B. Every chain below edits other defs or other lines than
yours; the landers order the patches by def, since an import hunk shifts every line below it. **Your anchors are
laid so that `git apply --check` of `r16h-holdout.patch` and `r21d-holdout.patch` passes on your tip** (checked on
this layout at brief time: both pass, alone and in series). Name in the report any of their patches your base holds.
- **r29c′ link 1** ("a terminal leg's derived files race its interrupt"; not yet briefed). Likely `offline_world.py::
  FakeBackend.matches`' interrupt lines (`:950-953`), maybe `FakeBackend.respond` (`:890-943`) and
  `offline_run.py::run_terminal` / `file_derived`. **You touch `matches` at one added line after `:1006` alone,
  `respond` not at all.**
- **r16h's lander patch** (`r16h-holdout.patch`, after you), a web node for `potter/capped-unmeasured` and
  `potter/arms-unread`. Its hunks: `offline_world.py` a constant near `:340`, `FakeBackend.__init__`'s web lines
  (`:853-869`, adding `self.searches` before `web_usd`), `FakeBackend.declared` (`:880-890`), `matches`' web dict
  (`:989-996`); and **`offline_run.py::Knobs.world`** (`:933-938`, adding `harness.backend.searches` after `:935`).
  So your two `FakeBackend` attributes go after `self.nodes = …` (`:871`, the def's last line), never beside
  `web_usd`; your `harness.backend.varied_*` lines go beside your own `grading` lines (`:927-928`), never after
  `:935`; your line in `matches` goes after `"terminal_node": terminal,` (`:1006`), ten lines below its web hunk.
- **r24g's lander patch** (after r16h on `offline_world.py`): `served_reads` (`:1388-1435`, at `:1424`), and its
  keyword hunks in `offline_run.py` (`:3397`). You touch neither def.
- **r21d's lander patch**: `offline_world.py` imports (`:38-44`), `_priced` (`:288-290`), `openrouter_endpoints`
  (`:1081-1087`). You touch none of them and add no import to `offline_world.py`.
- **B1's lander patch** (right after you): `offline_run.py:181` (`scoring_revisions`' import) and `:3401` (`:3398` at
  `064d685f3`). Your imports are `:182` and one line inserted between `:181` and `:182`, so they abut B1's; its patch
  is re-cut on your tip.
- **r19d** (behaviour key, last in the lane): `offline_run.py::unrun` (`:3568`), `_unvouched` (`:3595`), `_bound`
  (`:3627`), `docs/architecture.md`. You touch none of them.
- **ev1** edits no file. It runs after you land and reads your legs (its checks B and D).

## What this chain decides (final)
- **D1. Two legs, not four.** `potter/every-judge` banks all four judges on one campaign, over every answer and trace
  form a judge reads apart; `potter/graded-fitness-resumed` has its fitness read a verdict, pauses inside round 1's
  walk (`--pause-in-walk=2`, `potter_legs`' `walked`, as the `-resumed` legs at `:3803-3804` do) and resumes, so the
  resume replays a judged cell off its archive row (`walk.py:240`) and re-grades the closed rounds off their banked
  verdicts (`bench/resume.py:168`). `--pause-after=1` would replay no cell (0 `cached` of 362 `sample_scored` in a $0 trial at brief time).
  Four terms on one cell is the shape a multi-step schema takes (`CampaignConfig.judges`' description,
  `domain/campaign_config.py:338-349`), each leg costs a full potter run on every rebuild, and ev1 and B2 read
  verdicts by judge, not by leg. **"Multi-stage" means two judge terms on one cell:** every shipped judge has
  `max_stages=1` (`domain/judges.py:71`), and `build_evaluators` refuses a longer spec (`judges/registry.py:78-80`).
  Never lay a two-stage spec.
- **D2. The holdout names its judges.** `SHIPPED_JUDGES = (SIMPLEQA, SEALQA, EVIDENCE_RETRIEVAL, ANSWER_GROUNDING)`,
  spelled with the four constants (imported from `judges/simpleqa.py` and `judges/grounding.py`), never read off
  `JUDGES` or `_BUILTIN`: the registry is the code under judgement, and a judge dropped there must not drop silently
  from its own judge. ev1's guard counts those four spellings in `scripts/offline_run.py`. Under `--every-judge` each
  is its own term, named by `judge.name` (`simpleqa`, `sealqa`, `evidence_retrieval`, `answer_grounding`), on the
  `grade` stage `Knobs.config` already builds (`groq`, `openai/gpt-oss-120b`, temperature 0.0, `max_tokens` 16).
- **D3. Varied grades.** `GRADER_REPLIES = ("A", "B", "C", "not A, so C")`; a grader answers the one its request
  fixes, `GRADER_REPLIES[draw("grade", node, call) % 4]`, where `call` is the grader's identity
  (`ByCallIdentity.__call__`, `:568-570`: the asker and the hash of what it grades). The world's default stays
  `("A",)`, so `potter/capped-graded` answers as it does. Each judge then banks its three labels and the grounding
  pair its 0.5. **The fourth reply** is the case `grounding.py:94-95` names: first-match (`simpleqa`, `sealqa`,
  `simpleqa.py:110-116`) reads `A`, last-match (the grounding pair, `grounding.py:93-96`) reads `C`. An unparseable
  reply is left out (§ Symptoms 5).
- **D4. Answers, keyed by row.** Under `--varied-answers`, a row whose `draw("varied-answer", query) %
  READ_APART_EVERY` is 0 answers padded: what `_said(label, terminal, node_cfg)` returns (`:873-879`; `**TRUE**` on
  a text-asked node), with `" "` before it and `" \n"` after, so only whitespace differs; 1 answers blank, `"   "`;
  2 answers empty, `""`; any other answers as today. Keyed by the query, so every arm answers that row alike. On a
  blank or empty row `simpleqa`, `sealqa` and `answer_grounding` are absent and send nothing; `evidence_retrieval` still sends (it reads
  no answer, `grounding.py:106-107`). A padded row is graded on its stripped text. The backend passes the candidate
  through untouched: TermNorm declares no `answer_key` (`connectors/protocol.py:296`), so `predicted` is
  `extract_item_label(ranked[0])` as answered (`sample_measurement.py:603-606`, `domain/scoring.py:697-700`).
  **`NO_RESULT` is not built** (§ Symptoms 4).
- **D5. Traces, keyed by row.** Under `--varied-traces`, a row whose `draw("varied-trace", query) %
  READ_APART_EVERY` is 0, 1 or 2 answers a `turns` list of three turns; 3 answers one whose rendering passes
  `_TRACE_CAP`; 4 answers `"reasoning_trace": ""` and no `turns`; any other answers as today (the world's
  `reasoning_trace`, no `turns`). So all three branches of the grounding pair's trace bank: turns rendered
  (`grounding.py:15-27`), the reasoning trace (`:30-33`), and none, where both are absent and send nothing
  (`:100-105`; `""` reaches the judged cell, since `sample_measurement.py:614-616` drops only `None`, though the
  archive row later drops it). A turn is `{"index": i,
  "source": "agent", "step": "search", "tools": ["web_search"], "reasoning": f"offline thought {i} for k={k}",
  "message": f"offline step {i}", "observation": f"offline evidence {i} for k={k}"}` (`domain/scoring.py::TurnRecord`),
  turn 1's `message` `""`, so the render's skip of an empty field banks too; on the long list, turn 2's
  `observation` is `"offline evidence " * 400` (6,800 characters). Turn text is a pure function of the row's draw and
  `k` (the cell's skill, as `:1000`'s trace states it) and quotes no query. `READ_APART_EVERY = 12`: 3 rows in 12
  answer padded, blank or empty, and 5 in 12 a trace other than today's, on draws apart.
- **D6. The verdict as fitness.** Under `--graded-fitness` the config's `scoring` block is laid with `per_sample`
  `"graded"` and its other keys as laid (justlogic's `per_cell` kept, `assets/datasets/justlogic/family.yaml:68-88`).
  It refuses without `--graded` in `Knobs.__post_init__`, as `--edit-definition` refuses without `--pause-after`.
  `graded` alone resolves (a $0 trial at brief time filed `"per_sample": "graded"` in `campaign.json`); a refusal is
  Stop 1. The comment above `grade` (`offline_run.py:907`, "the formula reads no `graded` term") is reworded: it
  holds unless `--graded-fitness`.
- **D7. A grader the world never asked fails its leg.** `ByCallIdentity.off_script` (`:612-620`) also names each laid
  grader the world never answered (`self.graders` less `self.calls`), and `run_one`'s existing check
  (`offline_run.py:1053-1054`) refuses the leg naming it. The other six callers of `off_script` (`:1845`, `:1881`,
  `:1932`, `:2101`, `:2701`, `:2754`) lay no grader, so the clause reads nothing there. It is the root sentence's
  one choke point: a later change that stops a judge sending would otherwise leave this leg banking nothing for it,
  in silence, until a proof read its census. On the resumed leg one harness spans the pause and the resume
  (`run_one`, `:1024-1053`), so the clause reads both runs' sends. The resume re-grades closed rounds off the
  archive rows' banked verdicts (`bench/resume.py:168` → `closed_rounds.py::walked_rows`), a replayed walk cell
  reads its row (`walk.py:240`), and `judge_reuse` answers only a fresh cell whose grader prompt was already sent.
- **D8. The fence rule skips every shipped grader.** `served_leg.py::no_bank_row_outside_the_fence` (`:1964-1977`)
  states its scope ("a row is data ... wherever an optimizer quotes it"; "a `simpleqa` grader is no optimizer") and
  skips `simpleqa`'s captures alone (`:1972`). The other three graders quote the question unfenced, so the rule reads
  red on `potter/every-judge`. Its skip reads every `f"{judge.name}_"` of `SHIPPED_JUDGES` (imported from
  `offline_run`, in its existing import block), and the `SIMPLEQA` import (`:84`), whose one use this was, goes. Its
  docstring keeps the rule's stated scope, "a grader is no optimizer", for every shipped judge, and drops "its
  published rubric quotes the question unfenced on purpose": that holds for `simpleqa` and `sealqa`, not for the
  grounding rubrics, which are this repo's own (`grounding.py:36-86`; § Symptoms 6 goes to B2). What it asserts of
  every optimizer capture is unchanged. Name the hunk in the commit body.
- **D9. `WORLD` stays `"5"`.** Every door is off by default, so no straight run's or nested L4 leg's decisions or
  requests move, and a bump voids every banked L4 cell for nothing (`offline_world.py:69-73`). This differs from the
  plan's "B (`WORLD`, if the world gains a door)": the plan's bump was conditional on a moved straight run.

## Census (no commit; its output opens the report; recount each at your base)
A hit outside § File set is a cut: one line under "Rows to file". Three cuts stop the chain.
1. **Every builder of a judge spec in the holdout:** `git grep -n "JudgeSpec(" <BASE> -- scripts tests`:
   `offline_run.py:913` (the `graded` term) and `tests/rules/test_scoring_formula.py:288` (a rule's own; not the
   holdout, no hunk).
2. **Every caller of the grader door:** `git grep -n "\.grading(" <BASE> -- scripts tests`: `offline_run.py:928` alone.
3. **Every reader of `ByCallIdentity.graders`:** `git grep -n "graders" <BASE> -- scripts tests`:
   `offline_world.py:528`, `:556`, `:568`, `:584` alone.
4. **Every journey that reads grader captures by a judge's name:** `git grep -nE "SIMPLEQA|simpleqa" <BASE> --
   tests/journeys`: `served_leg.py:84`, `:1968`, `:1972` (one rule).
5. **Name collisions** (one line, as written):
   `git grep -nwE "every_judge|varied_grades|varied_answers|varied_traces|graded_fitness|read_apart|GRADER_REPLIES|SHIPPED_JUDGES|READ_APART_EVERY|EVERY_JUDGE|GRADED_FITNESS|every-judge|graded-fitness|varied-grades|varied-answers|varied-traces" <BASE> -- scripts tests docs promptpotter`
   printed nothing at `b3c08fa44`. `judged` already means "checked by a journey", and "form" names `AnswerForm` and
   `ReplyForm`, so no new name uses either.
6. **Where the backend answers a cell:** `final_ranking` and `reasoning_trace` are built at `offline_world.py:999-1000`
   alone; `git grep -n '"turns"' <BASE> -- scripts` prints nothing (no door answers turns).
7. **Readers of a cell's turns in the package:** `git grep -nE "\.turns\b" <BASE> -- promptpotter`:
   `potter/dispatch/injections/panels.py:488` (an `N turns` note on L1's panel, so `potter/every-judge`'s optimizer
   prompts read it), `judges/grounding.py:32`, `sample_measurement.py:617` (`n_turns`, `n_tool_calls` and
   `search_step_turns` filed as observations; no formula reads them). None runs on a straight run.
8. **What keys a behaviour key:** `offline_run.py::straight_draws` (`:3492`) names the straight draws alone, and
   `unrun` reads `ran_lines(home / name, recursive=False)` (`:3573`), the straight run's own. A new potter leg feeds
   no fingerprint. Confirm both at your base.

## File set (every def changed; any other file or def is a cut)
`scripts/offline_run.py` (lines at `b3c08fa44`):
- imports: `:182` gains `SEALQA`; one line above it imports `ANSWER_GROUNDING, EVIDENCE_RETRIEVAL` from
  `promptpotter.application.scoring.judges.grounding`.
- constants, after `CAPPED_GRADED` (`:343-346`), each with a one-line comment: `SHIPPED_JUDGES` (D2), `EVERY_JUDGE =
  "every-judge"`, `GRADED_FITNESS = "graded-fitness"`, `GRADER_REPLIES` (D3).
- `Knobs` (`:810`): five fields appended after `graded` (`:882-884`), each with its docstring: `every_judge: bool`,
  `varied_grades: bool`, `varied_answers: bool`, `varied_traces: bool`, `graded_fitness: bool`, all `False`. `leg_flags`
  (`:4031`) types each flag off its field and `run_child_leg` (`:4070`) passes every `RUN_KNOBS` field: neither takes
  a hunk.
- `Knobs.__post_init__` (`:886`): D6's refusal.
- `Knobs.config` (`:901-915`): the `judges` laid from `graded` and `every_judge` together (one dict, `None` when
  empty); `scoring` under `graded_fitness` (D6); the comment at `:907`.
- `Knobs.world` (`:917-938`): the `grading` call at `:927-928` becomes one per judge the config laid (`config.judges`,
  each `Judge` found by name in `SHIPPED_JUDGES`); right after it, under `varied_grades`,
  `harness.llm.grader_replies = GRADER_REPLIES`, then `harness.backend.varied_answers` and `.varied_traces` from
  their knobs. All of it before `:929`: **nothing at `:933-938`**, r16h's hunk.
- `potter_legs` (`:3839`): two rows appended LAST in its returned list (after `ARMS_UNREAD`'s at `:3942`, or whatever
  row is last at your base):
  - `Leg("potter", EVERY_JUDGE, (*warmly, "--every-judge", "--varied-grades", "--varied-answers", "--varied-traces"),
    "every shipped judge, on every answer and trace form")`
  - `Leg("potter", f"{GRADED_FITNESS}-{RESUMED}", (*warmly, "--graded", "--varied-grades", "--graded-fitness",
    walked), "a judge's verdict as fitness, paused in a walk and resumed")` (`walked` is `:3859`'s,
    `--pause-in-walk=2` at the default `pause_after`).
- **Not touched, by name:** `run_one`, `Harness`, `campaign_config`, `BENCH`, `banked`, `leg_table`, `leg_flags`,
  `run_child_leg`, `unrun`, `_unvouched`, `_bound`, `straight_draws`, `behaviour_keys`, every other `Leg` row.

`scripts/offline_world.py`:
- `READ_APART_EVERY = 12` and its comment, beside `INTERRUPT_AT_CELL` (`:78-79`).
- `ByCallIdentity.__init__` (`:519-542`): `graders` becomes the set of graded node names (`:527-528`), and a new
  `grader_replies: tuple[str, ...] = ("A",)` beside it, its comment naming `simpleqa.py::_LETTER_TO_LABEL` (the
  letter's meaning moves here from `grading`'s docstring).
- `ByCallIdentity.grading` (`:550-556`): adds `judge.name` to `graders`; its docstring says the reply is drawn from
  `grader_replies` by the call.
- `ByCallIdentity.__call__`: `:584` alone. A grader's content is `grader_replies[draw("grade", node, call) %
  len(grader_replies)]`; any other node's is `_text` as today. Its `elif node in self.graders` (`:568`) reads a set
  as it read a dict.
- `ByCallIdentity.off_script` (`:612-620`): D7, one clause and its docstring.
- `FakeBackend.__init__` (`:817-871`): `varied_answers` and `varied_traces`, `False`, with a comment, after
  `self.nodes = …` (`:871`, the def's last line). **Nothing at `:853-869`**, r16h's hunks.
- `FakeBackend.read_apart(self, query: str, said: str, k: int) -> dict[str, Any]` (new, after `matches`): the keys
  D4 and D5 lay over the reply's `data` (`final_ranking` for a varied answer, `turns` and `reasoning_trace` for a
  varied trace), `{}` where neither knob applies to the row.
- `FakeBackend.matches`: one added line in the `data` dict, `**self.read_apart(query, self._said(label, terminal,
  node_cfg), k),`, after `"terminal_node": terminal,` (`:1006`). A later key wins in a dict display, so its
  `final_ranking` and `reasoning_trace` replace `:999`'s and `:1000`'s. `_said` runs twice per cell: a pure read of
  the declared graph, no draw. **No other line of `matches`**: not the interrupt (`:950-953`), not the web dict
  (`:992-994`).

`tests/journeys/served_leg.py`: `SHIPPED_JUDGES` added to the `from offline_run import (...)` block (`:20-73`); the
`SIMPLEQA` import (`:84`) deleted; `no_bank_row_outside_the_fence` (`:1964-1977`), its docstring and skip (D8).

**Read, never edited:** every file under `promptpotter/`; `scripts/leg_store.py`, `scripts/gatehouse/`,
`scripts/gate.py`; `tests/journeys/conftest.py`, `tests/journeys/test_*.py`; `docs/developer/offline-run.md` (its
rows ride the report).

## Symptoms at `b3c08fa44`
1. **One judge has banked verdicts, and only the letter `"A"`** (`offline_world.py:556`): `simpleqa` on
   `potter/capped-graded`. The grounding pair's 0.5, both parse rules, the strip rule, `_render_turns`, the tail
   cap and the no-trace absence (`grounding.py:100-105`) are banked nowhere. Fixed here.
2. **No leg's decision reads a verdict** (`offline_run.py:907`). Fixed here (`potter/graded-fitness-resumed`).
3. **`synthetic_rows` sets no `question`** (`offline_run.py:617-633`), so `judge_question`'s `pipeline.question` branch
   (`call.py:70-71`) is banked on no leg. Not built: a rows knob would re-cut the leg's bank through a `run_one` hunk,
   and the plan names no such leg. ev1 prints it NOT PROVEN. Report it; the lead decides.
4. **An empty ranking (`NO_RESULT`) on the origin grades it `origin_incomplete`** (`domain/results_health.py:222`; and
   `unscoreable` past `UNSCOREABLE_RATE`, `:211`), a health path no judge row needs: the judge reads `""` and
   `NO_RESULT` by one clause (`call.py:67`). Not built; ev1 prints it NOT PROVEN.
5. **An unparseable reply banks an absent verdict** through `graded`'s `parse` returning `None` (`call.py:80-82`). It
   is not in `GRADER_REPLIES`: on `potter/graded-fitness-resumed` it would leave fitness absent on that cell, a leg
   about something else. ev1's constructed letter-map table covers it.
6. **For B2, not here:** the grounding pair's rubrics are this repo's own (`grounding.py:36-86`), not upstream's, and
   quote the question, the answer and the trace unfenced; D8's rule skips graders by its own scope, and R27's fence
   covers potter's wire alone. Whether a part's rendered text fences a row is B2's decision when the rubric becomes a
   part's text.

## The link. Two legs bank every shipped judge's verdicts; one's decisions read a verdict and replay it

**Probes** (print before and after; each command as written, its pipes plain; "at base → target"):
- `git grep -ohE "\b(SIMPLEQA|SEALQA|EVIDENCE_RETRIEVAL|ANSWER_GROUNDING)\b" -- scripts/offline_run.py | sort -u | wc -l`:
  1 → 4.
- `git grep -cwE "EVERY_JUDGE|GRADED_FITNESS" -- scripts/offline_run.py`: nothing → 4 or more.
- `git grep -c "SIMPLEQA" -- tests/journeys/served_leg.py`: 3 → nothing (the docstring says graders).
- `git grep -c 'WORLD = "5"' -- scripts/offline_world.py`: 1 → 1.
- `git diff --stat <BASE> HEAD -- promptpotter webapp examples docs CHANGELOG.md scripts/gate.py scripts/gatehouse scripts/leg_store.py`:
  empty.
- `git diff --stat <BASE> HEAD -- tests ':!tests/journeys/served_leg.py'`: empty.

**First step: build each new leg alone, twice, before the gate.** The store is keyed by content, so a second
`offline_run.py` on one tree builds nothing. Build by hand, as `run_legs`' `spawn` starts a leg, in scratch
workspaces outside the repo and never the leg store. The harness, a throwaway never committed:
```python
"""runleg.py <workspace> <optimizer> [knobs...]: one child leg of this tree's offline run, by hand."""
import os, subprocess, sys
from pathlib import Path
tree, (ws, opt, *knobs) = Path.cwd(), sys.argv[1:]
ws = Path(ws).resolve()
sys.path[:0] = [str(tree / "scripts"), str(tree)]
import offline_run as o
ws.mkdir(parents=True)
env = o.child_env() | o.leg_env(o.data_root(ws)) | {"PYTHONPATH": str(tree)}
argv = [sys.executable, "-X", "utf8", str(tree / "scripts" / "offline_run.py"), "--child", opt,
        "--rounds=4", "--rows", "200", "--bench-trigger", "at_end", *knobs]
with (ws / "run.log").open("w", encoding="utf-8") as out:
    print("exit", subprocess.run(argv, cwd=ws, env=env, stdout=out, stderr=subprocess.STDOUT).returncode)
```
From your tree's root, two workspaces per leg (`scripts/leg_store.py:40`: 4 rounds, 200 rows, `at_end`; check the
knobs against the rows you appended, `--hardness=4` being `warmly`):
- `python runleg.py <scratch>/ej-a potter --hardness=4 --every-judge --varied-grades --varied-answers --varied-traces`,
  then `ej-b`;
- `python runleg.py <scratch>/gf-a potter --hardness=4 --graded --varied-grades --graded-fitness --pause-in-walk=2`,
  then `gf-b`.

**Where a leg's readings are** (under `<ws>/data/projects/default/`):
- the archive rows: `measurements/cells/*.jsonl`, each row with its `judge_readings` (label, score, `why`) and term
  values;
- the cached grader replies: `judge_reuse/`;
- the ledger: `campaigns/<id>/cycles/<cycle>/.runtime/cycle_events.jsonl`. Its `sample_scored.result` holds `fitness`
  and `answer`, never `graded`, `judge_readings` or a trace: read a verdict off the archive, joined by `answer` where
  a ledger event needs one;
- the captures: `<ws>/requests/`, a grader's as `<judge>_*.json`.

**Print:**
- **every-judge:** exit; per judge, its captured grader requests, its replies by text, its banked labels and scores
  by label (archive `judge_readings`), and its absent verdicts by `why`; cells by answer (padded, blank, empty) with
  the judges that sent on each; grader requests whose `Trace:` block renders turns (it holds `[0] agent |
  step=`); requests cut to the tail (their `Trace:` block lacks `[0] agent` and is 6,000 characters long); no-trace
  cells, counted by the grounding pair's `judge_readings.<judge>.why` (the archive row drops `reasoning_trace: ""`,
  so the row cannot count them); `cmp` of `trace.json`, `derived.json`, `bill.json` across `ej-a` and `ej-b`.
- **graded-fitness-resumed:** exit; the first run's end (`paused`, inside round 1's walk) and the resume's end reason
  and rounds; `campaign.json`'s `per_sample` (`"graded"`); `graded` values banked by value (archive); the resume's
  replayed cells (`cached: true` on its `sample_scored`) and that each carries `graded` on its archive row; **one
  round where the election or the race compared two arms whose fitness differ**, from the ledger's
  `sample_scored.result.fitness` (the evidence its decisions read a verdict); `cmp` of the three files across `gf-a`
  and `gf-b`.

**Stops (exactly these):**
1. a child exits non-zero, whatever it names (D7's `off_script` line, a resolve refusal of a judge term, `banked`'s
   "ended diverged");
2. on every-judge, a judge banks no verdict, or fewer than its three labels;
3. on every-judge, no capture whose reply is `"not A, so C"` banks `A`'s label for `simpleqa` or `sealqa`, or none
   banks `C`'s for `evidence_retrieval` or `answer_grounding`;
4. on every-judge, no padded cell graded on its stripped text (the grader's request holds the answer without its
   whitespace); no blank cell or no empty cell; a blank or empty cell on which `simpleqa`, `sealqa` or
   `answer_grounding` sent; or one with a trace on which `evidence_retrieval` did not;
5. on every-judge, no grader request rendering turns (`[0] agent | step=search | used web_search`), none whose
   rendered trace was cut to its tail, or no cell where both grounding judges are absent for want of a trace;
6. two workspaces of one leg differ in `trace.json`, `derived.json` or `bill.json`;
7. on graded-fitness-resumed, the banked `graded` holds only one value, or the resume replays no cell.

**Expected** (the brief-time trial; a different count is reported, never a stop):
- every-judge: exit 0 in 55–68 s; each judge its three labels, the grounding pair its 0.5; `"not A, so C"` banks
  CORRECT for `simpleqa` (69) and `sealqa` (59), UNGROUNDED and MISSING for the grounding pair (54, 63); padded 24,
  blank 36, empty 34; 161 requests render turns, 26 cut to the tail, 46 cells where both grounding judges are absent;
  `no_bank_row_outside_the_fence` yields 626 grader captures before D8's skip and none after.
- graded-fitness-resumed (laid then with `--pause-after=1`; `--pause-in-walk=2` sends the same 208 grades and exits
  0 in 47 s): `graded` 1.0 × 201, 0.0 × 161; arms differ on it in every round; with `walked`, one replayed cell.

Report the reading that stopped you, with the cells and captures it counted. **Reported, never a stop:** every count,
each leg's wall and the captures' total size.

**Then:** `python scripts/gate.py --changed` per commit; at the tip, the full gate with `--against <BASE>` (§ Keys).
Every existing `served_leg.py::INVARIANTS` rule and every journey fact runs over the new legs there. Expected red at
base, closed by D8: `no_bank_row_outside_the_fence` on `potter/every-judge`. **Any other rule or fact red on a new
leg is a stop:** name it, push the arc as it stands, and do not edit it. A rule that reads red because the engine is
wrong is an engine finding: print its line; the lander freezes the legs for a fix chain.

**Stop-ifs:**
- **The paid one: the offline world cannot fake a grounding trace without a paid reply.** The brief-time trial found
  it can, and by reading: the world
  answers `reasoning_trace` on every cell (`offline_world.py:1000`), the wire keeps it and `turns`
  (`sample_measurement.py:154-156`, `:613-617`), the grounding pair reads both (`grounding.py:30-33`), and a judge's
  send goes to the offline `groq` row as `potter/capped-graded`'s 84 replies did. **If the trial finds a grounding
  verdict that needs a real reply, spend nothing and stop that leg only:** report the provider, model, send count
  and the rate table's price for them; drop `potter/every-judge`'s row, its knobs, `READ_APART_EVERY`, `read_apart`
  and its line in `matches`; land `potter/graded-fitness-resumed` with the grader door (D3, D7) and D8's hunk only if
  a laid shipped judge still needs it. Then B1 proceeds on `simpleqa`'s legs (`potter/capped-graded`,
  `potter/graded-fitness-resumed`), and ev1's check B reads the grounding pair's cached replies from a real home
  copy's `judge_reuse` instead of a leg. Say which in the report's first line.
- Any trial Stop; any existing leg moves under `--against`; `--digests` or `behaviour_keys.json` moves; a key in
  § Keys moves; a hunk is needed outside § File set (name it; do not write it).

## Keys (the ledger's letters)
- **L, SC, T: untouched.** No file under `promptpotter/` changes. `landing_key.json`'s `key` and `SERVED_CONTRACT`
  print equal at base and tip.
- **P, B: none.** `--digests` line-equal at base and tip; the default run prints `unchanged
  promptpotter/assets/behaviour_keys.json`. New legs are no straight draw (census 8). **`WORLD` stays `"5"`** (D9); a
  bump is a stop.
- **Under `python scripts/gate.py --py --web --against <BASE>` at the tip:** every existing leg reads `UNMOVED;
  derived UNMOVED`, `potter/capped-graded` among them (its grader answers `"A"`, its captures byte-equal); two lines
  read `new leg`: `potter/every-judge` and `potter/graded-fitness-resumed`. `capo/interrupted` and `interrupted/new`
  may read a moved derived `cached` while r29c′ link 1 is out (house rules, BASE green); if that link is in your base,
  they read `UNMOVED` too. An edit to either world file re-keys every stored entry, so every leg rebuilds once: the
  base cost, not a move.

## Lander's checks
1. `git diff --stat <BASE> arc/evj` names only § FILE SET. Under `tests/journeys/` only `served_leg.py`, and there only
   D8's hunk and its import; the commit body names it.
2. `python scripts/gate.py --against <BASE>` on the desk reads as § Keys. Then ev1 runs (it waits on this landing).
3. B1's lander patch at `scripts/offline_run.py:181` is re-cut on this tip and lands next; on `offline_world.py`,
   r16h's patch, then r24g's, apply on this tip; r19d lands last in the lane, before F.
4. `docs/developer/offline-run.md` takes the report's two table rows, after `potter/capped-graded/`'s (`:57`).
5. Nothing to `CHANGELOG.md` (no user-facing change). The ledger: nothing closed, nothing filed; Symptoms 3 to 5 go to
   the lead for ev1's report, Symptom 6 to B2's brief.

## Report (`report.md` on `out/evj-report`; at most 400 words, then appendices)
**First, a checklist.** Mark each item `TAKEN` with its number, or `STOPPED: <the stop-if>`:
- the base sha; each WAITS-ON; BASE green; which beside-chains' patches your base holds; the census (eight classes,
  counts, new hits);
- the six probes; the trial: each leg's readings beside § Expected, both workspaces, every Stop checked;
- the tip: `--against` (existing legs UNMOVED with their count, the two `new leg` lines, any `capo/interrupted`
  reading); `--digests` at base and tip; `behaviour_keys.json` and `WORLD`; the landing key and served contract
  unmoved; the tip's diff by file.

**Then:** the commit, with +added / −deleted in `scripts/` and in `tests/`; `test_lines` and `test_facts` before →
after (no fact added); any `BASELINE` raise with its reason (the holdout's own substance); each leg's wall; what was
decided in-run.

**Appendices:**
- **`docs/developer/offline-run.md` rows** (verbatim, the lander's), one per new leg, in the table's voice: what the
  leg runs, which knobs, what it banks (for every-judge: the four judges, the replies, the answer and trace forms; for
  graded-fitness-resumed: a verdict as fitness, the pause, what the resume replays).
- **For ev1:** per leg, the census line ev1's check B reads (judged rows by judge, absent verdicts, cells by answer
  form, cells with turns, `judge_reuse` files, captures by judge), and the round of the graded-fitness leg whose
  election read a verdict.
- **Rows closed:** none. **Rows to file:** none, unless a cut. **Symptoms:** `file:line`, symptom, suspected root.

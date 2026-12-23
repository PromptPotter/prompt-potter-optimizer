# w97: L1 reads a window at a fidelity, and both are values of its transcript knobs

**ROOT: the evidence value** (`docs/specs/roadmap.md` § L4 closure item 9, first ring; issue #97; feature work under
the lever root, never a debt root): *what a potter node reads of the line's runs is one stated value on its row:
how many rows, how many rounds back, how whole. Every layer that moves it writes that value on the one overlay
channel; no panel, layout field or second knob holds a part of it.*

**Before the freeze, and why** (the lead has not ruled; this is the planner's recommendation, by link): links 1
and 2 are un-run potter member code, so they re-key every potter seat once through the behaviour key and, in link
1, the treatment. Landed before the seats are bought that costs nothing. Landed after, every potter seat's origin
is bought again: price unknown (lv1's step counted 5 seats on the nested leg, each "cost unknown"; the kept panel's
size was not read). At the shipped defaults no request and no decision moves, so they add no behaviour to the
freeze, only a wider value space. Link 3 is engine code every selection runs; it can wait if its key print is
empty, and rides here because nothing is kept yet. What waits, and does: declaring the levers (values only, chain
`w97b`), L2's reach (chain `w97c`, priced below), the overlap reading (chain `ov1`), the paid comparison.
**"Wait" is right instead if** the first climb will not vary L1's evidence at all, or if it wants a different
window reader than decision 2's (a second reader is new member code and a second re-buy): then dispatch nothing.

**Three links [L T P B SC].** Model: Opus. Chain id `w97`. Push only `wip/w97`, `arc/w97`, `out/w97-report`. No paid
call, no xdist, no WSL gate. **BASE:** in the stub. Every line, count and key below was read at `0ac7a0245`
(lv1 link 1 landed), BEFORE fm1, e2b, lv1b and l1c: **cite defs, and recount at your base.** Nothing here was run
in a worktree; "read" marks a claim taken off the source, "ran" a printed one.

**NOT LANDED:** `git grep -c "transcript_rounds" origin/release/next -- promptpotter` prints nothing.

**WAITS-ON** (at `<BASE>`; any false: stop, build nothing, say which). The second column was run at `0ac7a0245` and
at each chain's tip (`a82217885` l1c, `e58005b6d` e2b, `13aa36d12` lv1b), so both values are real:

| Guard | Check | Must print (at `0ac7a0245`) |
|---|---|---|
| fm1 landed (a miss row names the keyed readings it lost) | `git grep -c "| missed:" <BASE> -- promptpotter/application/optimizers/potter/dispatch/injections/panels.py`, and its own landed check off its report | ≥ 1 (nothing; fm1 is unbuilt, so its string may differ: read its report) |
| e2b landed (crown and race stops are texts) | `git cat-file -e <BASE>:promptpotter/domain/crowning_bar.py` | an error (exists; an error at `e58005b6d`) |
| lv1b landed (the treatment hashes said values) | `git grep -c "exclude_defaults" <BASE> -- promptpotter/application/optimizer_manifest.py` | 1 (nothing; 1 at `13aa36d12`) |
| l1c landed (a citation is scored, never a refusal) | `git grep -c "in_no_panel" <BASE> -- promptpotter/application/optimizers/potter/behavior_checks.py` | 1 (nothing; 1 at `a82217885`) |
| the window is a bool | `git grep -c "earlier_runs" <BASE> -- promptpotter docs webapp research scripts .claude` | `panels.py` 2, `knobs.py` 1, `potter/pipeline.yaml` 2, `docs/specs/data-root.generated.json` 4 (the same at all three tips) |
| the fixed caps | `git grep -c "TRANSCRIPT_QUERY_CAP\|GROUND_TRUTH_CAP\|TRANSCRIPT_PREDICTED_CAP\|JUDGE_REASON_CAP" <BASE> -- promptpotter` | `bundle.py` 4, `panels.py` 11 (the same at all three tips; fm1 may move `panels.py`'s: recount) |
| a union knob is no lever | `git grep -c '"type" in field and "\$ref" not in' <BASE> -- promptpotter/application/optimizer_manifest.py` | 1 |
| who lays `unbounded` | `git grep -c "transcript_chars" <BASE> -- research promptpotter/assets` | `potter/pipeline.yaml` 2, `promptpotter-self/family.yaml` 2 |
| the tail is current | the last `Step`'s to-key equals `landing_key.json`'s `key` | true |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function, no new leg.** Proof is the probes, each link's printed throwaway, `gate.py --changed` per
   link, and at the tip `scripts/gate.py --against <BASE>` and `scripts/offline_run.py --digests`, at base too.
2. **The holdout is not yours** (`scripts/offline_run.py`, `offline_world.py`, `leg_store.py`, `gatehouse/*`, `gate.py`,
   `tests/journeys/*`, `tests/edges/step_homes/*`). A leg this root owes is named in § Report for the lander.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` lines ride your report. Generated files
   (`*.generated.*`, `landing_key.json`, `behaviour_keys.json`, served values) you regenerate for your gates only.
4. **Entry-point parity:** every entry reaches these defs through `select_optimizer`; no adapter changes.
5. **Data migrates** by one pure tail `Step` (link 1); no reader takes two shapes; no backward-compatibility code.
6. **At the shipped defaults every leg is byte-equal in requests and decisions.** A moved request on a leg that lays
   none of this chain's values is a stop, named. § Keys lists the only moves.

## Symptoms
- The issue says L1 reads "only its parent's transcripts, compacted by fixed caps". Half of that is already a value:
  `knobs.py::TranscriptKnobs` (`transcripts`, `transcript_chars`, `earlier_runs`) on the `l1_generate` and
  `l1_critique` rows, read by `panels.py::{_transcript_plan, _earlier_misses, _r_sample_transcripts}`. The issue,
  the roadmap ("one `l1_layout` value") and lv1's report ("no knob") all predate or miss it.
- **The window is all or nothing.** `earlier_runs: bool`: off is the parent alone, on is every round the line ever
  ran. NPO's "last W" has no value.
- **Raw is not raw.** `transcript_chars: unbounded` shows the run whole, yet the same row's query is cut at
  `TRANSCRIPT_QUERY_CAP`, its gold at `GROUND_TRUTH_CAP`, its reply at `TRANSCRIPT_PREDICTED_CAP`, its grader's
  reason at `JUDGE_REASON_CAP`: four constants no row can state. `promptpotter-self/family.yaml` runs exactly this.
- **Neither can be an L4 lever.** `optimizer_manifest.py::_knob_fields` keeps a knob only where its schema has a
  top-level `type`; `transcripts` and `transcript_chars` are `int | unbounded` unions (ran, on the field types alone:
  `anyOf`, no `type`). lv1's decision 4 is titled "any type".
- **L2 cannot steer either** (stays open here; `w97c`). `members.py::L2Context.steers` is `{temperature, n_variants, layout}` and
  `schemas.py::L1Overrides` holds two fields.
- **The 2×2 as the code stands:** parent × curated is the default; parent × raw is `transcript_chars: unbounded`
  less the four cuts; W × curated is `mutation_memory` (`MEMORY_ROUND_CAP` rounds of edits) beside
  `earlier_runs: true`; **W × raw is the one empty cell.**

## Why not `l1_layout` (asked first, answered no)
A layout is `region → [panel names]` (`records.py::L1Layout`; `layout.py::L1_LAYOUT_REGIONS` is its field list, and
a `Steer` files it). It places a panel or leaves it out; it holds no count and no cut. Window and fidelity as layout
values would need a panel per value (`sample_transcripts_raw`, one per W) or a non-region field on `L1Layout`, which
breaks `L1_LAYOUT_REGIONS` and reshapes the filed `Steer`. Either is a second mechanism beside `TranscriptKnobs`.
The one channel already exists under both: a layer's steer (`optimizer_manifest.py::steered_selection`) and an outer
arm (`resolved_overrides`) each lay `{node: {key: value}}` on the row's config, where a knob, a call setting and
`layout` are siblings. So the value is the row's transcript knobs, and the layout keeps what it has: whether
`sample_transcripts` is placed at all.

## Decided
1. **The typed value is `TranscriptKnobs`, three axes on one row:** `transcripts` (rows), `transcript_rounds`
   (window), `transcript_chars` (fidelity). No fourth knob, no nested model, no panel, no layout field.
2. **Window: `earlier_runs: bool` becomes `transcript_rounds: int ≥ 0 | unbounded`,** stated by the manifest as
   every shipped knob is. `0` is the parent's own run alone (today's `false`); `N` adds, for a row the parent does not
   miss, the newest miss by an arm proposed in the line's newest N rounds; `unbounded` is every round (today's
   `true`). The issue's "last W ancestors" is `transcript_rounds: W`. It counts rounds, the unit `Lineage.rounds`
   already walks; it reads the same arms `_earlier_misses` reads today, a losing candidate's included.
3. **A row is quoted once, by the newest run to miss it** (as today). A window never shows one row under two runs:
   `compose.py::select` files a row's text by `row → panel`, the text l1c's citation is found in, and a second run
   on one row would overwrite the first. A hit is not shown at any window (not built; § Report).
4. **Fidelity: `transcript_chars` is the cut of the whole row.** A number is curated, exactly today's excerpt (the
   run at that number, the four constants on the rest). `unbounded` is raw: the row whole, its query, gold, reply
   and grader's reason uncut and no "BELOW THE CUT" line. One value derived from the knob holds all five cuts and
   every site reads it; no site compares to `UNBOUNDED` on its own. Kept at raw: blank lines collapsed (the fence
   rule, `panels.py::_head_at_line`) and a looping run as head and tail (`_looping`: a loop repeats, it does not
   inform). The knob keeps its name: here a transcript is the panel's whole item for a row, the thing
   `transcripts` counts, so `unbounded` showing that item whole is what the name says.
5. **`failing_samples` is not fidelity's.** It is the index of misses (`MISS_*` caps, mandatory on `l1_generate`);
   a row whose transcript is placed already reads short there (`Item.short`). fm1's clause is untouched.
6. **`l1_critique` moves with it in code and not in value.** It shares the renderer and the knob class, so its row
   gets the same reshape (`transcript_rounds: 0`) and the same step. Its `sample_transcripts` is MANDATORY, outside
   its share, so there the three knobs are its only bound: never declare them levers on that row (§ Split).
7. **Spend is the share's, unchanged.** On `l1_generate` the panel is discretionary under `discretionary_chars`, so
   raw and a wider window trade rows for wholeness inside one share; `compose.py::select` drops whole rows and says
   how many. No new cap, no timeout, no rail; what a run may spend between two Plays stays the bench's
   (`roadmap.md` § Turns), which meters these calls as any other.
8. **A union knob is declarable** (link 3): `_knob_fields` states a knob whose schema is a union of inline typed
   arms as that union. It opens nothing: a row's `optimizer.param_keys` still decides, and no shipped row gains a key
   in this chain.
9. **L2's reach is not this chain's** (§ Split, `w97c`). After this chain the value sits on the channel L2's steer
   already rides, so reach is a roster entry and two reply fields; but it cannot be byte-equal at the defaults
   without a gate, and priced it is a chain of its own.
10. **Never in this chain:** a lever declaration in a shipped manifest; a prompt edit under `resolved_prompts`; a
    change to a default; `discretionary_chars`; a new injection; `L2Context.steers`; the overlap reading.

## Link 1: the window is a count [L T B]
**Owns:** `potter/knobs.py::TranscriptKnobs.earlier_runs` → `transcript_rounds` (and its description);
`dispatch/injections/panels.py::_earlier_misses` (its one reader; `_transcript_plan` and the panel's header only if
a word there says "earlier" of what is now counted); `assets/optimizers/potter/pipeline.yaml` (the `l1_generate`
and `l1_critique` rows: `earlier_runs: false` → `transcript_rounds: 0`); `application/maintenance/steps.py` (the
tail step); docs: `docs/concepts/dispatch-hub.md` (`sample_transcripts`' line), `potter/CLAUDE.md` if it names the
knob. Every other holder by `git grep "earlier_runs"` at your base, each listed in the report.
**The change:** decisions 2 and 3.
**The step (one tail `Step`, pure):** `earlier_runs: false` → `transcript_rounds: 0`, `true` → `unbounded`, in
every stored shape that holds the key: a filed `run_wiring.manifest_laid` and `defaults_drift.manifest` leaf
(`knobs.<row>.earlier_runs`); every stored `optimization.nodes.<row>.config` (a campaign, a draft, an account
dataset's definition, a resolved run's record, a panel's `inner_nodes`); an account's shadow of a manifest whose
row's member is `l1_generate` or `l1_critique` (placed by member as lv1's step places a row, `_ManifestLines`).
Enumerate the kinds from `infrastructure/data_root.py::KINDS` and print the list. A value that is neither bool, or
a row the step cannot place: `StepRefusedError(path, …)`, named. No filed root cycle id, treatment digest or cell
key is recomputed; count the L4 seats bought again as `did` lines (lv1's `_b1b_seats`).
**Probes:** `git grep -c "earlier_runs" -- promptpotter` (less `maintenance/steps.py`) → 0 ·
`git grep -c "transcript_rounds" -- promptpotter/application/optimizers/potter/knobs.py` → 1.
**Throwaway (print, never commit):** on a scripted line of four rounds where the parent misses two rows and three
earlier arms miss three others, `sample_transcripts` at `0`, `1`, `2`, `unbounded`, base beside tip.
**Proof:** `0` is byte-equal to base's `false`, `unbounded` to base's `true`; `1` and `2` show only rows a newest-N
round's arm missed, each once. Every leg's requests and decisions equal under `--against <BASE>`. The step: a second
walk counts nothing; `gate.py --only step-homes` green.
**Stop-if:** a stored `Steer` holds the key (none can at `0ac7a0245`: the roster lacks it); the landing key does
not move, so the step would never run (lv1 met this: report how its stored schema reads the knob, change no type
outside Owns); a leg lays `earlier_runs` (none read at `0ac7a0245`; the step homes are data, the lander's).

## Link 2: `unbounded` shows the row whole [B; P on legs that lay it]
**Owns:** `dispatch/injections/panels.py::{_r_sample_transcripts, _query_excerpt, _answer_read, _judge_verdict,
_trace_excerpt}` and the one def that derives the row's cuts from the knob; `potter/knobs.py::TranscriptKnobs.
transcript_chars` (description); `dispatch/bundle.py` (the four constants stay: they ARE curated; a comment only if
one now misdescribes); `docs/concepts/dispatch-hub.md` (`sample_transcripts`' line, the "upper limit" table if it
lists a cut this moves); `research/datasets/promptpotter-self/family.yaml` (a comment, only if one says the query
is cut).
**The change:** decision 4. `_answer_read` and `truncate` callers outside `sample_transcripts` (`_miss_outcome`,
`diagnostics`) keep their own caps: pass the cut, never a flag.
**Probes:** `git grep -c "== UNBOUNDED" -- promptpotter/application/optimizers/potter/dispatch/injections/panels.py`
→ at most the count at base (2 at `0ac7a0245`) · the four constants each read at one def.
**Throwaway:** one row with a 3,000-char query naming its gold below the cut, a 200-char gold, a 150-char reply
tail and a 400-char grader reason, rendered at `2200` and at `unbounded`, base beside tip; then a looping run.
**Proof:** at a number, byte-equal to base. At `unbounded`: every text whole, no cut mark, no "BELOW THE CUT" line;
the looping run still head and tail. A citation of a line past the old cut is found (`compose.py::select`'s row
text is the whole row).
**Price (state it in the report, recounted on what you render):** measured on two filed runs' `llm_call` records at
the defaults. `justlogic.d234`, four rounds: an `l1_generate` prompt of 26,401 to 30,077 chars billed 6,487 to
7,249 input tokens (26,401 chars → 6,525 tokens, 4.05 chars a token); `sample_transcripts` took 5,453 to 8,136 of
them for 2 to 3 rows; 4 of 11 shown queries and 5 of 11 runs were cut; round 4 already dropped one transcript at
the 11,000 share. `swiss-invoices-v2`, five rounds: 16,724 to 20,855 chars, 4,833 to 5,913 tokens; the panel 1,604
to 4,254 chars; no query cut, 2 of 15 runs cut. **A whole missed row's length is unknown: it was not read.** The
one reading at hand is over every solver call, hits included, not the misses the panel shows: on justlogic 822
input and 442 output tokens at the median, 1,137 and 1,614 at the most, against about 2,500 chars a curated row.
What is known is the mechanism: the panel is discretionary on `l1_generate`, so at the shipped share raw shows
fewer rows, never a longer prompt, and the price of raw is whatever share a row sets beside it. Print each
rendered row's whole and cut length in the throwaway, and say unknown for any dataset you cannot read.
**Stop-if:** a decision moves on any leg; a request moves on a leg that does not lay `unbounded`.

## Link 3: a union knob can be declared a lever [none expected]
**Owns:** `application/optimizer_manifest.py::_knob_fields` (and its docstring), read by `ManifestSelection.
lever_schemas` and `_refuse_undeclarable_levers`; `dispatch/l1_wire_schema.py::_stated` only if a union needs its
start said per arm; `docs/concepts/l4.md` § The measurand's lever line only if it says "a type of its own".
**The change:** decision 8. A `$ref` knob stays undeclarable (a nested model is no lever).
**Throwaway:** lv1 link 1's print on `promptpotter-self/smoke`, base beside tip; then on a scratch shadow declaring
`l1_generate: [output_schema_field_names, transcript_rounds, transcript_chars]`: `param_offers`, L1's wire, and
`own(...)` with `inner_campaign_id` for no arm, an arm at the seat's value, `transcript_rounds: 2`,
`transcript_chars: unbounded`, and `transcript_rounds: -1`.
**Proof:** shipped manifest: `pipeline()`, the wire, every seat's `cell_key` and `Treatment`, every leg and every
digest equal to link 2's tip. Scratch: every `cell_key` and `Treatment` equal to the tip without it; the wire gains
the two keys, each its union with "Starts at …"; the seat's value is `own {}`; the two other arms are two campaign
ids; `-1` is refused by row and key.
**Stop-if:** `domain/optimizer_template.py::wire_closed` or the parse twin cannot carry a union with a `const` arm;
any built-in's behaviour key moves by this link alone (print which, then go on: nothing is kept yet, and the print
says whether an engine edit of this kind can land after a freeze).

## Keys and expected moves
L: the landing key and its step · T: treatment digests · P: requests · B: behaviour keys · SC: `SERVED_CONTRACT`.

| Link | L | T | P | B | SC |
|---|---|---|---|---|---|
| 1 | the step (a stated knob is renamed and retyped) | potter (a stated knob leaves and one enters the hashed dump) | none | potter | the knob's row in the served schema and `data-root.generated.json` |
| 2 | none | none | none found: the L4 outer is the one shipped config laying `unbounded` (both rows; the critique's panel is mandatory), and its filed requests on the two smoke step homes hold no cut mark (ran: 14 outer `l1_generate` and `l1_critique` calls, 0 query cuts, 0 run cuts, no gold, reply or grader line, its rows being verifier-graded). Older code, the smoke panel only: print it per L4 leg at your tip | potter | none |
| 3 | none | none | none | none expected; print | none |

**Expected, never a stop:** potter's treatment digest and every potter seat name by value (link 1);
`behaviour_keys.json` for potter. **Not expected, so named to the lead before you go on:** an L4 leg whose outer
request moves under link 2 (the outer's own defaults, just ahead of its seats).
**Every potter L4 seat is bought again once at this landing**, which is why it lands before the kept seats or not
at all. Another optimizer's key moving under link 1 or 2 is a stop; under link 3 it is printed (its stop-if).

## Shared (landed under you; edit only what is named)
- fm1: `panels.py::{_miss_row, _miss_outcome}` and one prompt clause. You edit neither; `_answer_read` is shared by
  its `_miss_outcome` and your link 2: pass the cut in, keep its call byte-equal.
- e2b: `potter/knobs.py` (`ElectionKnobs`, the crown texts, `LadderRung`), `panels.py::_r_measurand`, the `pobb` and
  `paired_election` rows, `members.py`'s selectors, `maintenance/steps.py`'s tail before yours. You edit
  `TranscriptKnobs`, two rows' one line each, and the tail after theirs.
- lv1b: `optimizer_manifest.py::{manifest_values, manifest_laid, treatment}`, `knobs.py` line 1, `Omittable`'s
  docstring. You edit `_knob_fields` alone there.
- l1c: `validators.py`, `behavior_checks.py`, one `answer_format` clause. None is yours.
- lv1 link 3 (the first climb's lever lines in `pipeline.yaml`): not yours; if it has landed, your rows are other
  rows.

## Split to later chains (each named; none is this chain's)
- **`w97b`, values only, AFTER the freeze, on the lead's word.** WAITS-ON `w97` and the freeze. Files:
  `assets/optimizers/potter/pipeline.yaml` (`l1_generate.optimizer.param_keys` gains `transcript_rounds` and
  `transcript_chars`), `docs/concepts/l4.md`. Re-keys no seat (lv1 decision 3). Moves the L4 outer's L1 wire, once.
  Never `l1_critique`'s row and never `discretionary_chars`: those are spend levers under lv1's decision 9. The NPO
  start (#95) is a preset of these values. It closes `code-debt-cleanup.md`'s "Structure with no lever" clause on
  #97; this chain does not.
- **`w97c`: L2 steers the window and the fidelity within a run** (roadmap item 9's first ring). WAITS-ON `w97`.
  Before the freeze if the first climb's inner runs are to use it, else it is a re-buy of every optimizer's seats.
  Read, not built, and priced on three findings: (a) **B, all five built-ins:** the steer roster is
  `optimizer_contract.py::LlmNode.steers`, an engine binding every built-in's un-run code reads (lv1b's two
  docstring edits there moved all five keys), and a roster that reads the selection edits it; a static roster
  instead makes every setup screen say L2 may move a key it is never offered (`ManifestSelection.steered_axes` →
  `node_config_schema`'s `movable_by`). (b) **L, a step:** a gate knob is a stored knob schema and `L1Overrides`
  sits in a filed reply kind (`schemas.py::L2ContextReply`), so the landing key moves. (c) **A prompt edit:**
  `l2_context/1` says "l1_overrides — rare; temperature / n_variants only", so an offered key contradicts its
  prompt until that clause moves, which is a change to what shipped L2 does and is named to the operator first.
  Shape to plan from: the repo's capability idiom (`rebase_capability` withdraws a directive and a reply field),
  off by default so L2's requests stay byte-equal. Files: `potter/{knobs, members}.py`, `dispatch/schemas.py`,
  `dispatch/injections/layer_state.py::_r_l1_overrides`, `optimizer_contract.py`, `optimizer_manifest.py::
  _steered_axes`, `pipeline.yaml`'s `l2_context/1`, `maintenance/steps.py`.
- **`ov1`: a candidate's overlap with gold answers is a served reading, for every optimizer.** Its own root and its
  own chain, WAITS-ON nothing here. It is engine and surface work (five entry points, the served contract), no
  potter file: a fold of what is already filed (each individual's prompt text, the split's train and held-out gold),
  read on demand, so it should enter no key; **not verified**, and if it must run inside the loop it re-keys every
  optimizer and belongs before the freeze too. Pieces that exist: `panels.py::{word_tokens, holds_run}` (potter's
  own; they move to where every optimizer reads them), the roadmap's "leakage lint" (§ L4 closure item 6).
  **Owed before the paid comparison, not before this landing:** at the defaults this chain shows no more gold than
  today (the 60-char gold line, the demo pool's gold, the "BELOW THE CUT" line all predate it).
- **The priced curated/raw comparison** (#97's "done when"): a campaign pair at one share, after `ov1`, on the
  operator's word; it reports the delta and each arm's overlap. Never run before optimizing is asked for.

## Lander's checks
`gate.py --against <BASE>`: the moves of § Keys and no other; on L4 legs read each outer request's diff under link
2. Regenerate `landing_key.json`, `behaviour_keys.json`, the served contract. Holdouts owed (name them, add none
here): a potter leg laying `transcript_rounds: 2` and `transcript_chars: unbounded` on `l1_generate` (#97's "it runs
offline").

## For the lead
1. **Which window the climb wants, before dispatch.** Planned (recommended: it is today's reader with a count, so
   the defaults and both old values are byte-equal): rounds back, losing arms included, only rows the parent does
   not miss, one run a row. The issue says "last W ancestors". Two other readers were left out and each is new
   member code, so a re-buy if wanted after the freeze: an ancestor's run on a row the parent also misses (needs
   `compose.py::select`'s row text keyed by run, l1c's citation with it), and a hit's run at any window.
2. **Before or after the freeze** (top of this brief): links 1 and 2 before, for the price named there; link 3
   rides. If answer 1 is "not this reader", wait.
3. **L2's reach is out** (recommended; `w97c`): it re-keys all five built-ins, owes a step and a prompt edit.
   Before the freeze as its own chain only if the first climb's inner runs must steer evidence within a run.
4. Not verified, in one place: nothing here ran in a worktree; a whole missed row's length; which legs fire L2;
   link 2 on an L4 leg at the tip (read on two older smoke ledgers only); the kept panel's seat count and price;
   whether link 3 or `ov1` moves any key; fm1's landed string (unbuilt); every stored holder of `earlier_runs`
   outside the repo (the live box's campaigns and shadows).

## Report
Symptoms closed, each with its probe before → after. The throwaway prints, verbatim. Every holder of
`earlier_runs` found at base, by file. The step's `did` lines and seat count. Per leg: requests and decisions equal,
or the diff. The price paragraph, recounted. Roadmap lines for the lander: § L4 closure item 9's first ring ("one
`l1_layout` value" → the row's transcript knobs, `knobs.py::TranscriptKnobs`; "L2 writes it" is `w97c`'s).
`code-debt-cleanup.md`'s "Structure with no lever" line stays as it is until `w97b`. CHANGELOG, a user's view:
"Potter's `earlier_runs` is now `transcript_rounds`, a count of rounds; `transcript_chars: unbounded` shows a
failing row whole." **To file, each under the lever root:** `w97b`; `w97c`; `ov1`; the two readers of § For the
lead item 1, if the lead left them out. Every stop taken, with its def.

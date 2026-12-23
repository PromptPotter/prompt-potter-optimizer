# w97: links 1 and 2 are done, link 3 is stopped

BASE `b2bb0de6d`. `origin/main` last commit: Fri Dec 18 12:00:05 2026 +0100. Tip: `arc/w97` `ddcf5af83`.

| Link | Commit | `promptpotter/` | Test code |
|---|---|---|---|
| 1. `earlier_runs` becomes `transcript_rounds`, one tail step | `508c2d5a9` | +134 / -15 | 0 |
| 2. `transcript_chars: unbounded` shows the row whole | `ddcf5af83` | +35 / -17 | 0 |
| 3. a union knob is a lever | not built | | |

**Link 3 stopped at `domain/pipeline_parsing.py::parse_pipeline_response`**, outside Owns. Decision 8 holds that `optimizer_manifest.py::_knob_fields` is enough. In a scratch tree the edited `_knob_fields` served both unions and `wire_closed` carried them. The outer's own parse then refused the pipeline: an `optimizer.param_schemas` entry must state one `type`. With that relaxed, a second check there refused too ("name no type"). Landing `_knob_fields` alone would let a manifest load and its outer fail, so nothing of link 3 is in the tree. **`w97b` is blocked on this.**

**LEAN:** `test_lines` 17530 and `test_facts` 239, both unchanged. `package_lines` 114854 → 114973 (link 1, the step) → 114991 (link 2, `_RowCuts`). The chain grows the package by 137 lines; 111 are the step. No fact added, none deleted.

**Gate:** `gate.py --against b2bb0de6d` at the tip, py and web: 33 checks, 1 red, `test_a_waiting_send_names_holds_that_were_open`, the expected one. Link 1 alone, `--changed`: 23 checks, red only on `offline-run`, which had rewritten `behaviour_keys.json`; that file is in the link's commit, and the check was not re-run on that commit.

**equals-main:** every leg UNMOVED in requests and decisions at both links, L4 legs included. No L4 outer request moved under link 2.

**Moved, all expected:**

| | Base | Link 1 | Tip |
|---|---|---|---|
| potter behaviour key | `6e026937c0dbfe40` | `3b063577e497ee66` | `da08cee2ae7d58d2` |
| potter treatment | `325ee5247153e9df` | `67dddc67e1cefff7` | `6a75415c89ecbd13` |
| landing key | `2a71371244721ad2` | `18213f120efdd312` | same |

Potter's seat names follow its treatment. The estimator and the other four optimizers' keys and treatments are unmoved. Wipes: none.

**Owed by the lander:** a holdout, a potter leg laying `transcript_rounds: 2` and `transcript_chars: unbounded` on `l1_generate`. No leg runs either value today.

# Appendices

## Symptoms closed
| Probe | Base | Tip |
|---|---|---|
| `git grep earlier_runs -- promptpotter`, less `maintenance/steps.py` | 5 lines | 0 |
| `git grep -c transcript_rounds -- …/potter/knobs.py` | 0 | 1 |
| Cut marks in a missed row at `unbounded` | `[…truncated]`, `BELOW THE CUT`, `…` | none |
| At `unbounded`, a citation of query line 40 (past the old query cut), through `compose.py::select` and `l1_evidence_grounding` | `citation_not_in_panel` | found |
| The same citation at 2200 | `citation_not_in_panel` | same |

## Rows closed
None whole. "Structure with no lever" stays as it is until `w97b`.

## Guards at base
fm1, e2b and l1c absent (struck by the stub). lv1b present. `earlier_runs`: `panels.py` 2, `knobs.py` 1, potter `pipeline.yaml` 2, `data-root.generated.json` 4. Caps: `bundle.py` 4, `panels.py` 11. Union-knob guard 1. `transcript_chars`: potter `pipeline.yaml` 2, `family.yaml` 2. Tail key equals the landing key.

## Every holder of `earlier_runs` at base
- `potter/knobs.py`, `dispatch/injections/panels.py`, `assets/optimizers/potter/pipeline.yaml` (two rows), `docs/specs/data-root.generated.json`.
- Seven step-home ledgers, 14 lines, each holding both rows' leaves as `false`. Left as they are; `step-homes` is green:
  `179664342033453f`, `2a9d18bc048cc5b8`, `3249cfc19458a92d`, `b0e83590be3fab42`, `b8f6f8fa3949f47b` (two cycles), `fe2f576b680ec132`.
- Not read: the live box's campaigns and shadows.

## The step
Its throwaway home, verbatim (throwaway home first, then the shadow, renamed-row and refusal cases):

```
step 2a713712 → 18213f12 (w97: how far back a node reads the line's runs is a count of rounds): 2 authored file(s) whose transcript window is a count, 2 command line(s) whose transcript window is a count, 2 document(s) whose transcript window is a count, 1 resolved_run line(s) carried, 1 run_wiring line(s) carried
step 2a713712 → 18213f12 (w97: how far back a node reads the line's runs is a count of rounds): nothing to translate
-- projects/default/campaigns/x__1/cycles/cycle_1/.runtime/cycle_events.jsonl 
{"record_type":"run_wiring","manifest_laid":{"knobs.l1_generate.transcript_rounds":"unbounded","knobs.l1_critique.transcript_rounds":0},"defaults_drift":{"manifest":[{"path":"knobs.l1_generate.transcript_rounds","filed":0,"now":"unbounded"},{"path":"knobs.l1_critique.transcript_rounds","filed":null,"now":0}],"bench":[],"parts":[]}}
{"record_type":"resolved_run","read":{"laid":{"stamps":{"optimization.nodes.l1_generate.config.transcript_rounds":"campaign"}}},"experiment":{"inner_panel":{"inner_nodes":{"potter":{"l1_generate":{"config":{"transcript_rounds":"unbounded"}}}}}}}

-- projects/default/campaigns/x__1/campaign.json 
{
  "optimization": {
    "nodes": {
      "l1_generate": {
        "config": {
          "transcript_rounds": "unbounded"
        }
      }
    }
  }
}
-- projects/default/drafts/d/draft.json 
{
  "config": {
    "optimization": {
      "nodes": {
        "l1_generate": {
          "config": {
            "transcript_rounds": "unbounded"
          }
        }
      }
    }
  }
}
-- projects/default/.workspace/commands.jsonl 
{"record_type":"command","command_id":"a","payload":{"campaign_config":{"optimization":{"nodes":{"l1_generate":{"config":{"transcript_rounds":"unbounded"}}}}}}}
{"record_type":"command","command_id":"b","payload":{"overlay":{"l1_critique":{"transcript_rounds":0}}}}
{"record_type": "command", "command_id": "c", "payload": {"row": {"earlier_runs": true}}}

-- projects/default/datasets/j/dataset.yaml 
# keep me
campaign:
  optimization:
    nodes:
      l1_generate: {config: {transcript_rounds: unbounded}} # c

-- projects/default/measurements/configs/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.json 
{"optimization": {"nodes": {"l1_generate": {"config": {"earlier_runs": true}}}}}
shadow == shipped tip: True
== crlf shadow ["step 2a713712 → 18213f12 (w97: how far back a node reads the line's runs is a count of rounds): 1 authored file(s) whose transcript window is a count", "step 2a713712 → 18213f12 (w97: how far back a node reads the line's runs is a count of rounds): nothing to translate"] 
== renamed row ["step 2a713712 → 18213f12 (w97: how far back a node reads the line's runs is a count of rounds): 1 authored file(s) whose transcript window is a count, 1 document(s) whose transcript window is a count", "step 2a713712 → 18213f12 (w97: how far back a node reads the line's runs is a count of rounds): nothing to translate"] {'optimizers/mine/pipeline.yaml': 'nodes:\n  gen:\n    member: l1_generate\n    config:\n      transcript_rounds: unbounded\n', 'projects/default/campaigns/x__1/campaign.json': '{\n  "nodes": {\n    "gen": {\n      "config": {\n        "transcript_rounds": "unbounded"\n      }\n    }\n  }\n}'}
== unknown row ['REFUSED /projects/default/campaigns/x__1/campaign.json: its `gen` row states `earlier_runs`, and no manifest here says what reads it'] {}
== non-bool ['REFUSED /projects/default/campaigns/x__1/campaign.json: `earlier_runs: 3` is neither true nor false'] {}
== quoted key ['REFUSED /optimizers/mine/pipeline.yaml: its `earlier_runs` is spelled as no `earlier_runs: true` or `false`: edit it'] {}
```

- No L4 seat was in that home, so no seat-count `did` line was printed. The count goes through `_b1b_seats` over the project ledgers whose `run_wiring` moved, by outer run, so read it as a floor.
- A row whose member is not `l1_generate` or `l1_critique` and that states `earlier_runs` refuses the landing, named. A plugin's own knob of that name refuses too.
- A shadow whose `main:` names `l1_generate.earlier_runs` is not translated: its load refuses by name.
- Not walked: archive configs (shown untouched above) and materialized panel files.

KINDS, as `infrastructure/data_root.py::KINDS` lists them:

```
atomic write, subject stamp, stamp epoch, sign-in providers, blocklist, blocklist audit, grants, grants 
audit, api tokens, bulletins, session, app visits, operator notices, install block pack, environment, free 
tier, optimizer manifest, check-in manifest, model catalogue, model rates, model capabilities, route 
ceilings, dataset fetch cache, fold checkpoint, box log, landed schema, landing proof, admission lock, deploy 
lock, producer lock, machine claim, machine slot, account opening lock, readout pointer, user, consent trail, 
grant, api keys, charges, bank, upload, dataset definition, dataset framing, dataset origin, dataset file, 
task context, task context claim, bank labels, account block pack, campaign manifest, cycle manifest, cycle 
dashboard, cycle export, cycle optimized surface, cycle readout, cycle rounds, cycle ledger, cycle job log, 
draft manifest, draft dashboard, draft export, draft optimized surface, draft readout, draft rounds, draft 
ledger, draft job log, draft, draft claim, workspace ledger, command log, group, ruler, materialized panel, 
materialized dataset, bank cuts, archive index, archive config, archive cells, archive cold, archive locks, 
archive sample_fold, optimizer_reuse, evaluator_reuse
```

## Throwaway, link 1: the window
Four rounds; the parent misses #1 and #2, and arms a1, a2, a3 miss #3, #4, #5. Base:

```
##### earlier_runs=False
SAMPLE TRANSCRIPTS (2 samples the parent still misses — each trace is the LAST run to miss that row, so read it as a live failure mode rather than this round's score. Quote the broken reasoning step, not just the label):
[#002] QUERY:
question 2
REASONING:
run on 2
GROUND TRUTH: gold2
REPLY ENDS: answer 2 by parent
[#001] QUERY:
question 1
REASONING:
run on 1
GROUND TRUTH: gold1
REPLY ENDS: answer 1 by parent
##### earlier_runs=True
SAMPLE TRANSCRIPTS (2 samples the parent still misses, and 3 read samples an earlier candidate missed — each trace is the LAST run to miss that row, so read it as a live failure mode rather than this round's score. Quote the broken reasoning step, not just the label):
[#005] QUERY:
question 5
AN EARLIER CANDIDATE'S RUN — a3's, not the parent's.
REASONING:
run on 5
GROUND TRUTH: gold5
REPLY ENDS: answer 5 by a3
[#004] QUERY:
question 4
AN EARLIER CANDIDATE'S RUN — a2's, not the parent's.
REASONING:
run on 4
GROUND TRUTH: gold4
REPLY ENDS: answer 4 by a2
[#003] QUERY:
question 3
AN EARLIER CANDIDATE'S RUN — a1's, not the parent's.
REASONING:
run on 3
GROUND TRUTH: gold3
REPLY ENDS: answer 3 by a1
[#001] QUERY:
question 1
REASONING:
run on 1
GROUND TRUTH: gold1
REPLY ENDS: answer 1 by parent
[#002] QUERY:
question 2
REASONING:
run on 2
GROUND TRUTH: gold2
REPLY ENDS: answer 2 by parent
```

Tip:

```
##### transcript_rounds=0
SAMPLE TRANSCRIPTS (2 samples the parent still misses — each trace is the LAST run to miss that row, so read it as a live failure mode rather than this round's score. Quote the broken reasoning step, not just the label):
[#002] QUERY:
question 2
REASONING:
run on 2
GROUND TRUTH: gold2
REPLY ENDS: answer 2 by parent
[#001] QUERY:
question 1
REASONING:
run on 1
GROUND TRUTH: gold1
REPLY ENDS: answer 1 by parent
##### transcript_rounds=1
SAMPLE TRANSCRIPTS (2 samples the parent still misses, and 1 read samples an earlier candidate missed — each trace is the LAST run to miss that row, so read it as a live failure mode rather than this round's score. Quote the broken reasoning step, not just the label):
[#001] QUERY:
question 1
REASONING:
run on 1
GROUND TRUTH: gold1
REPLY ENDS: answer 1 by parent
[#002] QUERY:
question 2
REASONING:
run on 2
GROUND TRUTH: gold2
REPLY ENDS: answer 2 by parent
[#005] QUERY:
question 5
AN EARLIER CANDIDATE'S RUN — a3's, not the parent's.
REASONING:
run on 5
GROUND TRUTH: gold5
REPLY ENDS: answer 5 by a3
##### transcript_rounds=2
SAMPLE TRANSCRIPTS (2 samples the parent still misses, and 2 read samples an earlier candidate missed — each trace is the LAST run to miss that row, so read it as a live failure mode rather than this round's score. Quote the broken reasoning step, not just the label):
[#004] QUERY:
question 4
AN EARLIER CANDIDATE'S RUN — a2's, not the parent's.
REASONING:
run on 4
GROUND TRUTH: gold4
REPLY ENDS: answer 4 by a2
[#001] QUERY:
question 1
REASONING:
run on 1
GROUND TRUTH: gold1
REPLY ENDS: answer 1 by parent
[#002] QUERY:
question 2
REASONING:
run on 2
GROUND TRUTH: gold2
REPLY ENDS: answer 2 by parent
[#005] QUERY:
question 5
AN EARLIER CANDIDATE'S RUN — a3's, not the parent's.
REASONING:
run on 5
GROUND TRUTH: gold5
REPLY ENDS: answer 5 by a3
##### transcript_rounds=unbounded
SAMPLE TRANSCRIPTS (2 samples the parent still misses, and 3 read samples an earlier candidate missed — each trace is the LAST run to miss that row, so read it as a live failure mode rather than this round's score. Quote the broken reasoning step, not just the label):
[#005] QUERY:
question 5
AN EARLIER CANDIDATE'S RUN — a3's, not the parent's.
REASONING:
run on 5
GROUND TRUTH: gold5
REPLY ENDS: answer 5 by a3
[#004] QUERY:
question 4
AN EARLIER CANDIDATE'S RUN — a2's, not the parent's.
REASONING:
run on 4
GROUND TRUTH: gold4
REPLY ENDS: answer 4 by a2
[#003] QUERY:
question 3
AN EARLIER CANDIDATE'S RUN — a1's, not the parent's.
REASONING:
run on 3
GROUND TRUTH: gold3
REPLY ENDS: answer 3 by a1
[#001] QUERY:
question 1
REASONING:
run on 1
GROUND TRUTH: gold1
REPLY ENDS: answer 1 by parent
[#002] QUERY:
question 2
REASONING:
run on 2
GROUND TRUTH: gold2
REPLY ENDS: answer 2 by parent
```

`0` prints what base `false` prints, and `unbounded` what base `true` prints.

## Throwaway, link 2: the fidelity
Base:

```
##### row @ 2200: 4236 chars; query 3398 run 6836
   marks: {'[…truncated]': 1, '[…middle elided]': 1, 'BELOW THE CUT': 1, '…': 5} | holds: ['Q-TAIL', 'ENDGOLD', 'ENDREASON', 'last step']
##### row @ unbounded: 8863 chars; query 3398 run 6836
   marks: {'[…truncated]': 1, 'BELOW THE CUT': 1, '…': 4} | holds: ['Q-TAIL', 'ENDGOLD', 'ENDREASON', 'step 60:', 'last step', '\n\n']
##### looping @ 2200: 2674 chars; query 3398 run 12000
   marks: {'[…truncated]': 1, '[…middle elided]': 1, 'BELOW THE CUT': 1, '[looping': 1, '…': 5} | holds: ['Q-TAIL', 'ENDGOLD', 'ENDREASON']
##### looping @ unbounded: 2674 chars; query 3398 run 12000
   marks: {'[…truncated]': 1, '[…middle elided]': 1, 'BELOW THE CUT': 1, '[looping': 1, '…': 5} | holds: ['Q-TAIL', 'ENDGOLD', 'ENDREASON']
```

Tip:

```
##### row @ 2200: 4236 chars; query 3398 run 6836
   marks: {'[…truncated]': 1, '[…middle elided]': 1, 'BELOW THE CUT': 1, '…': 5} | holds: ['Q-TAIL', 'ENDGOLD', 'ENDREASON', 'last step']
##### row @ unbounded: 11658 chars; query 3398 run 6836
   marks: {} | holds: ['Q-TAIL', 'ENDGOLD', 'REPLYHEAD', 'ENDREASON', 'step 60:', 'last step']
##### looping @ 2200: 2674 chars; query 3398 run 12000
   marks: {'[…truncated]': 1, '[…middle elided]': 1, 'BELOW THE CUT': 1, '[looping': 1, '…': 5} | holds: ['Q-TAIL', 'ENDGOLD', 'ENDREASON']
##### looping @ unbounded: 5470 chars; query 3398 run 12000
   marks: {'[…middle elided]': 1, '[looping': 1, '…': 1} | holds: ['Q-TAIL', 'ENDGOLD', 'REPLYHEAD', 'ENDREASON']
```

At 2200 both rows are byte-identical to base. A looping run stays head and tail at `unbounded`.

## The price, recounted
- At the shipped defaults: no request moves, so no request's price moves. The cost is the re-key: potter's banked origins and every potter L4 seat are bought again, once for the chain if both links land together. The count and price of the kept panel's seats: unknown, not read here.
- At `unbounded`, one scripted missed row (query 3398 characters, run 6836) goes from 8863 to 11658 characters, against 4236 at 2200. Whole, it is longer than the 11000-character `discretionary_chars` the throwaway used.
- On `l1_generate` the share bounds it: wholeness is traded for rows, and `select` says how many it dropped. On `l1_critique` the panel is mandatory, so there the three knobs are its only bound.
- Any real dataset's missed-row length: unknown, none was read.

## Decided in-run
- `panels.py::_limit` turns a count or `unbounded` into a slice end; `transcripts` and `transcript_rounds` both read it.
- `_RowCuts.of` is the one reading of `transcript_chars`; it holds all five cuts.
- At `unbounded` the run's blank lines now collapse, as they do at a number; base returned the run untouched. A gold answer or a judge's reason of several paragraphs keeps its blank lines.
- `wip/w97` holds the working history and the tip's exact tree; `arc/w97` is the two clean commits.
- Shared defs touched: `knobs.py::TranscriptKnobs`; `panels.py::{_query_excerpt, _trace_excerpt, _judge_verdict, _r_sample_transcripts, _earlier_misses}`; the two potter rows; the tail of `steps.py`. `optimizer_manifest.py`: untouched.

## Lines for the lander
- **Roadmap, § L4 closure item 9, first ring:** "one `l1_layout` value" becomes the row's transcript knobs, `knobs.py::TranscriptKnobs`. "L2 writes it" is `w97c`'s.
- **CHANGELOG:** Potter's `earlier_runs` is now `transcript_rounds`, a count of rounds; `transcript_chars: unbounded` shows a failing row whole.

## Rows to file, each under the lever root
- **A union knob cannot be a lever (w97 link 3):** `optimizer_manifest.py::_knob_fields` drops a knob whose schema is a union, and `domain/pipeline_parsing.py::parse_pipeline_response` refuses one twice: a `param_schemas` entry with no single `type`, and a key with no named type. `domain/pipeline_schema.py::ParamFacts.json_type` holds one type, which `param_row` and `bench/children.py` read to check a mutation. Root: a parameter's type is one word where a knob's is a set. Owns: those four files. Later refusals past the second were not reached.
- **`w97b`, blocked on the row above:** `l1_generate`'s `optimizer.param_keys` gains `transcript_rounds` and `transcript_chars`; never `l1_critique`'s row, never `discretionary_chars`. Also after the freeze, on the lead's word.
- **`w97c`:** L2 steers the window and the fidelity within a run. Re-keys all five built-ins, owes a step and a clause of `l2_context/1`.
- **`ov1`:** a candidate's overlap with gold answers is a served reading, for every optimizer. Owed before the paid comparison of curated and raw.
- **Two window readers left out:** an ancestor's run on a row the parent also misses (needs `compose.py::select`'s row text keyed by run), and a hit's run at any window.

## Symptoms
- `domain/pipeline_parsing.py:398` and `:515`: one `type` per parameter, so a union refuses. Suspected root: `ParamFacts.json_type`.

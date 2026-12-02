# x13-doors: a cut reply is no reply; a campaign answers with its live leaf; a drift guard compares what the origin read

BASE: `origin/release/next` at its tip when you start (it carries x13-health, `830bb462c`). SPEC: this brief, whose
link sections are the planner's traced design (reads taken at `b6d565c9e`, one landing before H: re-run every census
at BASE, since line numbers moved), plus `common.md`.

One chain, three independent links, one decision per link: CUT, LEAF, DRIFT. They share no file. Build them in any
order, and commit each on its own.

## Why
A live-streamed operator session on v0.9.x showed three doors that answer wrong:
1. **CUT.** An optimizer call returned its full `max_tokens` with `finish_reason: length` and its JSON never closed.
   `json_parse.py::try_parse_json` repaired it, the fields it lacked defaulted, `schema_repair_errors` stayed
   empty, and the call was acted on: the decision field read empty, and the line forked on it. The clean re-ask rung
   that `_climb_retry_ladder` keeps for `length` was never reached, because it runs only after a validation failure.
2. **LEAF.** On a forked campaign:
   - the page stayed on the retired cycle, showing it stopped with a Play button while the fork ran on;
   - `dashboard`, `set-limits` and `resume`, each given `--campaign X`, refused `ambiguous_id` ("campaign ... has N
     cycles; name one").

   The operator had to name the live cycle by hand at three doors.
3. **DRIFT.** A model-catalogue refresh refused `resume` on a finished campaign (`ConfigDriftError`), though the
   model has no reasoning floor. The message printed two equal origin hashes as a move.

## Link 1, CUT: a reply cut at its ceiling is not a reply
- **Scope**: CUT touches only the order of validation against repair in
  `infrastructure/llm/openai_compat.py::_one_attempt`. Nothing else in that file changes.
- **Fact**: the model stopped at `max_tokens`, so the JSON it sent is a prefix.
- **Owner**: `openai_compat.py::_one_attempt`, which holds `finish_reason` and the content before
  `parse_response_content` repairs it.
- **Holders to read, not to change** (census: `git grep -nE 'finish_reason == "length"|first_finish_reason|parse_response_content|try_parse_json'`):
  - `domain/failures.py`, `infrastructure/llm/json_parse.py`, `bench/llm_call.py`;
  - `domain/results_health.py`, `connectors/harbor.py`.

  A holder that needs a change is reported, per the cut rule.
- **Change**: when a schema is asked, `length` is a validation failure before any repair, so the existing clean
  re-ask rung runs. `try_parse_json`'s repair stays for fences and commas. No new flag, no cap change.
- **Fact test, red at BASE**: a `FakeLLM` reply `{"plan": "abc` with `finish_reason: length`, on a model whose other
  fields default, goes to the clean re-ask. Today it returns parsed with `schema_repair_errors == []`.
- `+8 / -2` [est]. No wipe. Potter's behaviour key moves only if an offline leg truncates; name it if it does.

## Link 2, LEAF: a campaign's live leaf is one served verdict
- **Fact**: which cycle a campaign's line stands on now.
- **Owner**: the line's verdict, `application/hierarchy_subtree.py::_place_lines`. **[U]: its body is unread; read it
  first.** Today `application/cycle_addressing.py::resolve_cycle_id` refuses any campaign with more than one cycle,
  and it is the one def behind all three verbs.
- **Owns** (census: `git grep -nE "live_cycle|superseded_by|resolve_cycle_id|_supersede_line"`):
  - Python: `bench/line.py`, `hierarchy_listing.py` (the live-leaf lines only: `_bench_row` is `x13-form`'s),
    `dispatcher.py`, `head_to_head.py`, `cycle_state.py`, `cycle_addressing.py`, `spawn.py`, `store/read_model.py`,
    `cli/commands/measure.py`, `domain/bench.py`, `campaign_store.py`.
  - webapp: `lib/state/workspace.tsx` (`WorkspaceProvider`), `lib/state/compare-selection.ts`, `address.ts`,
    `ForestRows.tsx`, `ComparePane.tsx`.
  - Two ledger rows are yours to close:
    - § 12 "A viewed campaign is pinned to a concrete cycle, so a fork strands the page";
    - § 11 "a cycle's retirement is decided by two rules".
- **Change**:
  - The line's verdict serves `live_leaf` per campaign.
  - `resolve_cycle_id(hint=None)` answers with it at all five entry points: `--campaign X` alone works, and an
    explicit cycle still names a retired one.
  - `WorkspaceProvider` holds "this campaign's line", and holds a concrete cycle only when the operator pinned one.
  - `read_model.py::_supersede_line`'s second walk goes, and so does `CycleIndex.superseded_by` as a retirement rule.
- **If your census reaches them**: `lib/hooks/useOriginEvidence.ts` and `useCompareWithOrigin.ts` pass the viewed
  path to the cycle-scoped `armAt`, so a candidate inherited from below a fork's cut is looked up under the fork.
  `ArmReading.arm` already serves where an arm was walked; read that. If you don't reach them, report the row.
- **Fact test, red at BASE**, on a campaign forked twice. Today the first two refuse `ambiguous_id`.
  - `dashboard --campaign X` serves the live leaf.
  - `resume --campaign X` resumes it.
  - A page opened on the retired cycle follows to the live leaf.
- `+30 / -45` [est] package; webapp [U]. No wipe. Parity across all five entry points is part of done.

## Link 3, DRIFT: a drift guard compares what the origin laid
- **Fact**: which capability leaves the origin's resolution read (the floor it laid).
- **Owner**: `application/initialization/mint.py::_capabilities_moved`. It runs `moved_leaves(recorded, running)`
  over the whole menu, so any leaf of a model's card refuses, floor or not.
- **Owns** (census):
  - `ConfigDriftError` in `mint.py`, `inner/spawn.py` and `cli/commands/launch.py`;
  - `model_capabilities` on `RunWiringRecord` and on the chain. **[U]: the full count was not run.**
- **Change**:
  - The recorded menu holds only the leaves resolution read.
  - The refusal prints the origin hash only where it moved.
  - `ConfigDriftError`'s cause names the leaf.
- **Fact test, red at BASE**:
  - a card refresh that moves a leaf the origin never read resumes;
  - one that moves the laid `reasoning_effort` floor refuses and names it;
  - no message prints two equal hashes as a move.
- `+10 / -6` [est]. Wipes: `run_wiring.model_capabilities` narrows. **[U]: if that reshapes a filed line, name the
  wipe and the landing-key move.**

## Lands beside
`x13-form` builds beside you, on:
- scoring: `matchers.py`, `answer_text.py`, `results_health.py`, `round_health.py`, `origin.py`;
- potter: election, escalation, bundle and panels;
- the round and its views: `domain/round.py`, `readout.py`, `render/ansi.py`, `render/phase.py`,
  `dashboard_rows.py`;
- re-election: `node_context.py`, `bench/fork.py`, `run_standing.py`;
- webapp: `Forest.tsx`, `series.ts`.

Do not touch them. The shared file is `application/hierarchy_listing.py`: you own its live-leaf lines, and
`x13-form` owns `_bench_row`.

Not yours: `CHANGELOG.md`, the `complexity_ledger.py` BASELINE.

## Done when
- Each fact test above is red at BASE (show each) and green at your tip.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause. The `HoverCard`
  parallel-load flake is known (§ 14); name it if it shows.
- Equals-main against BASE: decisions UNMOVED per leg, or each move named with its cause. Name the derived moves, and
  give digests and behaviour keys as old -> new.
- `package_lines` measured against BASE per link (+/-).
- Wipes named, and every landing-key move.

"All checks green" alone is not done. Public repo: no box or desk ids. NO backward compatibility, NO migration, NO
reader of two shapes.
Push `arc/x13-doors`, and the report as `out/x13-doors-report`. The report lists:
- rows closed;
- rows to file;
- symptoms (file::def), each with its suspected root.

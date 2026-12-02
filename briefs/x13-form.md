# x13-form: a cell files how its answer was read; a round's headline is the reading it was decided on; a re-election is a filed act

BASE: `origin/release/next` at its tip when you start (it carries x13-health, `830bb462c`). SPEC: this brief, whose
link sections are the planner's traced design (reads taken at `b6d565c9e`, one landing before H: re-run every census
at BASE, since line numbers moved), plus `common.md`.

One chain, three links, one decision per link, built in this order: FORM, DECIDED, REELECT. Each link reads what the
one before it files.

## Why
A live-streamed operator session on v0.9.x showed three facts the system holds but never states, or states and no view
reads:
1. **FORM.** On bbh word sorting (Llama 3.1 8B, `label_match`), the origin's model sorted correctly, one word per
   line, with nothing bolded. `shared/answer_text.py::extract_last_bold` fell back to "the last non-empty line", so
   the matcher graded one word against the full sorted list: a MISS. Several of the origin's misses were that
   fallback, so a candidate that only made the model bold its answer read as a large held-out gain. Nothing files
   whether a reply met the scorer's form. So a format failure reads as a skill miss, and a format fix reads as an
   optimizer gain. Likewise, a target cell cut at `max_tokens` with an empty answer reads as a clean MISS unless a
   backend advisory says `content_empty`.
2. **DECIDED.** The SELECTED block printed the pick's own-draw rate, 25% on this round's hardest rows, as its headline,
   though the pick was crowned on the origin panel at 75% against 65% on 20 cells. Its "won on paired lift +0.050"
   and "lift vs reference -5.0 pts" sat side by side with opposite signs. An eliminated arm was starred "leader", and
   every PARTIAL pairing was worded "stopped before covering its reference's cells". The reading the round was decided
   on is already filed, as `domain/round.py::Election.deciding_pair`, but no view reads it: three views each compute
   another.
3. **REELECT.** Most re-elections (`stand_on`) moved the line to an arm below the pick. The restated round files
   `ending = CROWNED` with `deciding_pair = None` and panel `NOT_ASKED`. So `rounds_to_improved` counts a demotion as
   an improvement, the lift the line had measured reads "not asked", and the fork's stop detail never names the arm it
   stood on.

## Link 1, FORM: a cell files how its answer was read
- **Fact**: the extractor found the span the form names, fell back, or found nothing.
- **Owner**: `application/scoring/formula/matchers.py::Matcher.answer` (the extractor each matcher declares), over
  `shared/answer_text.py::extract_last_bold`. The reply form has one owner since the reply-form landing
  (`ReplyForm`); nothing files whether a reply met it.
- **Owns** (census at BASE: `git grep -nE "extract_last_bold|ran_to_output_ceiling|content_empty|def answer\b"`):
  - `matchers.py`, `shared/answer_text.py`;
  - `domain/results_health.py::classify_result`;
  - `application/optimizers/potter/dispatch/injections/panels.py` (L1's failure panel);
  - `domain/round_health.py::OriginReading`, `application/origin.py` (the origin gate) and the views that word the
    origin reading;
  - the record a cell's grade is filed on.
- **Change**: the extractor returns its span and how it found it (`in_form | fell_back | none`), and the cell's
  grade files it. The grade's number does not move.
  - `classify_result` reads `none` at `finish_reason: length` as `output_truncated` without waiting on an advisory.
  - `OriginReading` gains its out-of-form count. Where those misses dominate, the origin gate words "N of M misses are
    replies out of form".
  - L1's failure panel reads the same field.
- **Measure, don't decide**: count at BASE how many HITs on the offline legs come from the last-line fallback. Report
  that count under "Rows to file" as the evidence for or against keeping the fallback as part of the form. Do not
  delete it in this chain.
- **Fact tests, red at BASE**:
  1. `"x\n\nbandwidth\nhidebound\nwreak"` under `label_match`, against truth `bandwidth hidebound wreak`, files
     `fell_back`.
  2. An origin whose misses are mostly `fell_back` states so on its origin reading, and the strict origin gate halts
     naming it.
  3. An empty answer at `length` with no advisory reads pipeline `output_truncated`, not a clean miss.
- `+45 / -15` [est]: this link adds a fact. Wipes: the cell-grade line and `round_closed` reshape; the landing key
  moves.

## Link 2, DECIDED: a round's headline is the reading it was decided on
- **Fact**: which arm against which, on which cells, with what interval, decided the round.
- **Owner**: `domain/round.py::Election.deciding_pair`. It is filed and typed. Today it is read only by
  `optimizers/potter/election.py::crowning_cells`, and `bench/node_context.py::reelected` nulls it.
- **First read [U]**: capo, gepa and levi's `members.py` set `verdict_reason`. Check whether each files a
  `deciding_pair` (`optimizer_contract.py` defaults it to `None`). Every member that elects files the reading it
  decided on. Where a member's rule is not a pair (a Pareto pick, say), report that member's reading as the open half;
  never fabricate a pair.
- **Owns** (census: `git grep -nE "deciding_pair|verdict_reason|_round_best_|_fmt_round_leader|on_whole_set|round_verdict_basis"`):
  - `views/readout.py`, `views/render/ansi.py`, `views/render/phase.py`;
  - `potter/election.py`, the members of capo, gepa and levi, `optimizer_contract.py`, `runner/round.py`;
  - `domain/round.py`, `domain/dashboard_rows.py`, `paired_reading.py`, `application/origin.py`, potter's
    `panels.py`;
  - `application/hierarchy_listing.py::_bench_row`;
  - `webapp/components/candidates/Forest.tsx` and `series.ts`;
  - whatever else the grep finds.
- **Change**, largest excision first:
  1. `Election.verdict_reason: str` goes, with potter's `_verdict_reason` and `_point`. One def in `domain/` words
     the reason from the deciding pair: estimate, wins, losses, cell set, n.
  2. SELECTED prints the decided pair's level, cell set and n, and `round_verdict_basis` words that pair, not
     `vs_reference(selected)`.
     **First read [U]**: do the two lifts differ by reference arm or by cell set? `Round.raced` pools panel cells. If
     one is read against the wrong arm after a re-election, that is a plain bug: fix it in this link and name it.
  3. `readout.py::_fmt_round_leader` and its `_round_best_*` fields go: they are a private ranking beside
     `scoreboard_rank_key`. The readout reads `Round.ranked()` at the close, so an eliminated arm is never a leader.
  4. Every served level carries its n and whether its walk stopped short (`ArmSamples.count`, `BenchScore.status`).
     `_bench_row` always states its rows. The browser prints both and composes neither.
  5. `ansi.py`'s "stopped before covering its reference's cells" is said only for `CoverageState.SELECTED_BY_STOP`;
     a PARTIAL pair states its coverage.
- **Fact test, red at BASE**: a round crowned on the origin panel (20 of 20) whose own draw reads 25%:
  - prints the panel reading as its headline;
  - prints one lift, with one sign;
  - says no "stopped before".

  Also: an eliminated arm is never a leader, and the bench level serves its n.
- `+40 / -70` [est]. Wipes: `round_closed.election` loses `verdict_reason`; it rides link 1's landing-key move.

## Link 3, REELECT: a re-election is a filed act with its reading
- **Fact**: a layer moved the line onto another arm, and on what evidence.
- **Owner**: `bench/node_context.py::reelected`. It files `Election.reelection` (by, reason), but restates the round
  as `ending = CROWNED`, `deciding_pair = None`, panel `NOT_ASKED`. So `Round.improved` counts a move to a lower arm
  as a promotion (`run_standing.py::round_clocks`), and `bench/fork.py::rebased_detail` names no arm.
- **Owns** (census: `git grep -nE "\.reelection\b|reelected\(|reelection_roster|\.improved\b|stand_on|rebased_detail"`):
  - `schemas.py`, `knobs.py`, `optimizer_contract.py`;
  - potter's `escalation.py`, `facade.py`, `layer_state.py`, `members.py`, `dispatch/bundle.py`;
  - `run_standing.py`, `node_context.py`, `bench/fork.py`;
  - `views/render/ansi.py`, `domain/narration.py`.
- **First read [U]**: `dispatch/bundle.py::reelection_roster` may leave out the arm the line stands on. In the run,
  L3 set `stand_on` to a lower arm while its own reason argued to continue from the arm already stood on. If the
  demotions are L3 naming the nearest offered label for "stay", the root is the offer: the roster names the stood-on
  arm, and the check below is its guard. Decide it by reading, and name it.
- **Change**:
  - `RoundEnding` gains the re-election as its own ending, never CROWNED, so `improved` and `rounds_to_improved` need
    no guard.
  - Each roster row carries that arm's reading against the arm stood on, as link 2 serves it.
  - `escalation.py::rebase_request` declines, with a worded `ForkDecline`, any `stand_on` whose walk stopped short or
    whose paired reading is below the arm stood on.
  - `rebased_detail` names the arm, from the mint's `from_candidate`.
- **Fact test, red at BASE**:
  - a re-election onto an arm 5 points under the pick, on 20 shared cells, is declined with its reading;
  - a permitted one leaves `rounds_to_improved` where the selector put it;
  - the fork's detail names the arm.
- `+35 / -20` [est]. This link shapes a prompt, so potter's behaviour key moves (name it). Wipes: none if the new
  ending only adds a member [U]; name it if it doesn't.

## Lands beside
`x13-doors` builds beside you on disjoint files: `infrastructure/llm/openai_compat.py`, `hierarchy_subtree.py`,
`cycle_addressing.py`, `store/read_model.py`, `initialization/mint.py`, and the webapp's workspace, address and compare
state. Do not touch them.
- **Shared**: `application/hierarchy_listing.py`. You own `_bench_row`; `x13-doors` owns the live-leaf lines.
- **Not yours**: `CHANGELOG.md`, and the `complexity_ledger.py` BASELINE.
- **Also not yours**: the § 03 rows "a cell filed twice in one walk" and "two rules choose the standing cell".

## Done when
- Each fact test above is red at BASE (show each) and green at your tip.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause. The `HoverCard`
  parallel-load flake is known (§ 14); name it if it shows.
- Equals-main against BASE: for every leg, decisions are UNMOVED, or each move is named with its cause. Derived moves
  are named, and digests and behaviour keys are given old -> new.
- `package_lines` is measured against BASE per link (+/-). Justify growth line by line.
- Wipes are named, with each landing-key move.

"All checks green" alone is not done. Public repo: no box or desk ids. NO backward compatibility, NO migration, NO
reader of two shapes. Push `arc/x13-form`, and the report as `out/x13-form-report`. The report lists rows closed, rows
to file and symptoms (file::def), each with its suspected root.

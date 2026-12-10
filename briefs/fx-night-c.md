# fx-night-c: tonight's dead surfaces and the line's one ladder

**BASE:** `4d5880dcb` (release/next, regrouped; WB1c, fx-night-a/b and G4 landed). `common.md` binds you; where it
differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** ship the root, never the patch. Every link closes its `docs/specs/code-debt-cleanup.md` row, re-tested
by the row's own **Re-test** line. Entry-point parity: a served field that goes, goes from the API, `ts-types` and
the webapp in the same link.

## Links (each row verified at BASE on the desk; quote the lines again before you cut)
1. **One reader builds a line's ladder.** Three sites build it today:
   - `domain/cycle_state.py:326` builds `lift_levels(...)` over its rounds.
   - `application/mask/load.py:83` builds a fork's with `on=ladders[parent]`.
   - `application/bench/node_context.py:245` builds `lift_levels(self._cycle.rounds)` again.
   Under the shared zero rule they agree, except where a fork's adopted origin already stands on its parent's
   ladder. Root: the ladder is one owner's (the cycle's, seeded by its parent's when forked), and every site reads
   it. Row: "Two readers build a line's ladder".
2. **The θ-scale refusal machinery goes.** With `THETA_TERMS` gone, three pieces refuse nothing:
   `metric_catalogue.py::scale_refusal`, `SubjectReading.scale_refusal`, and `ChannelCard`'s refusal branch. Row:
   "The θ-scale refusal machinery reads no θ metric". **Re-test:** `git grep -c scale_refusal -- promptpotter
   webapp` is 0.
3. **`RoundRows.panel` and `panel_cells` go.** They have been always empty since the origin panel stopped reading
   cells. Row: "`RoundRows.panel` and `panel_cells` are always empty".
4. **`OverlapReading`: delete it, or name the decision it serves.** Today nothing decides on it (28 hits in 10
   files). If a spec in `docs/specs/` or `docs/decisions.md` names a decider it is due to feed, keep it, link the
   row to that spec, and say so. Otherwise delete it. Row: "`OverlapReading` only monitors".
5. **`HeadToHead.controlled` is served beside `state`, which derives from it**
   (`application/evidence/head_to_head.py:145,151`). Serve one fact: the state. Row: "`HeadToHead.controlled` is
   served and read by no site". **Re-test:** surface-ledger's `p_served` back to 34. Lower the baseline, never
   raise it.

## Owns
- `promptpotter/domain/cycle_state.py`, `domain/run_standing.py`, `application/mask/load.py`,
  `application/bench/node_context.py`.
- Every holder of `scale_refusal`, `panel_cells`/`RoundRows.panel`, `OverlapReading` and `HeadToHead.controlled`
  (grep each at BASE and list the holders in your report).
- The webapp files and `ts-types` output these move, `scripts/complexity_ledger.py::BASELINE` (down only).
- § 10 and § 11 rows of `code-debt-cleanup.md`.
- Never `scripts/gatehouse/`, `scripts/processes.py` or § 14 (a desk landing holds them).

## Proof
- `gate.py --changed` per link, and the full gate at the tip.
- equals-main against BASE: name every leg that moves and why. Only link 1's edge case may move a decision.
- Regenerated keys and fingerprint.

**Push:** `arc/fx-night-c`. **Report** (`out/fx-night-c-report`, ≤400 words): links as `promptpotter/` +/−; the
moves; Rows closed; Rows to file; Symptoms.

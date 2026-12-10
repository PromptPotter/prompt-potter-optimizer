# fx-night-d: a round's advance and stall are its election's, never the monitor's

**BASE:** `a83ff0010` (`arc/fx-night-c`'s green tip, on release/next `4d5880dcb`; fx-night-c lands as you work, unchanged).
`common.md` binds you; where it differs, this brief wins.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.
**THE BAR:** ship the root, never the patch. One home per fact. A reshape of a round close's on-disk form ships one
landing step (`application/maintenance/steps.py::STEPS`), a pure translator; a close it cannot translate refuses,
named.

## The row (fx-night-c, 12-10; verified on the desk at BASE)
`domain/origin_panel.py::OverlapReading` (l.177) carries `advance: RoundAdvance` and `stall: StallEffect`, both
derived from the crown (`round_advance(ending, crown)`, l.133; `stall=advance.stall(not_separated)`, l.212). Every
decision reads them through the monitor record `rr.origin_panel.reading`:
- `domain/run_standing.py:36,53` (the stall clock and L1 patience), `:138` (`rounds_to_separable`) and `:376` (`advanced`).
- `application/optimizers/potter/escalation.py:138` (L2/L3) and `members.py:630` (the life bank).
- `dispatch/injections/panels.py:195` (the L1 panel line).
- `views/render/phase.py:198-200` (the advance status).
- `domain/campaign_config.py:169` and `origin_panel.py:65` document it there.

The panel's own readings beside them (`lead`, `earlier`, `triggered`) feed no decision.

## Links
1. **Advance and stall live on the round's election** (or on the close's own record, if the election is not where
   a round's ending is decided: say which and why). They are computed once, where the ending and the crown are
   known. Every reader above reads them there.
   - `OverlapReading` keeps only what the panel measured.
   - If no site serves or renders those monitor readings once advance and stall leave, delete `OverlapReading` and
     the panel's reading with it. Otherwise keep it as a pure monitor, named for what it measures.
   - Ship one landing step for every banked close. Update both docs.
   - **Re-test:** `git grep -c "origin_panel.reading.stall\|origin_panel.reading.advance" -- promptpotter` is 0.

## Owns
- `promptpotter/domain/origin_panel.py`, `domain/run_standing.py`, `domain/campaign_config.py`, and the election's
  module.
- `application/optimizers/potter/escalation.py`, `members.py`, `dispatch/injections/panels.py`,
  `application/views/render/phase.py`.
- Every other holder a grep of `OverlapReading` / `origin_panel.reading` finds (list them in your report).
- `application/maintenance/steps.py`, `ts-types`/served contract if a served field moves, `docs/concepts/the-loop.md`,
  `docs/methods/verdict-resolution.md`, § 10 rows.
- Never `scripts/gatehouse/`, `scripts/processes.py` or § 14.

## Proof
- `gate.py --changed`, and the full gate at the tip.
- equals-main against BASE: **no decision and no request moves**, because the same values move home. Name any key
  that moves; digests may move with the record's shape.
- Regenerated keys and fingerprint. The landing step is proven on BASE's own closes.

**Push:** `arc/fx-night-d`. **Report** (`out/fx-night-d-report`, ≤350 words): `promptpotter/` +/−; moves; the step;
Rows closed; Rows to file; Symptoms.

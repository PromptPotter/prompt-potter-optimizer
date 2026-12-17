# r24f-2 report: a run's spend is one served sentence

Base `2edb72be855f6be176e9a9477ddd741a72aa3f34` (origin/release/next); origin/main last commit Sat Dec 12 01:54:04 2026 +0100.
Arc `arc/r24f-2` = `ebdea2a49` (wip `2695246cc` + link `ebdea2a49`; the lander squashes).

## Checklist
- WAITS-ON (fmtUsd none; EXPORT v10 = 1; `spent: SpendRollup` none; r16f absent): TAKEN, all hold.
- NOT LANDED (`rate_priced_line` in spend_rollup.py = 2): TAKEN.
- r16c beside: TAKEN. No `origin/wip/r16c` existed, so no hunk to check.
- scn/r16d: TAKEN. No hunk in `round_bills_as_filed`.
- Link [P], judge re-point, regenerated files by script: TAKEN.
- No new test, no lander file, no screenshot, no install beyond uv/npm ci: TAKEN.
- Proof at tip (`--against <BASE>`, full gate, digests both sides): TAKEN.

## Link 1: `ebdea2a49` refactor(spend)
- `promptpotter/` (excluding generated served_contract): +62 / −52. Tests: +2 / −2, the judge re-point only. `test_lines` 17765 → 17765, `test_facts` 238 → 238.
- LEAN: +10 package lines. The one wording def and `SpendBucket.billed_beside_incurred` are the fix's substance; ansi's hand wording fell by 15. `BASELINE.package_lines` 109319 → 109329 via `--rebaseline`, with the reason in the commit body.
- Facts added: none.

## Keys
- L `2a9d18bc048cc5b8` → unmoved.
- T unmoved: `--digests` line-equal at base and tip.
- B unmoved.
- P: `SERVED_CONTRACT` `32ed1103196596fa` → `3ae7d2fa53d9428d`.
- `p_served` 8 → 8 and `p_unread_fields` 1 → 1. The ledger serves counts only, so the eight names were not re-listed.

## Probes (base → tip)
1. "incurred {": ansi 2, spend_rollup 1, tsx 1 → money_text.py 1.
2. 4/3/1 → nothing.
3. 1 → nothing.
4. 2/2 → nothing.
5. phase 1; readout 2, ansi 2 → nothing.
6. acct 2, hier 2, money_text 2, spend 1, spend_rollup 3 → money_text 2, spend 1.
7. As in Keys.

## Gate
- `gate.py --changed` green.
- Full `gate.py`: 31 checks green.
- `gate.py --against <BASE>`: offline-run green. equals-main is red on `readout.log` alone, which is expected. All 96 legs read raw UNMOVED with derived MOVED only `readout.log`, and every one of the 210 moved entries is a spend line. Digests unmoved per optimizer; decisions and requests UNMOVED. No wipes.

## Quoted
- served-values `billed_beside_incurred`: `billed $0.00162 · incurred $0.00162 · 0% of the search replayed`
- `buckets_line`: `billed + priced at our rate $0.00162: connector $0.00 · optimizer $0.00162 · judge $0.00 · diagnostic $0.00 · bench $0.00`
- `spend:` (potter/crossed-resumed): `spend: billed $0.000360 · incurred $0.000360 · 0% of the search replayed · this cycle $0.000360 of its $1000.00 share (…) · campaign cap …`
- `spend by kind:` row: `optimizer: billed $0.000360 · incurred $0.000360`. At base it read `… · priced at our rate $0.00 · …`.
- Completion box source (`phase.py::render_completion`): `f"Spend        {result.spend.billed_beside_incurred}"`

## Decided in-run
- `money_text.py::LifetimeSpend.of` reads its caveat's `shown` as `rate_priced` (str|None, truthy). This is the brief's `rate_priced is not None` rule, which keeps the line under 120 columns.
- The `MeteredSpend.billed_beside_incurred` description is one line.

## CHANGELOG (`### Changed`)
A run's spend reads as one sentence wherever it is shown: what was billed, what our rate priced where it priced a call, what was incurred, and the share of the search a replay served free. The terminal's stop line drops its bracketed explanations, no line prints a $0 'priced at our rate' where our rate priced nothing, and a head-to-head row no longer says 'against the cap': its metered line states its own total.

## Appendix: Rows closed
- **The terminal words a served value by hand**: its r24f-2 half (`render_run_spend`, `render_spend_breakdown`'s `row`).

## Appendix: Ledger lines for the lander (verbatim from the brief)
- Cut "The terminal words a served value by hand" to its r24i half.
- R24's header:
  - re-point `SpendRollup.total_incurred_usd` from r24f-2 to r16f;
  - re-point `p_unread_fields` 1 (`SendWaiting.waits_on`) from "r24f-2 link 2's reader" to "r16f's reader";
  - drop r24f-2 from "next".
- Sequence table R24 row (`code-debt-cleanup.md:54`): drop r24f-2 from "next".
- R16 "A wait closes on a sibling's answer…": "(r24f-2's link 2: …)" becomes "(r16f's reader: `p_unread_fields` 1, `waits_on`)".
- R16 "Three rollup fields are served and read nowhere":
  - "Three" becomes "Four", and the row gains `SpendRollup.total_incurred_usd`;
  - add the close: `HeadToHeadRow.spend` leaves the wire, and `Tokens` reads `spend_metered`;
  - its re-test becomes `p_served` 8 → 4.

## Appendix: Rows to file
- R24/R16 · `HeadToHeadRow.spend` serves the raw `SpendRollup` beside `spend_metered`: two wire models for one subject. Its one browser reader is `HeadToHeadVerdict.tsx::Tokens`, and it carries the four rollup survivors of `p_served`. Owner r16f.
- R24 · `views/render/answers.py::install_spend` (`:202,221`) words an account's "billed + priced at our rate" by hand. Owner r24i, with "Machine status and install spend word their jobs shapes by hand".
- R24 · `shell/SpendBuckets.tsx:39,49` and `measurements/OpenedCell.tsx:83` head figures with browser words ("Billed", "Incurred") beside a served label (`RATE_PRICED_LABEL`). Owner r24h, with `FACET_LABEL`.

## Appendix: Symptoms
- `spend_rollup.py::MeteredSpend.replay_line` still words "The search incurred nothing…" for `SpendBuckets.tsx`, while the sentence omits the replay share where the search incurred nothing. Two rules for one fact; root R24 (the replay share is served once).
- `metered_line`'s parenthetical in `StopSpend.meter_lines` repeats "billed + priced at our rate" on the stop line. Root R24 (meter label wording), r16f/r24i.

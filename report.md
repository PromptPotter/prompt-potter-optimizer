# r24-acted-on-fields-shown — report

Base `5cd7c7af3` (release/next tip); `origin/main` last commit Sat Dec 12 01:54 2026 +0100. Tip `379eb915f` on `arc/r24-acted-on-fields-shown` (also `wip/…`, which carries the pre-squash fixups).

| Link | Status | Commit | promptpotter/ (+/−, no generated) | webapp (+/−) | SERVED_CONTRACT | p_served |
|---|---|---|---|---|---|---|
| 1 evidence drops unread readings | landed | `47231772c` | +15 −239 | 0 | db399d85cef94a93 → 9819813d1b067de2 | 33 → 19 |
| 2 head-to-head row | landed | `8e754fa6a` | +18 −43 | +2 −2 | → b510296c531517c7 | → 11 |
| 3 `ui/Details`, standing | landed | `48cfb6b89` | 0 | +83 −1 | stays | → 10 |
| 4 `se_text`, `ui/EstimateText` | landed | `9eb0aa61c` | +11 | +79 −27 | → bd188cc506503aaf | 10 |
| 5 θ and its ruler | landed | `1dd6edb08` | +11 −1 | +82 −3 | → b979041b414e63df | 10 |
| 6 overlap triggers | landed | `379eb915f` | +19 | +33 | stays | 10 |
| 7 (Q1) cycle tail resumes from `sequence` | **stopped**: the server takes no resume point | — | — | — | — | — |

Chain total, `promptpotter tests webapp` without generated files: +354 −317; `promptpotter/` alone +74 −283. `package_lines` 106787 → 106578. `test_lines` 17502 → 17502, `test_facts` 228 → 228. `p_unread_fields` stays at 1.

**LEAN:** no test added or deleted, because no test pinned a mechanism a link removed. Every added line is a field shown, a primitive, or a word table.

**Facts added:** none.

**Re-tests:** `p_served` 33 → **10**, not 9. The tenth is `SpendRollup.total_incurred_usd`. Link 2 deleted `_ratios`, its one reader outside `spend_rollup.py`. It is recorded (in the ledger's spend frames) and read inside its own module (`spend_rollup.py:252,322`), so it stands with the rows in § Stands. `git grep -nE "RankAgreement|kendall_w" -- promptpotter webapp ':!*.generated.*'` prints nothing.

**Gate:**
- `gate.py --against 5cd7c7af3` (parity): green. All 77 legs read `UNMOVED; derived UNMOVED`.
- Full `gate.py`: 31 checks, one red: **doc-claims**, on `docs/specs/roadmap.md:79-80`, which names `comparison.py::RankAgreement`. That is the R24 fork Link 1 closes. Deleting it is the lander's edit, because I may not touch `roadmap.md`. Every link's `--changed` shows the same single red from Link 1 on.

**Digests:** unchanged at every link and at the tip (estimator e0fa60466fbdbb3b; potter 6f2b25d9d6ddba47; capo, capo-pobb, gepa, levi as at base). Decisions and requests did not move for any optimizer.

**Landing key:** `2fe054c24283340f`, unchanged. **Wipes:** none.

**Served bytes:** the largest `dashboard.json` is 480084 → 480083.

**Decided in-run:**
- Link 1 also drops `SubjectReading.bench_values` and the read's `bench_channels`. `environments` was their only reader (44 fields dropped, not 43).
- `OrderConfound` drops `n_subjects` too.
- `EstimateText` takes a nullable estimate and renders `PLACEHOLDER`, which replaces seven `?.text ?? PLACEHOLDER` sites.
- `OuterSignalPanel`'s `hold_up` and `RoundFileView`'s headline fitness also render through it.
- A withheld θ shows its caveat's `Said` in the θ cell, and the caveat column then shows `—`, so the caveat is not said twice.

**String hosts kept on `text`:** `OuterSignalPanel` plot-row `said` (aria). `PlotRow.value` now renders `EstimateText`.

**CHANGELOG (lander):** the line given in the brief's § CHANGELOG, as written.

**R24 counts for `code-debt-cleanup.md:54,595`:** `p_served` **10**.

## Under R24 (Stands)
- `ArmReading.launches_unreplayed`: judge-read (`served_leg.py:480`). Unchanged.
- `{Bench,NoiseFloor,Verify}Pass.measured_datasets` and `VerifySaturated.already_measured`: the kept answer is the served one. Unchanged.
- `MemberAddress.pass_role`, `UnreadPair.ranked_by`, `NodeConfigParam.permitted_stated`: recorded, as the brief says.
- `SpendRollup.total_incurred_usd` (new): recorded and read in its own module. Leaving the wire moves `L`.
- `StampedEnvelope.sequence` (Q1, Link 7 stopped). `CycleEventsParams` (`read_params.py:658`) takes no `since` or `Last-Event-ID`. `cycle_event_frames` (`cycle_reads.py:199`) always opens its tail at a fresh snapshot, and the SSE writer emits no `id:` line, so `EventSource` sends no `Last-Event-ID`. Nothing exists to resume through. The server needs a resume parameter on the events read (or an `id:` per frame plus a `Last-Event-ID` read) before `useCycleEvents` can keep `sequence`. A reopen re-sends the snapshot dashboard, so state converges; the record frames in between are what go missing.
- `DashboardFacts.defaults_drift`: waits on r21.

## Parity (terminal)
- `promptpotter evidence` loses the dropped readings without an edit (it walks the model) and gains `level` and `se_text` the same way.
- The readout prints `rounds_without_advance` (`readout.py:529`). The climb words `search_usd` and `candidates_tested`, and reads `worked_s`.
- Readout lines print `text` alone, never `se_text` (not fixed here).
- The cells verb prints `ruler` only through its whole-model walk.

## Re-test 3 (legs, `.gate_cache/legs` dashboards)
- `overlap_line.triggered`: non-null on controlled, full/{capo, capo-pobb, levi, potter}, nested/potter, straight/{capo, capo-pobb, levi}.
- Standing `search_usd`, `worked_s` and `rounds_without_advance`: non-null on every leg.
- An `Estimate` with `se`: on every leg.
- `ability` and `ruler.state`: non-null on the straight potter home, read over the shot server: a ruler 0b6daef5… v5 row; "δ ruler 1PL".

## Rows closed
None whole.
- **R24 — `RankAgreement` serves two fields nothing reads**: stale at base; the model is now deleted.
- **R24 — served fields the browser never reads**: narrowed from 33 to 10.

## Rows to file
None. Per the brief, nothing is filed.

## Symptoms
- `evidence/read.py:742` (base): `SubjectReading.bench_values` was served with no reader but `environments`. It is removed here.
- `SearchpointDocument.tsx:254` and `shell/SpendBuckets.tsx:57`: two k/v `Fact` renderers (brief symptom 3). `ui/Details` is now a third shape of labeled facts, and the root is one facts primitive.
- `OuterSignalPanel.tsx`: on the nested leg, the crown lifts carry no se (sign-test estimates), so no `se_text` shows there.
- `EvidenceDetail` sits in a detail pane that scrolls inside itself, so a full-page shot misses it. The shots below are element shots.
- The brief's symptoms 1, 2, 4, 5 and 6 stand as given.

## SHOTS (`shots/`, Chromium was present; `<link>-<view>-<form>[-open][-section]-<leg>.png`)
- `2-leader-evidence-*-controlled`: the head-to-head verdict on the controlled home, with two other arms pinned. Arms are labeled by `r.purpose`.
- `3-leader-*-straight`: the standing fold under the winner line on straight/potter. On a phone it is folded as loaded, and `-open` shows it opened.
- `4-samples-*-straight`: the measurements summary, with "δ ruler 1PL".
- `4-leader-outer-*-nested`: the outer signal panel on the nested home. Its estimates have no se on this leg.
- `5-leader-evidence-*-straight`: the searchpoint document's lift with "se 10.9 pts", and the Ability (θ) table with ruler folds (`-open` on a phone). θ is withheld here (cold ruler), so the θ cell reads the caveat.
- `6-candidates-*-capo`: "triggered · 8" on straight/capo, folded and opened.
- Not shot, for the lander: the verify reading, because no leg's leader showed one.

## Commands
`uv run --frozen --inexact python scripts/gate.py --only offline-run` → 1 check green in 169.3s.
`.venv/bin/python scripts/complexity_ledger.py` → per-link rows as in the table.
`.venv/bin/python scripts/offline_run.py --digests` → identical to base at every link.
`.venv/bin/python scripts/build_specs.py && .venv/bin/python scripts/build_ts_types.py` → per-link contract values as in the table; `landing_key.json` unchanged.
`.venv/bin/python scripts/gate.py --against 5cd7c7af3` → `gate[parity]: 2 checks green in 199.1s`.
`.venv/bin/python scripts/gate.py` → 31 checks, 1 failed (doc-claims, roadmap.md).
`node -e "…chromium.executablePath()…"` → `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome true`.

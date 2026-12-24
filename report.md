# wk1: the release candidate walked in a browser

Base `8e6cc094a`, tip `5b1b624` (`arc/wk1`). Offline world, no paid call. 390×844 and 1280×800, every console error, page error and answer ≥400 logged by page.
**15 faults fixed, 15 rows below.** `gate.py --py --web --against 8e6cc094a`: 32 checks green, every digest UNMOVED. `promptpotter/` +40/-53, `webapp/` +89/-52, tests untouched.

## The walk

| Page | Result |
|---|---|
| Empty root, first visit, terms, first page after sign-in | clean |
| Sign-in page, a wrong address | a dead provider answered a bare 404: fixed `74c510c`. Rows 2, 12 |
| Sign-in off | Log out was offered: fixed `273e28e` |
| Check-in: two shipped datasets, 120 rows, open answers, broken file, columns, bounds, leave and return, Discard shown but not pressed | two faults fixed `c2e6477`, `d19c477`. Rows 3, 4, 5 |
| Price before Start against the cap after | clean ($0.12 on both) |
| Running: every tab, cell, candidate, call, pause, resume, skip, caps | clean; +1 at the round cap: row 6 |
| Page against `readout.log` and the CLI | agree, but the climb line: row 7 |
| Verify (run, stopped, wrong count) | clean; a raw code: row 12 |
| Held-out from a paused run | grades; row 8 |
| Noise-floor pass | no control in the page; not walked |
| Lens and criterion over a run | two faults fixed `9d5202f`, `cefaef2` |
| Round file, samples | "0 samples" and wrong counts: fixed `94eb8fc`, `fc63723` |
| Fork and steer | runs; reading its parent: row 9 |
| Rebased run on a phone | its link was cut at the edge: fixed `8be26da` |
| Two and three roots compared, pins, Evidence | names collided: fixed `611294f` |
| Rename, move, remove, duplicate, archive, three downloads | clean but two faults in the sidebar: fixed `8446cd9`, `a702894` |
| Delete, Back, cold address | clean: "This campaign no longer exists" |
| Delete with "Keep its results" | **took the whole campaign list down (409): fixed `5b1b624`**; row 10 |
| Exhibit link without an account | dead views fixed `d57d945`; row 1 |
| Account, seven tabs, deletion on a scratch account | clean |
| Chat host's page, stand-in host, light and dark, wrong address | clean; row 11 |
| Leader on a phone, app and box | figures broken mid-word: fixed `b1520ff` |
| Every view cold, back, forward, reload | clean; row 13 |

## Rows (steps; file; suspected root)

1. **An exhibit's visitor reads no cells and no comparison.** Samples and Heatmap say "0 samples", Leader's evidence answers 400. `application/read_params.py` (`DatasetCellsParams.folds`, `EvidenceParams.folds`) read the caller's stores, not the exhibit's; `webapp/lib/api/reads.ts:349` turns the 404 into "empty". `docs/operations/access-model.md` lists neither read, so widening is the operator's word.
2. **Signing in from a shared link loses the link**: the callback lands on `/`. `presentation/api/routers/auth.py::callback`.
3. **Start goes through past a bound shown red.** Type rounds 3, then 2.5: the field is red, Start runs 3. `webapp/components/ingest/SchemaFields.tsx` keeps the refusal inside the field.
4. **"This launch only" caps are gone after a reload**; the price line moves with them, so nothing false is shown. By design in `SchemaFields.tsx::setIn`.
5. **A Start whose turn decomposed nothing files an empty framing** though the task was given. `application/commands/launching.py::framing_paid` (cl1).
6. **+1 or Start at the round cap** says "Starting…" and returns with no word. `application/jobs/launcher/admission.py:119` (rs2).
7. **The climb line reads as a measured lift**: log, CLI and stage say "+55.0 pts vs origin" where the measured lift is -20.0 pts. `domain/run_standing.py:246-250` words a summed ladder.
8. **A held-out grade of the origin alone** shows only as the diamond on C0 in Candidates; Leader's figures leave it out and the masthead says "no selection".
9. **A fork's parent**: "This campaign" in Heatmap and Samples reads the line's tip, so labels differ (C1.1, C1.4); a rebased parent heads "Candidates 0 / Leader C1.2". `application/views/measurement_log.py::cells_scope`.
10. **A kept campaign's old address spins for ever** in Leader and Candidates: `/hierarchy/<cycle>` answers 404, `/dashboard` 200, suspected to be served as warming since the ledger is stripped. No view lists it either.
11. **The chat box offers Verify and Steer & fork**, then says "This box only reads". The refusal is worded (`application/host_surface.py::_ONLY_READS`), but the fork's whole form opens first.
12. **Raw words in a page**: `cells_unmeasured` after a stopped pass (`application/commands/measuring.py`, cl1), a regex for a bad campaign name, "set-limits budget.usd" in the held-out refusal, campaigns by id in Evidence notes (hp1).
13. **About seven tabs on plain HTTP stop loading**: suspected, each tab's stream against the browser's limit of six connections per host.
14. **Small at 390px**: lineage dots 16×16, legal links on the sign-in dialog 15px high, composer placeholder cut.
15. **Two pinned candidates of different campaigns are both "C1.1"**; only branch heads were told apart by `611294f`.

## Not walked

A noise-floor pass; the answer of a real model; a real identity provider (a stand-in answered); a real chat host.
`d57d945` touches one line of `webapp/components/files/`, and `9d5202f` two files of `webapp/components/candidates/`: ev4's folders, on ev4's own tip.
Pictures: `chat-box-390-before.png` predates `b1520ff`; the box shares the fixed stylesheet but was not photographed again. The "out of date" banner in `lens-before.png` is my rebuild, not a fault.

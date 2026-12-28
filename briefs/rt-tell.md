# rt-tell: one fact, told once

Base: `4df87b587a` on `origin/base/roots46`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 (honest traces), `docs/methods/verdict-resolution.md` § Reading a round, `docs/developer/offline-run.md`. Work on `arc/rt-tell`.

**The root.** Beside a served fact stands a second one that is counted, divided or worded elsewhere, and the two disagree. After this chain each of these facts has one maker, and whoever shows it reads it.

**Symptoms, from a walk through the built page on the offline world; reproduce each first and again after** (pictures: `git show origin/out/rt-walk4-report:pictures/<n>`):
1. **A price that is far too low.** Leader, Verify: C1.3 "At most 20 cells, about $0.00172", its neighbour C1.5 for the same 20 cells $0.00800; both cost $0.0004 a cell. The bill is that of the candidate's own round, the count it is divided by holds its verify and bench cells of every round too (`served_dashboard.py:570`, `dashboard_rows.py:478`). A cell's price is a bill over the cells of that same bill.
2. Verify on a run whose cap is spent is offered with a price, and refused after the press (`served_dashboard.py:549-590`). The refusal is known before: it is served with the act, on the channel acts already have (`Act.refusal`).
3. A fork's Leader, "standing": "search spend $0.204" beside the masthead's $0.0155; the first is the whole campaign's, replays included, while "candidates tested 2" above it is the fork's alone (`bench/line.py:713`, `WinnerStanding.tsx:29`). A plain run disagrees as well ($0.204 and $0.153).
4. "+80.0 pts [+24.5, +135.5] could not separate from its reference", while the column's help says that an interval clear of 0 separates. An exact sign test decided, and nothing says so (`paired_reading.py:187`, `columns.tsx:61`). One rule decides, and the sentence names it.
5. Masthead "CANDIDATES 7", banner "8 arm(s) over 4 closed round(s)" (`served_dashboard.py:702`, `run_stop.py:107`): one counts the measured, one the proposed. One count, its word saying which.
6. A round whose candidates all failed to parse has no place on the page: Optimizer and Candidates go 0, 1, 3, while Spend and the masthead count it (`served_dashboard.py:222-228`).
7. An ended run's last step says "C4.3 · fitness 79% awaiting election", though none will come (`arm_reading.py:138`).

**Not yours:** what a budget is and who holds it, keys, the fork's setup. `application/hierarchy_listing.py` and `domain/hierarchy.py` are being changed elsewhere.

**Judges** (`tests/journeys/`, `served_leg.py::INVARIANTS`, `Leg` rows) you do not write: name the line each needs, as a patch file beside the report. Decisions, digests and requests stay as they are: show it (`--digests`, stored requests).

**The look stays as it is.** Words and numbers may change; list each. Pictures before and after of 1, 3 and 6.

**Size:** more goes than comes. No new test unless a loss would be silent and beyond undoing.

**Report** (`out/rt-tell-report`, at most 60 lines): per symptom before and after, what went, lines + and −, what stays open.

# cmp0: a run that ended on its origin reads its bench

**ROOT: R19** (`docs/specs/code-debt-cleanup.md`), "An identity names what was measured or decided, never bytes, mtimes, a
control or a monitor". **The root sentence:** a run that ended with no round closed past its origin decided something,
that its origin stands, and its bench says so as a search that adopted nothing already does. **The row it dissolves**
(not in the ledger; the report files it under R19 as closed): `bench/line.py::_grade_line` takes a standing selection only
where a round closed (`line.run.selection if line.run.rounds_closed else None`), so `domain/bench.py::bench_score` reads
`no_selection`, the cross-campaign read keeps read benches alone, and campaigns at `budget.rounds: 0` have no contrast.
That is the screen the comparison of origins needs (cmp2: a comparison is one campaign that declares several roots).

**One link [derived lines].** Model: Opus. Chain id `cmp0`. Push only `wip/cmp0` (a `wip:` commit about every 20
minutes), `arc/cmp0`, `out/cmp0-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. Defs and counts were read at
`f19fb7f59`: **cite defs, and recount at your base.** It waits on no chain.

**FILE SET** (any other file is a cut): `promptpotter/application/bench/line.py` (`_grade_line`, and the `NO_SELECTION`
site above it); `promptpotter/domain/bench.py` (`bench_score`'s `selected is None` branch, `PassRefusal.NO_SELECTION`'s
words) only if its rule moves; `docs/methods/verdict-resolution.md` (the sentence on a run with no round).
**Shared, another def each:** r16f (a figure states what was counted) edits `bench/line.py`: never in one slot with it.

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function, no designed red, no new leg.** The proof is the probes, the printed throwaway (never
   committed), `gate.py --changed`, and at the tip `scripts/gate.py --against <BASE>` and
   `scripts/offline_run.py --digests`, at base too. A red at base stops you, named.
2. **No lander file, no holdout file.** `CHANGELOG.md`, `roadmap.md` and the ledger's lines ride your report.
3. **Entry-point parity:** the bench read is one def under every entry; no adapter changes.
4. **The touched def states what it does under both purposes**, beside its code (`docs/decisions.md` § 0009).
5. **A moved choice is a stop; a print or a name this brief commands is not.** A choice: an arm elected or cut, an
   order, an ending, a fork, a score, a count, which call or cell is sent. Read both sides' `trace.json`, `requests/`
   and derived files out of the leg store and compare them; never judge by colour.

**NOT LANDED / GUARD** (at `<BASE>`; false: stop, build nothing):
`git grep -c "line.run.selection if line.run.rounds_closed else None" <BASE> -- promptpotter/application/bench/line.py`
prints 1 (it does at `f19fb7f59`).

## Read at base
- `_grade_line` reads the origin's pass, then the standing selection's only where `rounds_closed`; a selection whose
  pass IS the origin's is read once and the pair says `same_individual`, never a 0.0 lift.
- `bench_score`: with no selected pass, `NO_SELECTION` where the run did not fail and no round closed.
- The origin's bench pass is sent at round 0 (`application/origin.py`, the approved origin's pass), so a rounds-0 run
  holds every row the read needs.

## Decided
1. **A run that ended on its own terms with no round closed takes its standing selection, the origin.** The pair reads
   `same_individual` and its bench is read, exactly as a search that adopted nothing. No pass is sent for it.
2. **A run still running, paused or failed stays as today** (`pending`, `run_failed`, `not_asked`).
3. **Under both purposes** the rule is one: an optimizing run ended at rounds 0 reads its bench too.
4. The rule is the line's: never `selected or origin` in a reader above it.

| Probe | Before | After |
|---|---|---|
| the guard's grep | 1 | nothing |
| the base's rounds-0 head-to-head leg home, its cross-campaign read | no contrast, `UNDER_TWO_CELLS` | one contrast per two graded arms |

## Printed throwaway (never committed; base and tip, offline, the test world)
One fixture campaign run to its end at `budget.rounds: 0`, one paused before round 0 closes. Print each one's bench
state and pair. Base: `no_selection`, `pending`. Tip: read with `same_individual`, `pending`.

## What moves
No L, T, P, B, SC, `cell_key`, no `--digests` line, no request, no bill. **Derived lines, accepted, each named in the
report by leg:** `no_selection` → read on every run a leg ends at rounds 0 (`scripts/offline_run.py`'s rounds-0 runs
and forks, and `run_refused_arm`'s arms, whose head-to-head gains its verdict line and contrasts).
What an optimizer decides: nothing.

## Stop-if
- A request, a bill or a choice moves on any leg: a second bench pass, an ending, a stop.
- A run still running or paused reads a selection.
- `line.run.selection` is unset at rounds 0: name what holds the origin as the standing pick, and stop.
- The second `NO_SELECTION` site in `line.py` guards a state this rule contradicts: name it.

## Report
As `common.md` says, and: the guard's print; the probes; the throwaway at base and tip; `--digests` at both; the moved
derived lines by leg. Row closed: the one above, re-test the guard's grep. Rows to file: none.
CHANGELOG: a run that ends without closing a round now reads its held-out bench for its origin.

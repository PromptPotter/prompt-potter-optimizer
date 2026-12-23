# r19e: a paused round and an export name what was decided

**ROOT: R19** (`docs/specs/code-debt-cleanup.md`), "An identity names what was measured or decided, never bytes, mtimes, a control
or a monitor". **Rows it dissolves:**
1. New, never filed: **a round paused inside its walk is keyed by a digest of the engine's own record shape.** Any release
   that reshapes a round forks every campaign paused inside one at its first resume, and pays its proposer again.
2. In the ledger: **A cycle's export names its campaign's mint treatment, not the one its launches ran.**

**One link [L].** Model: Opus. Chain id `r19e`. Push only `wip/r19e` (a `wip:` commit about every 20 minutes), `arc/r19e`,
`out/r19e-report`. No paid call, no xdist, no WSL gate.
**BASE:** `df33c3038`, the head of `origin/land/b1` (b1b2 and b1b3 as one commit, not yet on `release/next`; where this
brief says `origin/release/next`, read `df33c3038`). Start with `git checkout -B arc/r19e df33c3038`. Every line, count and key below was read
at `8044062e3`, before b1b2 and b1b3: **cite defs, and recount at your base.**

**FILE SET** (any other file is a cut):
- `promptpotter/domain/`: `round.py` (`round_document_digest` and its two imports, deleted); `cycle_state.py`
  (`StandingProposal`, deleted; `StandingRounds`, `CycleState.{__init__, feed, _step}`); `records/rounds.py`
  (`RoundProposedRecord`, two docstrings).
- `promptpotter/application/`: `bench/resume.py` (`_stale_generation`, its call in `_divergence`); `bench/node_context.py`
  (`bank_proposals`); `bench/cycle.py` (`Cycle.banked_walk`, `SliceMap.seat`'s docstring); `runner/round.py` (`operator_arms`);
  `bench/export.py` and `cycle_reads.py::export_cycle` (one argument each); `views/render/export.py` (`ExportProvenance.treatment`,
  `provenance_lines`); `maintenance/steps.py` (one tail `Step`).
- By `scripts/build_specs.py`: `infrastructure/landing_key.json`, and `docs/specs/data-root.generated.json` if it moves.
- `docs/specs/code-debt-cleanup.md`: row 2 deleted; § R19's status and its line in the table at the top.
- `scripts/complexity_ledger.py`: `BASELINE["package_lines"]` alone, only if the count passes it.
- `tests/edges/step_homes/<the tail's to-key at your base>/`: only where § The step's last line asks for it.

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function.** The proof is the probes, the printed throwaway, `gate.py --changed`, and at the tip
   `scripts/gate.py --against <BASE>` (the full gate with `equals-main`; the flag takes a revision, so it replaces `common.md`'s
   `--against /tmp/hb`) and `scripts/offline_run.py --digests`, at base too.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file.** `CHANGELOG.md` and `roadmap.md` lines ride your report.
4. **The holdout is not yours,** and nothing in it needs a re-point (`offline_run.py` only asks whether a bank stands at a round).
5. **Entry-point parity:** all five entries reach these defs through one resume and one export; no adapter changes.
6. **Data migrates** by one pure tail `Step`; no reader takes two shapes.
7. `--against <BASE>` builds the base's legs itself; base reads run in `git worktree add <scratch> <BASE>`, removed at the end.
8. The co-author line names the model you run as.
9. **A moved choice is a stop; a print or a name a decision here commands is not.** This rule reads every stop-if below. A
   choice: an arm elected or cut, an order, an ending, a fork, a score, a count, which call or cell is sent. Read both sides'
   `trace.json`, `requests/` and derived files out of the leg store, take out the accepted paths and compare the rest; never
   judge by `equals-main`'s colour.

**NOT LANDED:** `git grep -c "treatments: dict" origin/release/next -- promptpotter/domain/cycle_state.py` prints nothing.

**WAITS-ON b1b2 and b1b3, landed as one commit** (at `<BASE>`; any false: stop, build nothing, say which):

| Guard | Check | Must print |
|---|---|---|
| the evaluator | `git cat-file -e <BASE>:promptpotter/domain/evaluator.py && echo ok` | ok |
| an arm's fold is levels | `git cat-file -e <BASE>:promptpotter/domain/cell_fold.py` | an error |
| no scoring revision | `git grep -c "scoring_revisions" <BASE> -- promptpotter ':!promptpotter/application/maintenance/steps.py'` | nothing |
| the tail is current | the last `Step`'s to-key equals `landing_key.json`'s `key` | true |
| row 1 stands | `git grep -c "round_document_digest" <BASE> -- promptpotter` | `node_context.py` 2, `resume.py` 2, `runner/round.py` 2, `domain/round.py` 1 |
| a home holds banks | `git grep -c '"round_proposed"' <BASE> -- tests/edges/step_homes` | some ledger; 15 lines at `8044062e3` |

**Row 2 stands at your base:** `git grep -n "treatment=" <BASE> -- promptpotter/application/bench/export.py` prints
`at.campaign.treatment` (read at b1b2's tip `5bfb4ac3f`; b1b3 does not touch the file). Any other line: stop, name it.
**Renamed under you,** in no line you write: `session.scoring.scorer`, `scorer_id`, `ScoringLockedRecord`, `ScoreSummary`.
**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Row 1, proven
`bank_proposals` files `consumed = round_document_digest(cycle.rounds[-1])`: a hash of the whole in-memory `Round`, field names
included. `_stale_generation` compares it with a fresh one (a mismatch forks and re-proposes) and so does `operator_arms` (a
mismatch drops the operator's answer and asks again). `steps.py` names `consumed` nowhere, and the last three steps that moved a
close's shape (r10f link 3, r10e, r13) left it as filed: walked to the tail, **14 of the step homes' 14 banks read stale**, though no
round was regraded or closed again. The base's own reshape of a close does it once more. The legs, written and read by one build,
never show it.

## Decided
1. **The digest goes and nothing replaces it.** `RoundProposedRecord.consumed`, its writer's argument, `round_document_digest` and
   `StandingProposal` go. `proposals` holds `RoundProposedRecord` as `submitted` does, one case fills either, and
   `Cycle.banked_walk` returns the entry. A bank stands until an entry displaces it: a `--from`'s, or a fork's mint at its cut. Why
   nothing: a round read at a resume is its filed close, so only another close of that round could differ, and over 824 ledgers, 2,744
   closes and 1,989 banks none lands under a later round's bank. A regrade that moves a decision is `replay_verdict`'s.
2. **The two readers take a standing bank as it stands.** `_stale_generation(standing, resumed_from_round, selected)` compares
   `(walked.manifest, walked.prompt_hashes)` with `(selected.name, selected.prompt_hashes())`: `prior` leaves its signature,
   `generated_from_round` is `resumed_from_round - 1`, and the kind, the fork and `caused` hold. `operator_arms` returns
   `list(answered.proposals)` where an answer stands. The guards `not prior` and `and rounds` go too: round 0 banks nothing, so every
   bank has a close before it (of the 1,989 none is round 0's, none files an empty `consumed`).
   - Words that go stale with it: `_stale_generation`'s "No recorded digest is a divergence, not a shrug", `bank_proposals`'s "so a
     resume asks whether that round still says the same", `operator_arms`'s "already banked against this parent",
     `RoundProposedRecord`'s "unless a digest …". Two the deleted repair left in owned files: `RoundClosedRecord`'s "a repair's
     restatement" is "a fork's branch"; in `SliceMap.seat`, "a resume or a fork re-seats".
3. **An export names the treatment of the round that measured what it exports**, the one its own `measurement.round` names: a reader
   deploys that round's prompt. A held round picks none, so it is the round that crowned the prompt; where the origin won, round 0.
   - `StandingRounds.treatments: dict[int, Treatment]` (before `entered`, so `none`, `displaced` and `within` carry it unedited):
     at each close, `setdefault` from `CycleState._ran_under`, the chain's last `RunWiringRecord.treatment` (none launched, none
     filled). A round restated on a fork keeps the one it closed under; an entry drops it with its round. `_ran_under` is set in
     `__init__` and never reset by `_start_own`.
   - `StandingRounds.treatment`, a property beside `crowns`: `self.treatments.get(max(self.crowns, default=-1))`, the round
     `declared_selection` answers. `export.py` files it and `export_cycle` reads it, so the report's and the notebook card's headers
     agree with the export. (`export_cycle`'s own `selection.round` is the round its pick was *first* measured in: never that one.)
     `ExportProvenance.treatment` becomes `Treatment | None`; `provenance_lines` prints `optimizer —` for `None`.
   - Why not the latest round's: `potter/rebased`'s fork stands rounds 0-1 on one treatment and 2-4 on another. Its winner is round 4;
     had round 1 held, the latest would name an optimizer the prompt does not come from. No stored export tells the two apart.
   - **Why not the last launch (`LAUNCH_WIRING`), which the row's re-test implies:** it would break the three of nine that are right today.

     | Cycles | Filed today | Its exported round closed under | Its last launch |
     |---|---|---|---|
     | `capo/diverged`'s three forks; the fork of `potter/l4-forked-resumed` and of `potter/l4-forked-in-walk`; `potter/rebased`'s fork under a moved manifest | the mint's | its own launch's | its own |
     | the roots of `capo/diverged`, `potter/l4-forked-resumed`, `potter/l4-forked-in-walk` | the mint's | **the mint's** | the resume that met the edited prompt and forked: it closed no round there |
   - `Campaign.treatment` stays what the mint declared, for the comparison's arms (`evidence/head_to_head.py`, `evidence/read.py`).

## Probes (`8044062e3` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -c "round_document_digest" -- promptpotter scripts tests` | 7 lines, 4 files | nothing |
| `git grep -cE "\bconsumed\b[:=]" -- promptpotter/domain/records/rounds.py promptpotter/application/bench/node_context.py` | 1, 1 | nothing |
| `git grep -c '"consumed"' -- 'promptpotter/*.py'` | nothing | `steps.py` alone |
| `git grep -c "StandingProposal" -- promptpotter scripts tests` | `cycle_state.py` 3 | nothing |
| `git grep -cE "campaign\.treatment\b" -- promptpotter/application/bench/export.py promptpotter/application/cycle_reads.py` | 1, 1 | nothing |
| row 2's re-test as written: each of the nine exports equals the treatment its **last launch** filed | 0 of 9 | **6 of 9.** The three roots differ by decision 3: say so, file no row |
| `git grep -nE "append_record\(close\)\|\.append\(fork, branch\.restated" -- 'promptpotter/*.py'` | the 2 lines that file a close | the same 2 |

## The step (one `Step` at `STEPS`' tail)
- From the tail's to-key at your base to your tip's; `why` starts "r19e:". Pure, over `_mend_ledgers`. A fork takes on its parent's
  mend: its `forked()` **copies the map** (`_LaunchFiled.forked`'s shallow copy would share it) and notes no ending yet.
- The mend reads a chain in order, as the fold does. `run_wiring`: hold its `treatment`. `cycle_minted` with a `cut_round`, and
  `round_entered`: forget the rounds from there on. `round_closed`: hold its round under that treatment where none is held.
  `cycle_final`: note the whole map, empty where no round is closed. `round_proposed`: delete `consumed`, counted.
- Then each `campaigns/*/cycles/*/export.json` takes the treatment noted for its own `measurement.round` where it differs, counted.
  **An export stands where none was noted:** a draft's, or a kept-results delete's, whose ledger is gone. A second walk counts nothing.
- **It bites on the homes that stand:** 14 of the 15 lines reach the tail (one campaign drops at `e3e6a5ea → ceb9298d`). If a step
  before yours drops every one, commit a home your base's code wrote (`tests/CLAUDE.md` § Step homes): its `potter/resumed` leg, the
  lines the step does not read dropped, those kept untouched, with its `jobs/.landed-schema`. Say so in the report.

## What moves
- **Row 1: no trace, request, bill, derived file or served read, on any leg.** No file of a leg but the ledger holds a `consumed`
  value, and none ever forked on `stale_generation` (every resume fork there is `optimizer_identity`).
- **Row 2: one leaf of `export.json` on six cycles,** the first line of decision 3's table: `treatment.prompt_hashes.<the edited
  node>` on five, `treatment.manifest` on `potter/rebased`'s. In the derived values each reads by its launch's line where it read
  `<mint treatment.…>`. The report's and the notebook card's headers move in words; no leg renders one.
- No fold checkpoint a base wrote is read: `read_model.py::_CODE`, a hash of the package's source, keys each one.
- **L moves:** kinds `cycle ledger`, `workspace ledger` and `draft ledger`, and table `record`. Not `cycle export`: only values move.
- **T, P, SC, every behaviour key, the estimator and `--digests` hold:** no file under `optimizers/`, trace or served model moves.
- Lines, as prototyped: +43 −50, and the step +57: the reason, if `package_lines` must rise.

## Printed throwaway (never committed)
Save as `/tmp/r19e_probe.py`. Run it from the repo root at base (in the scratch worktree) and at the tip, after `--against` built the
base's legs: `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=. python -X utf8 /tmp/r19e_probe.py <homes>`. The homes are the `data`
directories (stamped with your base's key in `data/jobs/.landed-schema`) of the legs `potter/resumed`, `potter/rebased`,
`capo/diverged`, `potter/l4-forked-resumed`, `potter/l4-forked-in-walk`, `potter/banked-arms`, `capo/gated` (a final before any close),
in that order. It copies what it reads and opens no home in place. Re-point an import that was renamed.

```python
import collections, json, shutil, sys, tempfile, promptpotter
from pathlib import Path
from promptpotter.application.maintenance import landing
from promptpotter.application.maintenance.migration import StepTree, steps_from, translated
from promptpotter.application.maintenance.steps import STEPS
from promptpotter.config.paths import long_form
from promptpotter.domain.cycle_state import STANDING_ROUNDS
from promptpotter.domain.records.rounds import _STATED
from promptpotter.domain.round import Round
from promptpotter.domain.strict_model import filed_dump
from promptpotter.infrastructure.store.read_model import Moment, read_line
from promptpotter.infrastructure.store.root import Root
from promptpotter.shared.hashing import stable_hash
Root.from_env(); landing.complete_registries()
TIP, OUT = hasattr(STANDING_ROUNDS.start(), "treatments"), Path(long_form(Path(tempfile.mkdtemp())))
print(promptpotter.__file__, TIP)
def digest(close):
    held = Round(**{n: getattr(close, n) for n in (*_STATED, "optimizer_state")})
    return stable_hash([filed_dump(held, exclude={"at_offset", "sheets"}), close.cells])
def bank(cycle, at, line):
    st = read_line(cycle, STANDING_ROUNDS, moment=Moment(cycle / ".runtime/cycle_events.jsonl", at))
    if (st.submitted if line["submitted"] else st.proposals).get(line["round"]) is None:
        return "displaced"
    return "stands" if TIP or digest(st.rounds[line["round"] - 1]) == line["consumed"] else "STALE"
def last(lines, at):  # The last line a resume could read the bank on: its round's close, or a rewind to it, ends it.
    ends = {"round_closed": lambda x: x["round"] == lines[at]["round"], "round_entered": lambda x: x["rewound"] and x["round"] <= lines[at]["round"]}
    return next((i for i, x in enumerate(lines[at:], at) if x["record_type"] in ends and ends[x["record_type"]](x)), len(lines)) - 1
def named(export):
    doc, ledger = json.loads(export.read_text("utf-8")), export.parent / ".runtime/cycle_events.jsonl"
    held = read_line(export.parent, STANDING_ROUNDS) if TIP and ledger.is_file() else None
    ran = held and held.treatments.get(doc["measurement"]["round"])
    return "NULL" if doc["treatment"] is None else "unchecked" if ran is None else str(held.treatment == ran and doc["treatment"] == json.loads(ran.model_dump_json()))
def read(home):
    seen = collections.Counter(f"export {named(export)}" for export in home.rglob("export.json"))
    for led in home.rglob(".runtime/cycle_events.jsonl"):
        lines = [json.loads(x) for x in led.read_text("utf-8").splitlines()]
        seen.update(f"bank {bank(led.parents[1], last(lines, at), x)}" for at, x in enumerate(lines) if x["record_type"] == "round_proposed")
    return dict(seen)
for src, home in ((Path(leg), OUT / str(n)) for n, leg in enumerate(sys.argv[1:])):
    for p in (p for p in Path(long_form(src)).rglob("*") if p.name in ("cycle_events.jsonl", "export.json", "campaign.json")):
        (to := home / p.relative_to(long_form(src))).parent.mkdir(parents=True, exist_ok=True); shutil.copy(p, to)
    said = [said for _ in range(2 * TIP) for _, said in translated(StepTree(home), STEPS[-1:])]
    print(src.parent.name, *(s.partition("): ")[2] for s in said), read(home), sep="\n   ")
walked = collections.Counter()
for home in sorted(Path("tests/edges/step_homes").iterdir()):
    shutil.copytree(long_form(home), to := OUT / home.name)
    collections.deque(translated(StepTree(to), steps_from(home.name, STEPS[-1].enters, STEPS)), 0); walked.update(read(to))
print("step homes, walked to the tail:", dict(walked))
```

| Line | Base (`8044062e3`) | Tip (a prototype on it) |
|---|---|---|
| the seven legs' banks, each read on the last line a resume could | all stand | all stand; the first walk counts one per bank, the second nothing |
| exports the first walk mends | – | 0, 1, 3, 1, 1, 0, 0 |
| the legs' exports | `unchecked` | every one `True` |
| step homes, walked to the tail | **14 STALE**; 2 exports `unchecked` | **14 stand**; 1 export `True`, 1 `unchecked` (a kept-results delete's); none `NULL` |

## Stop-if
- A choice, a request, a bill or a served read moves on any leg, or a derived value outside § What moves' one leaf per cycle.
- At the tip a bank of a leg or a home reads `displaced`, or an export reads `False` or `NULL`.
- The step's bank count differs from the `round_proposed` lines that reach it, or a second walk counts.
- An L part outside the four; or T, P, SC, a behaviour key, the estimator or a `--digests` line moves.
- A third line files a `RoundClosedRecord` at your base: name it, with whether it can land under a standing bank.

**Never a stop:** the six leaves, the three roots in row 2's old re-test, `optimizer —` on a cycle with no closed round, a
BASELINE raise, `landing_key.json`, and a leg's bank reading STALE **at base** (the script's `digest` drifted from your base's: re-point it).

## The chains after you (same files, no def shared; both chain their `Step` behind yours)
- **e1:** `resume.py::replay_verdict`, `node_context.py`'s closer and parts, the `elects_on` holders in `domain/round.py`,
  `cycle_state.py`, `bench/cycle.py`, `runner/round.py`, `views/render/export.py`. **b2:** `closed_rounds.py::walked_rows`; it waits on
  your first probe.

## Report
As `common.md` says, and: what `export.py` read at base; the probes and the throwaway at base and tip; the L parts; `--digests` at
both; the accepted leaves by cycle. The ledger hunk: row 2 goes, and § R19 and its table line read **DONE** (r19e), 0 rows. One CHANGELOG line: a campaign paused inside a round resumes after an upgrade instead of
forking, and an export names the optimizer that ran the round its prompt was measured in.
**Symptoms, never fixed here:** the deleted repair's words at `bench/held_out.py:161`, `intelligence/earned_blocks.py:107`,
`docs/methods/verdict-resolution.md:167`; `scripts/offline_run.py::digest_names`, "which every `export.json` names", now stale.

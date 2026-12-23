# l4w1b: DONE. An outer row's key holds no label; a resume refuses a row its panel no longer holds

**Base** `c3f35f463` (ancestor of `origin/release/next`, which moved to `c276e84c6` during the run); `origin/main` last commit
Fri Dec 18 12:00:05 2026 +0100. **`arc/l4w1b` = `0b45cbc2f`**, two commits. `wip/l4w1b` holds the same tree under wip commits.

| Link | Commit | `promptpotter/` | tests |
|---|---|---|---|
| 1, l4w1's | `559fa8548` | +102 / -7 | +7 / -9 |
| 2, the refusal | `0b45cbc2f` | +30 / -5 | 0 |

`test_lines` 17540 -> 17538, `test_facts` 239 -> 239: no fact added. `package_lines` 114674 -> 114794: +95 the landing step, +25 the
check, its declaration and its words. Both `BASELINE` rows are set, the reasons in the commit bodies.

**The refusal.** `resolve_resume` asks the connector for each drawn row's entry in the panel this launch opened; a row with none goes
on `ConfigDriftError` as `rows_moved`, named in its words. The lookup is a new declaration, `Connector.panel_entry`: L4 gives
`panel_cell`, dbllmbench `_upstream_question`, each the def its own send already calls. Every other connector's row carries its
whole cell and is never asked.

**Decided in-run: not `Sample.key`.** An L4 key holds the instrument. The `l4-forked-*` legs resume under an edited inner
proposer, which moves the instrument and must fork (read, not run). So the check asks only whether the cell can be measured.

**Proof**
- Smoke outer paused at its origin on base code, landed and resumed by link 2: `config_drift`, all five tasks named, next act
  `mint-campaign`, **0 optimizer and 0 backend requests**.
- Ordinary dataset, 5 rows edited and 2 dropped after the mint: resumes on its drawn bank and runs to its end.
- dbllmbench's lookup on a fake connector: rows dropped or reordered refuse with no optimizer request; a grown panel resumes.
- These ran before the last edit, which only shortens a long query in the message.

**Gate** `--against c3f35f463`, at the tip: 33 checks, 2 red.
- `journeys`: 56 passed, 1 failed, `test_a_waiting_send_names_holds_that_were_open`, red at base.
- `equals-main`: requests moved on seven L4 legs, every derived value unmoved. With campaign ids masked, every moved request is
  byte-equal. nested/l4 4 of 5, l4-authored 4/5, l4-forked-in-walk 8/10, l4-forked-resumed 8/10, l4-pin 4/5,
  l4-renamed-rows 4/5, l4-seat-refused 2/2.

**Digests** equal at base and tip, all six. `behaviour_keys.json` unmoved. **Wipes:** none.

---
# Appendices

## Re-tests
- `kind: Literal["seat"]` in `domain/l4/cells.py`: 1 -> 0. The label's holders: 20 files -> `steps.py` alone. `re-keys them all`: 0.
- Pause an L4 outer, change its tasks' identity, resume: ran and failed every cell -> refuses.

## Hunks to know
- Judge file: `scripts/offline_run.py`, two panel dicts lose `"kind": "seat"` (setup only, the hunk l4w's house rule 2 allows).
- Landing key `b4a64a69a794c846` -> `2be26d1824a08ac7`, one tail `Step`. Link 2 moves no key; it corrects the step's words for a
  standing outer to "resume no more, their rows re-keyed". The step's `did` lines were not printed again on this tip;
  l4w1's report has its walk, and `step-homes` is green here.
- Outside l4w1's Owns: `connectors/{protocol,dbllmbench}.py`, `mint.py`, `spawn.py`'s `CONNECTOR`, `persistence-and-state.md`.
- `CHANGELOG.md` is the lander's. Its line: "A self-optimization dataset lists its inner runs with no `kind:` line. A
  self-optimization campaign started before this version does not resume: start a fresh one. A resume whose panel no longer
  holds a task it drew is refused before anything is sent."

## Rows closed (neither is in the ledger)
- **A label sits in every key.**
- **A resumed cycle's drawn bank is never checked against its roster.**

## Rows to file
- **`ruler.jsonl` is keyed with the pin** (root R19): every re-key strands its rows and moves a fold. Its own chain: a fold and
  a ruler keyed by content, as `partition_bank` ranks. It moves behaviour keys.
- **L4 has no noun of its own for a thing the product names** (the brief's new root; its rows 2 to 4 are l4w's link 2).
- **A resumed L4 outer whose instrument moved files new measurements under the old row key** (`domain/l4/cells.py::PinnedCell.from_pin`
  matches the pin less its `instrument`; `session.py::Launch.bound` keeps the drawn key). Read, not run. Root: the drawn key
  names an instrument the launch no longer runs. It needs a ruling, since the `l4-forked-*` legs want a fork there, not a
  refusal. **Re-test:** pause an L4 outer, edit its inner proposer, resume; no row may file under a key whose instrument is not
  the one that ran.

## Symptoms
- `connectors/dbllmbench.py::_upstream_question` finds a question by its slot, so a reordered panel refuses a resume though it
  holds every question. Root: a lookup by position where the row has content.
- `dbllmbench.py`: an edited `expected` under an unmoved question passes the lookup, so the drawn pin's key would file the new
  verdict. Read, not run. The same root as the third row to file.
- `mint.py::ConfigDriftError` says "revert the edit" also where a landing moved the rows and the operator edited nothing.
- `session.py::Session.record_resolved_run`'s `standing_refusal` may now be near unreachable: a standing roster whose task is gone
  refuses at `resolve_resume` first. Not proven.
- l4w1's other symptoms stand as its report lists them.

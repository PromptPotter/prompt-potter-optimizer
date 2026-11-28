# bb-fold: move N7, one fold of a cycle and everything else a view (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N7**, § 8's rows mapped to N7, and § 10's items naming it. N6 has landed: one store root and
one append door (`infrastructure/ledger.py::append_record`), so a fold reads lines from one place.

**The root.** A cycle's state is folded in more than one place: `ledger_scan.py`, `llm/money_fold.py`,
the round-rebuilding folds, and each projection's own walk. Make ONE pure fold of a cycle, in `domain`
(`CycleState`), and make the dashboard, index, readout, audit and round file views of it.

**Two links:**
1. `Line` carries its scope name; the line algebra and every pure fold move to `domain`.
   `ledger_scan.py` and `llm/money_fold.py` go, and `campaign_store/` flattens.
2. The round-rebuilding folds collapse into `CycleState`, and each written file becomes a view of it.

**Every written file stays byte-identical.** `gate.py --against <BASE> --derived` is the proof: it must
read `derived UNMOVED` for every leg. The fold-snapshot CACHE alone may drop; its kind becomes a
`RETIRED_KINDS` row if its path goes.

**Carry this row** (area 14): "A child's ran-lines differ between two runs of one tree". Its cause is
`live_dashboard.py::LiveDashboardProjection`'s clock-timed debounced write. Make the dashboard a view
written on the run's events, not the wall clock, so two offline runs of one tree trace identical
ran-lines per child. Or name why its root is not N7's.

**Carry this row too** (area 02, bb-store): "The campaign store imports the data-root table to strip a
keepsake". `store/campaign_store/store.py::_keepsake` reads `data_root.py::campaign_row`, an edge that
closes five type cycles and is one `ladder_edges` row. The strip is the table's act, called by the
delete's owner. Re-test: `git grep -n "data_root import" -- promptpotter/infrastructure/store` is empty.

**Keep every moved symbol's name**, as N6 did with `append_record`. About 30 files outside your set
import `ledger_scan` or `money_fold` symbols, among them bb-pass's (`passes.py`, `measurement_log.py`,
`bench/line.py`, `run_phase_control.py`) and bb-launch's (`jobs/{mint,quota,shares}.py`,
`runner/{entry,run_init}.py`, `llm/spend_book.py`, `head_to_head_price.py`). In those files, change import
lines only, so every landing conflict stays an import line, and list them in the commit body.

Owns: § 4 N7's file set, with its tests and docs. Running beside you:
- `bb-pass` (N8) shares two files:
  - `scoring/closed_rounds.py` is yours; it changes only import lines there.
  - `hierarchy.py`'s pair builders are its; the rest of the file is yours.
  Name each shared edit in the commit body.
- `bb-launch` (N10) moves `fork_remainder` and `spend_counts` below `served_dashboard.py`, and the hold
  and spend-book reads in `store/account_spend.py`. The rest of both files is yours, and you land
  first.
- W (the fold's one reader) waits for you.

Done when:
- one function folds a cycle, and `git grep` names its one definition;
- `ledger_scan.py` and `llm/money_fold.py` are gone;
- `--derived` is unmoved for every leg, and equals-main is unmoved;
- the package lines are given against ≈ −670, with `type_cycles` and `ladder_edges`;
- the full gate is green.

# bb-store: move N6, one store root and one append door (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N6**, § 8's rows mapped to N6, and § 10's items naming it. N3 and N4 have landed, so a member
reaches the run only through the contract's face, and the run reads one context (`session.py`).

**The root.** The store has more than one root and more than one append door. `append_record` keeps
its NAME and moves to `infrastructure/ledger.py`, so its call sites change an import line, never a call.
`Stores.declare_ended` and its three siblings move to the campaign store's door. `data_root.py`, the
reuse cache and `heartbeat.py` are re-homed.

**Carry these rows:**
- "`SentSpendBound` is wider than two of its three built-ins need" (area 08). The alias in
  `connectors/protocol.py` takes what all three read.
- "An inner run's spawn is read off the ambient scope" (area 03). If your retype of the connector
  hook hands `bench/node_context.py::BenchTarget._inner_run` the session, the spawn becomes its field
  (no `run_scope().spawn` read, no `scoring_scope.py::session_scope`-built `inner_spawn_of`) and the row
  closes. If not, leave it for N11 and say why.

Owns: § 4 N6's file set, plus the import lines naming `append_record` in the files that call it, and
the tests and docs of those files. `data_root.py` is yours: a row whose path you move keeps its
`Kind`, and a deleted one becomes a `RETIRED_KINDS` row. Running beside you:
- `bb-stop` (N5) and `bb-resolve` (N9) own files that call `append_record`: change only the import line.
- `bb-resolve` owns `store/dataset_access.py`'s callers, and you re-home `dataset_access.py`: move it
  without changing what it answers, so N9's edits land over it.
- `bb-keyset` owns `scripts/offline_run.py`.

No wipe, no re-key: equals-main and `--derived` show nothing moved for any leg, and every digest is
unmoved. N7 waits for you.

Done when:
- one function appends a ledger line, and `git grep` names its one definition;
- the four `Stores.declare_*` doors are the campaign store's;
- the package lines are given against ≈ −100, with `type_cycles` and `ladder_edges`;
- the full gate is green, equals-main and `--derived` are unmoved.

# bb-connectors: Stage 2, infrastructure names no connector (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 9's Connectors row: read-only during a run, the one write is `publish`, and `connectors/protocol.py`
types against the store root. The ladder ranks `connectors/` above `infrastructure/`
(`scripts/gate.py::_LADDER`).

**The root.** Four rightward ladder edges run from infrastructure up into the connectors:
- `infrastructure/backend.py` imports `Connector`, `InProcessRun`, `InProcessWorkload` and `PricedPair`;
- `infrastructure/llm/wallet.py` imports `Connector` (a type);
- `infrastructure/store/dataset_access.py` imports `Connector` and looks a connector up by name
  (`connectors.CONNECTORS.get(...)`, near `:208`).

Two of them are the gate's knot "the store hub reads the connectors". Make the dependency run one way.
What infrastructure needs of a connector is either a type the connectors implement, defined at or below
the store's rank, or a value its caller passes down. Decide per edge, and name the choice and why. Do
not move a file's rank to make an edge vanish; a file changes rank only when what it does belongs
there, and you say why.

Owns: those three files, `connectors/{protocol,__init__}.py`, their callers' import lines, and their
tests and docs. Running beside you:
- `bb-fold` (N7) owns the campaign store and `store/account_spend.py`.
- `bb-launch` (N10) owns `infrastructure/llm/{spend_book,send_pacing}.py` and
  `store/{account_spend,wallet_store}.py`.
- `bb-pass` (N8) owns the pass driver's files.

If a caller you must re-point sits in their sets, change only its import line there and name it in the
commit body. N11 later owns `connectors/promptpotter.py`, and N13 (after W) the protocol's verbs, so keep
each protocol member's meaning unchanged.

No wipe, no re-key: equals-main shows decisions AND requests unmoved for every leg, `--derived` is
unmoved, and every digest is unmoved. If one moves, stop and report it with the leg.

Done when:
- `git grep -nE "promptpotter\.connectors|from promptpotter import connectors" -- promptpotter/infrastructure`
  is empty, and the knot's row in `gate.py` goes;
- `ladder_edges` drops by at least these four, with `type_cycles` and the package lines given;
- equals-main and `--derived` are unmoved for every leg;
- the full gate is green.

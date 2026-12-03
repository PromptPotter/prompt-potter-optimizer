# x24-mergemods: a small module whose concept lives in a sibling joins it

**Never end your turn while a background sub-agent or command is still running:** this session is not woken again,
and the chain stalls. Wait for each one in the foreground.

This chain is mechanical and lands alone. It runs on `958781f03` = release/next after both x24 landings, before PY314.

**Census at the prose refill:** 64 non-empty modules under 60 lines, about 2.0k lines. By directory:
- `domain/` 19;
- `shared/` 9;
- `domain/records/` 7;
- `application/` 6;
- `infrastructure/store/` 5;
- the rest at most 2 each.

Recount it at BASE: `git ls-files 'promptpotter/*.py' | xargs wc -l`, keeping non-empty files under 60 lines.

## The rule: navigation decides, then lines

The operator ruled that readability and navigability outrank lines. A merge is done only where a reader *finds the
code faster* afterwards:
- **Merge** when the small module is a fragment of a concept its sibling names and holds: it is read only, or mainly,
  by that sibling or the sibling's readers, and a reader looking for it would open the sibling first. Example: a
  20-line `X_kinds.py` beside `X.py`.
- **Keep** when its file name is a concept in its own right, such as:
  - a navigation target named in a doc, a CLAUDE.md row or a test file's name;
  - a leaf module that exists to break an import cycle (the ledger and comments say so);
  - a plugin or entry-point surface (`pyproject` entry points);
  - a module on a different `scripts/gate.py::_LADDER` rank from its would-be host.
- **Never:** cross a layer, add a re-export shim (no backward compatibility), or create an import cycle. Probe every
  module in a fresh interpreter, at base and tip.

## Owns

- each merged module and its host;
- every import of a moved name, including string paths: `monkeypatch.setattr("promptpotter.…")`, `importlib`,
  `pyproject` entry points, `__all__`, `mock.patch` targets;
- `scripts/gate.py::_LADDER` and `_LADDER_KNOTS` entries naming a merged file;
- every doc or CLAUDE.md row citing a moved path. `doc-claims` catches these; fix each by the moved symbol, never by
  deleting the citation.

## Proof

- Render every host through `ruff format` before you count.
- Full `python scripts/gate.py` green at the tip. Known flakes: `test_security`'s parallel one and
  `webapp/e2e/cold/launch.spec.ts:34`.
- `offline_run.py --against` BASE's home: decisions and requests UNMOVED on every leg.
- Keys hash code by AST and imports by the names they bind, not by module path, so a merge should not move
  `behaviour_keys.json`. Any move is a finding: name it with its optimizer.
- No on-disk shape moves, so there is no wipe.

**Commit:** one, `refactor: small modules join the sibling that holds their concept`. The body lists each merge as
`a.py → b.py`, the modules kept and why (counted by reason), and `package_lines` old → new. Then
`complexity_ledger.py`: set `BASELINE` to the measured values.

**Push:** `arc/x24-mergemods`. Your **report** (`out/x24-mergemods-report`, at most 250 words) covers:
- the merges and kept modules, by count and reason;
- the +/− by area;
- string paths re-pointed;
- the gate's result;
- any key move;
- Symptoms.

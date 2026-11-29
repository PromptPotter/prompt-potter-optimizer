# wr4-verbs: an act and a read verb name their kind by a domain row (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr4-shared.md`.

**Why (map N12r).** `CommandKind` rows are the one table of what a command is. Two lists still stand beside them:
- an act's kind is a hand Literal in `shared/`;
- a read verb's grammar is written again in the CLI.

**Old code. Account for every item: deleted, or re-homed (where, and why).**
- `shared/errors.py::NextAct.kind`, a hand `Literal` of seven kind strings. It stands outside the command row
  because `shared` cannot import `domain`.
- `domain/command_kinds.py::takes_act`, the import-time check that exists because of that Literal.
- `domain/command_kinds.py::OpenDatasetDraftPayload.dataset_name: str`, where both mint payloads take `DatasetName`.
- `presentation/cli/main.py::_read_verb` and its eight rows, about 210 lines of help strings and `Arg` tuples. They
  repeat each read's name, help and args, because the lazy `--help` imports no `application/` module.

**The collapse.** Two links, one commit each:
1. **An act names its kind by the row.** No kind string stays in `shared/`, and `takes_act` goes with the Literal.
   A malformed draft name is refused at the payload.
2. **A read verb derives whole from its row.** Its grammar (help from the docstring, args from the fields) lives in
   a `domain/`-level table, as `CommandKind`'s did, so the lazy `--help` still imports no `application/` module.
   Read verbs are CLI-only (the entry-point carve-out), so no other surface changes.

Close these rows:
- **`shared/errors.py::NextAct.kind` is a hand Literal of seven kind strings**;
- **A read verb is still written beside its row**.

**Data.** None. Every leg is unmoved. Regenerate the specs and TS types if a served name moves.

**Owns:**
- `shared/errors.py::NextAct`;
- `domain/command_kinds.py`, and the read table beside `ReadKind`;
- `presentation/cli/main.py`;
- the generated specs;
- their tests.

**Done when:**
- every item is accounted for;
- `git grep -nE "Literal\[" -- promptpotter/shared/errors.py` names no command kind;
- a malformed draft name is a 422 (a test);
- a read declared by its row alone answers `--help` with its args (a test);
- `python -m promptpotter --help` imports no `application/` module (the existing lazy-import check);
- every leg is unmoved;
- package lines are measured;
- the full gate is green.

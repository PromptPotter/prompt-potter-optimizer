# x24-qualify: dry run of a module-qualified import convention (MEASURE ONLY, nothing lands)

A desk census at `50ed667cb` found 264 multi-line intra-package `from promptpotter.X import (a, b, c, ...)` blocks
holding 2,154 names and costing 2,418 lines. Importing the module once and qualifying each use would remove most of
them. Some lines come back where a qualified call no longer fits in 120 columns: a readings critique measured ~27% of
the gross lost that way. The operator asked for the **exact number and the look** before deciding. **This chain lands
nothing:** it builds the transform, measures it, proves it sound, and pushes the result for review.

Where this brief and `common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, equals-main, and the ledger.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`) and the
  trailer.

**Base:** `4e10cf744` (release/next tip).

## The transform (`qualify.py`, stdlib `ast` and `tokenize`, kept OUT of the repo)
For each module-level `from promptpotter.<path>.<mod> import (...)` that spans more than one line, including one inside
an `if TYPE_CHECKING:` block:
1. Replace it with `from promptpotter.<path> import <mod>`. If `<mod>` is already bound in that file (a local name, a
   parameter, another import, an attribute target), import `as <mod>_` and report the file.
2. Rewrite every load of each imported name in the file (`ast.Name` at its exact token position) to `<mod>.<name>`.
   This includes annotations, string annotations (rewrite inside the quotes), decorators and default values.
   - A name imported `as` an alias maps from the alias.
   - A name re-exported through `__all__`, or rebound in the file, is a stop for that block: leave the block whole and
     list it.
3. A package `__init__` that re-exports names is not a module to qualify through: import the defining module.
4. Then run `ruff format` and `ruff check --fix` on the touched files (isort merges the new imports).

Leave single-line from-imports alone: they cost no line.

## Measure and prove
- `package_lines` old → new, net and gross: the blocks' lines saved, and the lines regained by wrapping.
- Per layer (domain, application, infrastructure, presentation, connectors, shared) and the 10 files that gain the
  most.
- **Soundness:**
  - `ruff check` is clean (no `F821`/`F401`);
  - `mypy` per the gate (`python scripts/gate.py --only mypy`);
  - `pytest -x -q` on `tests/test_identity.py tests/test_world_edges.py tests/test_scoring.py`;
  - `python scripts/offline_run.py --against` the base home: decisions and requests UNMOVED. Keys will move, since
    the whole AST moves.

  Any red is a finding: name it with its cause.
- **Import cycles:** a module-level `from pkg import mod` executes `pkg/__init__` first. Name any new cycle or import-time
  failure: it is the most likely real cost.

## Push (nothing lands)
- **The transformed tree:** one commit on the base, `HEAD:refs/heads/wip/x24-qualify`.
- **`out/x24-qualify-report`:** the report, `qualify.py`, and three sample diffs (`git diff` of one domain file, one
  application file and one presentation file, chosen as typical, not the best).

**Report** (at most 250 words):
- net and gross lines;
- lines regained by wrapping;
- the per-layer counts;
- blocks left whole, and why;
- alias renames;
- the soundness results;
- new cycles;
- a one-line opinion on readability from the three samples.

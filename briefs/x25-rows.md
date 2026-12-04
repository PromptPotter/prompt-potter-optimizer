# x25-rows: five filed rows and the gate's bootstrap

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Running beside you, do not touch their files:**
- x25-potter: `optimizers/potter/**`;
- x25-limits: money and stores;
- x25-boxlog: `application/jobs/**` and `holders.py`;
- x25-envacct: `home_from_env` readers and the account openers;
- x25-review: `round.py`, `readout.py` and `optimizer_contract.py`.

Each link below names its files. A row is closed by deleting it from `docs/specs/code-debt-cleanup.md` in the same
commit.

## Links, one decision each

1. **The gate bootstraps from the interpreter that is there** (12-04).
   - **Symptom:** under 3.13, `scripts/gate.py` fails to parse (`except A, B:`, PEP 758) before `_reexec_pinned` can
     sync the 3.14 venv. So `python3 scripts/gate.py` on a fresh clone, and the pre-push hook on a desk whose `.venv`
     predates the floor, die with a `SyntaxError` and do not name the floor.
   - **Root:** the bootstrap script must parse under the interpreter that is present before the env exists. Pin
     `scripts/gate.py` (and only what it imports before the re-exec) to an older ruff target with ruff's
     `per-file-target-version`. Its first act under an interpreter below `requires-python` is either the sync, or one
     line naming the floor and the command.
   - **Fact:** `python3.13 -c "import ast,sys; ast.parse(open('scripts/gate.py').read())"` passes, if a 3.13 is on
     the box. If not, use `ast.parse(..., feature_version=(3, 13))` under 3.14.
   - **Files:** `pyproject.toml`'s ruff table and `scripts/gate.py`'s except lines plus its one floor line.
2. **`bench/line.py::line_launches` is a forwarder** (row, § 03): inline it at its two callers
   (`evidence/head_to_head.py`, `head_to_head_price.py`). If its name states a step those callers read better for,
   keep it and close the row as declined, with one line on why.
3. **A backend query's retry answer is implicit** (row, § 08 `_post_until_answered`, `infrastructure/backend.py`):
   each send's answer is one value one call returns, and `_wait_out_outage` takes the outage alone. Requests must
   stay byte-identical.
4. **A keyed word table proves it covers its enum by hand, five times** (row, § 11; `domain/phases.py`,
   `domain/ruler.py`, `shared/worded.py`): `Worded` takes the enum and refuses an incomplete table when it is built.
   `git grep -c "missing rows" -- promptpotter/domain` 5 → 0. If x25-boxlog adds a producer state, your landing
   rebases onto it; leave `PRODUCER_STATE_INFO`'s rows as they are.
5. **`scripts/build_ts_types.py::_computed_return_type`** (a PY314 symptom): pydantic leaves
   `ComputedFieldInfo.return_type` undefined for a forward name.
   - Find out whether a `model_rebuild()` (or annotationlib's evaluation at generation time) defines it.
   - If it does, delete the workaround. The generated TS must stay byte-identical.
   - If not, keep it, and make its docstring name the pydantic behaviour and version.
6. **`cli/first_run.py` beside `application/first_run.py`.** Read both.
   - If the CLI module is an adapter doing more than parse, print and call, move the rule down. CLI-only verbs are
     carved out (CLAUDE.md § entry-point parity).
   - If the two names describe two different things, rename one.
   - If neither applies, close it in one line under Rows to file.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- `gate.py --changed` per link; the full gate once at the tip.
- No wipe, and no served move except where a link names one.

**Push:** `arc/x25-rows`. Your **report** (`out/x25-rows-report`, at most 200 words) covers:
- each link, as done or declined with a reason, and +/−;
- the bootstrap fact;
- the gate's result;
- Rows to file;
- Symptoms.

# ra1: what an account shows, and to whom

Base `f8de4a29a` (`origin/wip/ln21`); origin/main is dated Fri Dec 18 12:00:05 2026 +0100. Tip `arc/ra1` = `4279d39`. Five findings, five fixed.

1. **A trail by email** (`e857c76`): the read's row carries no `email`, so no route and no host tool does. The terminal's `trail` verb asks it itself, as the bot's relay runs it. `GET /auth/trail?email=` now ignores the word and answers the caller's own trail.
2. **A refused preview filed a line** (`4d3deb1`): `deps.py::asks_read` tells a read by its route's kind, not its HTTP method; a refused read files nothing.
3. **A delegate's bare trail** (`ff936a1`): `tenant_trail` keeps the lines whoever asks acted.
4. **The MLflow address in a fault** (`1cea954`): `fault_line` gives a client's error by class or HTTP status; the setting is a `SecretStr`.
5. **The host's first sign-in during a terminal run** (`4279d39`): refused as `box_held`, opening nothing; signing in after the run claims the terminal's tree.

**Sweep.** Fixed inside 4: the trace sender's own errors named paths, and now name none. No other read found covering more people than its caller may see (application/ uses of `identity.host` and `acting_principal`, by reading). `record_refusal` has two callers, both covered.

## Scratch script, base then tip
- 1: `200`, the other person's account and lines; row words `['email']` → `200`, the caller's own account; `[]`
- 2 (three refused previews, lines filed): `(0, 3)` → `(0, 0)`; guard, a refused command is still filed: `(422, 3, 4)` → `(422, 0, 1)`
- 3: owner's `account_created`, `signed_in`, and its own `signed_in` → its own `signed_in` alone; guard, the owner reads all three
- 4: `MlflowException: API request to https://ops:s3cr3t-pass@mlflow.example/api failed...` → `MlflowException, from ConnectionError`; setting prints `SecretStr('**********')`
- 5: `SignedIn`, dirs `[33907f9e7e2064e5, default]`, then `both ... exist: merge or remove one` → `SignInRefused`, `['default']`, `box_held`, then claims
- Limits: 5's held cycle was patched in; 4 tested `fault_line` with a stand-in exception (mlflow not installed); 2 counted lines, the browser's loop was not run.

## Proof
- Tip gate `--py --web --against f8de4a29a`: 32 checks, **1 red, `surface-ledger`**: `package_lines` 111208, its limit 110992. The base is over it too (111188). 10 of the 32 were cached green.
- Per commit `--changed`: the first four had `surface-ledger` as their one red. The fifth had a cheap subset, then the tip gate.
- equals-main: every world UNMOVED. `--digests`: `treatment:` moved for capo, capo-pobb, gepa, potter; levi and `estimator` did not. **Not from these fixes**: the base's `behaviour_keys.json` was stale, and remade on the untouched base it gives the same file and digests as the tip.
- Package lines +20 net (ledger row), the fixes' own substance; no paying deletion found. `test_lines` 16926, `test_facts` 230, both unmoved; no fact added.
- Generated files were behind the base's code, so their hunks in `e857c76` hold more than this change's.

## Shared defs touched
`deps.py::_drawn`, `asks_read` (new) · `trace_viewers.py` (`Langfuse.send`, `Mlflow.opened`) · `cli/main.py::ReadVerb`, `READ_VERBS`, `read_verb` · `reads.py::cmd_trail` (new) · `answers.py::trail` · `read_inputs.py::TrailInput`

## Decided in-run
- A read that breaks (5xx) files no line either; the server log holds it.
- 5 applies to any refused claim while the host has no account, not a held cycle alone.

## Rows to file
- One row for the lander, told apart.
- A POST read over the body bound is refused before a route matches, so it still files a line (`main.py::_bank_refusal`).

## Scenarios wanted
A refused preview files nothing; a delegate's trail holds its own lines alone; a first sign-in under a held cycle, then after it.

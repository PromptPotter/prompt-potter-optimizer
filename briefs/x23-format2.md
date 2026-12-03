# x23-format2: the tracer vouches a one-line code object, then one ruff reflow at 120 columns

`x23-format` stopped at its step 6, correctly: the reflow moved `potter`'s behaviour key (6fd000378cdb641e →
9d8e723b9bfe4fc4) with decisions and requests identical. Its report (`git show origin/out/x23-format-report:report.md`)
found the root. `potter/couplings.py::_unread` runs at import, outside the trace, and returns a lambda the run calls.
At base the lambda's body sat on its own line, filed a LINE event and vouched the `return`. Reflowed onto one line,
the body files no LINE event, because PEP 669 fires no LINE for a body on its RESUME line. So
`scripts/offline_run.py::traced` cannot see a one-line code object that ran. Fix that first; then the reflow is
inert.

Where this brief and `common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, and the landing-owned file list. This chain
  is its own landing: it regenerates `promptpotter/assets/behaviour_keys.json` and edits `BASELINE`.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`) and
  the trailer.

**Base:** `6b976daafc510e110d53683d6469dd65a6839f14` (release/next tip). No other chain is in flight.

## Link 1: `fix(offline): a code object that starts vouches its first line`
- In `traced`, also register `monitoring.events.PY_START`. Its callback files `code.co_firstlineno` for package
  code the same way `line` files a line, and returns `DISABLE`. One `set_events` mask covers both events, and both
  callbacks are unregistered in the `finally`. Do the root, not a special case for lambdas.
- Why it is sound: the only statements this newly vouches are non-def statements inside a function body that hold a
  code object which started. The statement must have run for that code object to start. A def's own line keys by
  its header whatever `ran` holds (`_unvouched`'s FunctionDef branch), so it is untouched.
- Regenerate the keys (`python scripts/gate.py --only offline-run` names the regeneration command when keys
  differ). **Decisions and requests per leg UNMOVED.** Behaviour keys may move once: name each optimizer's
  old → new, and name each statement that changed between vouched and unvouched (diff `unrun()` at base and tip for
  every optimizer). A statement that becomes vouched for any reason other than a started code object inside it is
  a stop. Report it and push nothing.
- Prove the root: in `_unread`'s file at base, join that lambda onto one line in a scratch copy (never committed).
  Show that the key at link 1 is unmoved by the join.

## Link 2: `style: one ruff format at 120 columns, no magic trailing comma`
Do `x23-format`'s steps 1–6 exactly (`git show origin/brief/wave-5:briefs/x23-format.md`), on top of link 1. Step 6
now compares against link 1's keys, and **no key may move**. The one AST change allowed: lint's SIM108 fires at
`shared/composite.py:155` once the ternary fits. **Apply the rewrite, no `# noqa`.** `shared/` sits outside every
behaviour key. Name it in the body as the one AST change. Everything else in that brief holds: the
generated-file choices (`served_contract.py` needs no exclude), the probes, `BASELINE`, the commit body naming the
replayable commands, and "no AST change but the one named: behaviour keys unmoved". Also check the non-`.py` diff:
only `pyproject.toml`, probes and generated files may change. A reformatted `.ipynb` is a finding: exclude it.

**Proof at the tip, once:** the full `python scripts/gate.py`, green, or exactly what is red and why. Known flakes:
the parallel `test_security` one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x23-format2` (two commits on the base). Never push `release/next`.

**Report** (`out/x23-format2-report`, at most 250 words):
- both commits;
- link 1's key moves, each with its newly vouched statements;
- the scratch-join proof;
- link 2's lines changed and `package_lines` old → new, with tests and scripts separately;
- the SIM108 change;
- the gate's result.

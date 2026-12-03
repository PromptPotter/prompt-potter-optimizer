# x24-rewrap: prose still wrapped at 100 columns refills to 120

The 120-column reflow (`style: one ruff format at 120 columns ...`) moved code only. Prose is still wrapped at 100
columns: string concatenations, docstrings and comment blocks. A width model, not a dry run, put the gain near
−1,000 package lines. **Your first job is the measured number.** This is one mechanical commit, like the reflow, and
it is its own landing.

Where this brief and `common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, the per-link shrink count, digests at base, and the landing-owned file list. This chain
  regenerates the generated files and `promptpotter/assets/behaviour_keys.json`, and edits `BASELINE`.
- **Still bind:** BASE FIRST, ENV FIRST, ECONOMY, the Windows rule, Git (no PR, no force-push, no `--no-verify`; push
  `wip/x24-rewrap` after every commit) and the trailer.

**Base:** `50ed667cb8e35a5ec02ebb0a75b5077105b93e71` (`arc/x23-land3`, the MERGE landing). No other chain is in flight; nothing else may start until
this lands.

## The tool
Write one script, `rewrap.py`. Keep it OUT of the repo: push it on the report branch, so the commit can be replayed on
a straggler. Use stdlib only (`tokenize`, `ast`, `textwrap`). It refills to 120 columns at the token's own indent, in
`promptpotter/` only:
1. **Adjacent string literals:** two or more STRING tokens joined implicitly across lines, including inside
   `Field(description=...)` and the arguments of an error. Refill the pieces so the joined value is byte-identical.
   - Split only at a space, and keep the space on the piece it ended.
   - Keep each piece's prefix: an f-string piece stays an f-string, and `{…}` is never split.
   - Keep the quote style.
2. **Comment blocks:** consecutive full-line `#` comments at one indent. Refill paragraph by paragraph.
   - Never touch a line that starts with `#` plus two or more spaces (indented, so a code example or a list).
   - Never touch a `# noqa`, `# type:`, `# pragma`, `# fmt:` or `#:` line.
   - Never touch a trailing comment.
3. **Docstrings:** refill paragraph by paragraph.
   - Leave these alone: a line indented beyond the docstring's own indent, a line starting with `-`, `*`, `+`, `|`,
     a digit followed by `.` or `)`, or `>>>`, a line inside a fenced or `::` block, and a line ending with `::`.
   - Keep a blank line wherever one is.

**Never touch text that reaches an LLM or a client model as a tool description:**
- every docstring and description in a request model: a command payload in `command_payloads.py`, a read's params in
  `read_params.py`, and any model a door hands to MCP as an input schema (`host_surface.py`);
- every string in the optimizer packages (`application/optimizers/**`) and in the prompt-building modules they
  import;
- every `*.md`/`*.txt`/`*.yaml` asset.

When in doubt whether a string reaches an LLM, leave it, and list it in the report.

## Proof
- **Concatenations and comments:** `ast.dump` (no positions) is identical for every changed `.py` file whose only
  changes are of these two kinds. Write the check into the script, or use a copy of the one below.
- **Docstrings:** each changed docstring equals its base after collapsing runs of whitespace to one space. Nothing
  else in that file's AST moves.
- **Offline run:** `python scripts/offline_run.py --against` the base home. Decisions, requests, backend cells, bills
  and filed answers are UNMOVED on every leg of every optimizer, and the digests are unchanged.
  - Behaviour keys may move, because a docstring sits in a def's AST. Regenerate them and name each optimizer's
    old → new.
  - A moved digest is a stop: report it and push nothing.
- **Regenerate, never hand-edit:**
  - `python scripts/build_specs.py`, `python scripts/gate.py --only ts-types`;
  - the served contract;
  - the landing key if it moves (a docstring is a schema `description`, so the rates-cache `$defs` may move: name
    it).
- Run `ruff format` and `ruff check` at the end: the refill must leave both clean, with no new `E501`.

An `ast.dump` checker you may copy:
```python
import ast, subprocess, sys
repo, old, new = sys.argv[1:4]
git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, check=True).stdout
for path in git("diff", "--name-only", old, new, "--", "promptpotter").decode().split():
    if path.endswith(".py"):
        same = ast.dump(ast.parse(git("show", f"{old}:{path}"))) == ast.dump(ast.parse(git("show", f"{new}:{path}")))
        print("same" if same else "DIFFERS", path)
```

## Measure, then commit
Count, per kind (concatenations, comments, docstrings), the files touched and the lines removed. Report
`package_lines` old → new.
- If the net is under −300, push the commit and the report anyway: the number is the finding.
- Set `BASELINE` from `python scripts/complexity_ledger.py`.

`python scripts/gate.py --changed` green, then ONE commit: `style: prose refilled at 120 columns`. Body:
- the per-kind counts;
- `package_lines` old → new;
- the replay command (`python rewrap.py` from the report branch, then the regenerations);
- "AST equal but docstring whitespace; digests unmoved"; each key old → new.

**Proof at the tip, once:** the full `python scripts/gate.py` green, or exactly what is red and why. Known flakes:
`test_security`'s parallel one and `webapp/e2e/cold/launch.spec.ts:34`.

**Push:** `HEAD:refs/heads/arc/x24-rewrap` (one commit on the base). Push the report and `rewrap.py` as
`out/x24-rewrap-report`. Never push `release/next`.

**Report** (at most 250 words):
- the commit;
- the per-kind counts;
- `package_lines` old → new;
- key moves;
- each string you left because it may reach an LLM;
- any file the AST check refused, and why;
- the gate's result.

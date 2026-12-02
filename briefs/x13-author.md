# x13-author: a refused input names its author

BASE: `origin/release/next` at its tip when you start (it carries x13-form, `703ebaedc`). SPEC: this brief, the
`docs/specs/code-debt-cleanup.md` § 03 row **"A refused input names no author"** (read it in full at BASE), and
`common.md`.

## Why
`shared/errors.py::PayloadInvalidError` carries nothing that says whose input was refused: the operator's (a
config, a draft, an origin.yaml, a fork's edit) or an optimizer's output (an L1 variant, a proposal, a wire
reply). So the stop `INPUT_REFUSED` says it cannot tell, and an operator reads "your input was refused" for an
optimizer's bad output. x13-stop measured the shape: no module under `optimizers/`, `runner/`, `variation/` or
`bench/` raises or catches it (`bench/fork.py`'s raises are the operator's). Its raises sit in 41 files of
shared readers, so no single member-step boundary knows the author. The root is a census by author, not one stamp.

## The decision (yours to make from the census, stated with evidence)
- **Fact**: a refusal says whose input it refused.
- **Owner**: the error's type. Either `PayloadInvalidError` carries a required, typed author (a closed set, e.g.
  `operator` | `optimizer` | `provider`, from your census), or the refusals split into types by author. Pick the
  shape the census supports: a required field no raise site can omit, never a default.
- **Readers**: `INPUT_REFUSED`'s words and next acts (`domain/phases.py`, `run_stop.py`), the served stop, and
  every door that words it. An optimizer's refusal reads as the optimizer's, with the act that fits it (not "fix
  your input").

## Owns
`shared/errors.py::PayloadInvalidError` and every raise and catch site: `git grep -nE
"PayloadInvalidError\("` at BASE (re-run it; the number was 41 files at `b01298c65`). Also `INPUT_REFUSED` and
every reader of the stop's words. Edit only the raise line itself (and what it imports) in files outside
`shared/`, `domain/phases.py` and `application/run_stop.py`. Another chain, the integrator's, rebases over
`infrastructure/llm/spend_book.py`, `jobs/*`, `domain/money_fold.py` and `domain/strict_model.py`; keep your edits
there to the raise line.

## Done when
- Fact tests, red at BASE (show each) and green at your tip:
  - an optimizer's refused output reads as the optimizer's in the stop's words and served stop;
  - an operator's refused input reads as the operator's.
- Every raise site names its author (a census table in the report: file, def, author, why), and none is defaulted.
- The § 03 row is deleted from `code-debt-cleanup.md`.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named; digests and behaviour keys old -> new.
- `package_lines` against BASE (+/-).
- Wipes are named, and so is the landing key's move.

"All checks green" alone is not done. Not yours: `CHANGELOG.md`, the `complexity_ledger.py` BASELINE. Public repo:
no box or desk ids. NO backward compatibility, NO migration, NO reader of two shapes.
Push `arc/x13-author` and the report as `out/x13-author-report`. The report lists rows closed, rows to file and
symptoms (`file::def`), each with its suspected root.

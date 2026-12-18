# ev0: one expression language holds every shipped grade, the judge and the three bars, proven on banked legs before anything is built

You are chain **ev0**. Your brief is `briefs/ev0-one-language-holds-every-shipped-grade-judge-and-bar-proven-on-banked-legs.md`:
read it whole with `git show origin/brief/wave-5:briefs/ev0-one-language-holds-every-shipped-grade-judge-and-bar-proven-on-banked-legs.md`,
beside `briefs/common.md` and `briefs/evaluator-root-plan.md` (§ 2 the language, § 6 the chain). Where the brief and
this stub differ, the brief wins.

- **Model: Opus. BASE: `origin/release/next` at claim** (record its sha after a fresh fetch; `906c28cbb` = v0.9.2 at
  publish). Every `<BASE>` in the brief is that sha.
- **What it is:** link 0 of the evaluator root, a proof. One throwaway script, three checks, three verdict lines. It
  lands nothing.
- **Read-only on the tree:** no hunk under `promptpotter/`, `scripts/`, `tests/`, `docs/` or `webapp/`. No `arc/ev0`,
  no `wip/ev0`. `common.md`'s arc push, shrink rule, proof-at-the-tip and census do not apply.
- **The three checks:** (1) both shipped scoring blocks grade a banked sheet bit-equal; (2) the simpleqa judge
  written as an expression re-derives the judged leg's verdicts from its filed replies with zero sends; (3) GEPA's
  bar, CAPO's cut and the sign-test crown, each one line over generic functions, reproduce a banked round. **If any of
  the three in check 3 is not one line, stop:** that is `CHECK 3: FAIL`, and the grammar is never widened to fit.
- **Verdict lines, exact:** `report.md` opens with `CHECK 1: PASS`, `CHECK 2: PASS`, `CHECK 3: PASS` (or
  `CHECK n: FAIL <one sentence>`), each alone on its line, each written only once its check has run. Chain eva is
  gated on `grep -cE "^CHECK [123]: PASS$"` printing 3.
- **WAITS-ON and NOT LANDED:** the brief's tables, checked at your base. Any guard false: stop, build nothing.
- **Runs beside:** anything; it edits no file.
- **Keys:** none can move. Print `--digests` once at base.
- **Push:** `out/ev0-report` only (`report.md`, `ev0/proof.py`, `ev0/printed.txt`), after every commit and at least
  every ~20 minutes. Push nothing else. No paid call: a reply check 2 cannot find is a FAIL, never a send.

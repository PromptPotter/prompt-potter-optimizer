# r0-round: round 0 walks the round walk, its differences as values (cloud · Opus)

**Binding.** `briefs/common.md` and `briefs/bb-shared.md` bind you, except for their BASE. **BASE is
`origin/base/w-whole` at `3c3fde9bb`**, which is all of W: main, #82's series, then W's four commits. Run the
ancestor check against that commit and report it. Start by reading `git log -6 3c3fde9bb`; every name those
messages use is current.

**The operator's decision (2026-11-29). It is settled, not a question.** Round 0 is a round. The origin
differs from a candidate round in values, never in its own code path:
- its sample is the whole dataset;
- it has one arm, so nothing races;
- it has no parent.

w-rounds2 refuted an earlier try because it walked round 0 through the round walk as-is. That moved every
decision: the walk assumes about 20 samples, a CAPO race and a parent to compare against. So make those three
assumptions **values the walk reads**, not branches beside it: the sample size, whether the arms race, and the
parent comparison. Then round 0 passes its own values through the same walk.

**Delete these.** Round 0's own path at BASE is:
- `runner/loop.py::open_origin_round`, `walk_round_zero` and `bench_line_origin`;
- `runner/round.py::emit_origin_round`;
- their callers in `origin.py`, `runner/entry.py`, `runner/measure.py` and `tests/factories.py`.

The bench pass, the origin gate, the noise floor and the criterion lock stay as steps, and each reads the
round's values. Before you edit, measure the lines of the path you delete. Your line figure is that number
minus what the walk gains. **You are done only when you meet it.** If you find yourself moving code into a
new function instead of deleting it, stop and report the design instead. Do not file the deletion as a row.

**Identity.**
- The origin's sample, its scores and its charges are unchanged on every offline leg. Every candidate
  round's decisions and requests are unchanged too.
- One re-key is allowed: the behaviour keys of members that bind a renamed or deleted name. Name each one.
- A RUN reshape is allowed only if the round 0 record itself must change. Name the kind.
- No SURVIVOR moves.

**Owns:** `runner/loop.py`, `runner/round.py`, `runner/measure.py`, `application/origin.py`, `runner/entry.py`'s
origin call, the round walk it joins (`scoring/walk.py` and `scoring/turns.py`, the values only), and
`tests/factories.py`.

**Done when:**
- `git grep -nE "def (open_origin_round|walk_round_zero|bench_line_origin|emit_origin_round)\b" -- promptpotter`
  is empty;
- `offline_run.py --against` a base home at BASE shows every decision and request unmoved, apart from what
  you name and attribute;
- package lines are measured against your line figure;
- the full gate is green.

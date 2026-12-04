# x27-seat report

Base `a488437e0` (ancestor of `origin/release/next`); `origin/main` last commit Thu Dec 3 16:18:56 2026 +0100.
Arc `arc/x27-seat` = `b5ea3d335`, one link.

**Links:** `b5ea3d335` fix(manifest): under author, open no round on a member nothing reads: +45/−16 in all, `promptpotter/` +25/−5 (net +20, `package_lines` ceiling raised 100095 → 100115, reason in the commit body: the rule's own substance).

**The rule as written** (`optimizer_manifest.py::_openers_read`, applied in `_round_plan` under `author` only): an opener (an adapter, the controller) walks only where a member walking beside it reads what it, or a member it fires (`_fires`, now shared with `_edges_of`), writes; a fixed point over `reads`/`writes`, no node names. `off`/`review` are untouched.

**What `escalation` keeps under `author`:** nothing. Terminate, rebase and re-elect are all its fired L2/L3 layers' replies, and its own `OPTIMIZER_EXHAUSTED` stop counts L3 asks that would fire L3; the bench's boundary stops (`standing_tripped`) still bind.

**Facts:** `test_scoring.py::test_an_authored_round_measures_the_operators_arm_and_asks_no_proposer` now asserts zero optimizer requests: red at base (l1_critique called), green at tip, arm measured and elected. `test_identity.py::test_under_author_no_round_opens_on_a_member_whose_writes_nothing_walking_reads`: off/review open on `l1_critique` + `escalation`, author on none.

**Gate:** full `gate.py` green, 31 checks. Equals-main: 59/59 legs UNMOVED (decisions, requests, derived), for every optimizer; no leg runs `author`. Digests unmoved (potter `a84f8bd9db28050e`, all others equal). No on-disk shape moved; nothing wiped.

**Rows to file:** none.

**Symptoms:** `optimizer_manifest.py::_walk` still closes L2/L3 as "reached" under `author` though no walked member fires them (harmless now; the closure reads the static roster, not the walk). `runner/round.py:351` reads `walk.walked[2]`, a tuple index a reader must decode (suspected root: `RoundWalk.walked` returns a 3-tuple).

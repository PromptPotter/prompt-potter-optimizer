# s-scorer-presets: a scorer is a registered member that declares its whole contract, and every reader asks it

**BASE:** `469c355ab` (release/next). `common.md` binds you; where it differs, this brief wins.
**SPEC:** issue #102 and the ledger row "A scorer is a tuple in code that each reader re-rules" (§ 04). Its "Held"
line is lifted: the roadmap (12-09) puts this chain beside the spine. Delete the row when you close it. Run data is
wiped, not migrated (operator, 2026-12-09).

**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

**THE BAR:** readability and navigability outrank lines. Ship the root, never the patch.

## Why

Optimizers are presets: registered members a third party ships with no edit here (decisions § 0007). Scorers are
not: `formula/matchers.py::MATCHERS` is a dict literal, and `Matcher` declares no gold it grades, no label policy and
no reading of its own answer forms. So five readers each keep a rule of their own (the row lists them), and an origin
whose hits and misses fall back alike halts on a "format failure".

## Links (one commit each; census first, then at most four)

1. **The registry.** `MATCHERS` becomes a `Registry` as `scoring/judges/registry.py::JUDGES` and
   `connectors/__init__.py::CONNECTORS` are. A member declares: the gold shape it grades; the reply form it asks;
   whether it reads one of a closed label set; which of its answer forms are its own readings; its field verdicts; the
   grader it ports, with each departure (`gsm8k_match`, `math_match`, `meeting_plan_match`, … state their source).
   Every reader today (`draft_build.py`, `evaluators.py`, `formula/compiler.py`, `matchers.py`, and
   `optimizers/potter/dispatch/injections/catalogues.py`) asks the registry.
2. **The readers ask it.** The install default (`assets/datasets/defaults.yaml`) and the check-in draft the member
   whose gold fits the bank and say why (an object gold → `fields_match`); `pipeline_resolve.py::Resolution.labels`
   enumerates for a label reader alone; `round_health.py::OriginReading.out_of_form` blames the form only where the
   form parts misses from hits; the landing proves a definition against the declaration (the origin proof and the
   step that re-derives the form off `matcher_of`, which raises a bare `SyntaxError` on a formula it cannot parse).

Probes (#102's done-when): `git grep -nE "MATCHERS\[|sorted\(MATCHERS\)" promptpotter` hits the registry alone; an
upload whose gold is a JSON object drafts `fields_match` with no edit; an origin whose hits and misses fall back alike
passes the origin gate on form.

## Keys
`catalogues.py` is potter's: potter's digest must not move, and no L4 seat's reply form may change (the seats grade
`label_match`; seat C0s and an authored round are banked on this pin). If either would move, stop that link and
report what moves it. Offline legs may move only where the origin gate's rule changes: name each moved leg and why.

## Owns
`application/scoring/formula/` (`matchers.py`, `compiler.py`), `scoring/evaluators.py`, `datasets/draft_build.py`,
`assets/datasets/defaults.yaml`, `pipeline_resolve.py` (`Resolution.labels` only), `round_health.py`
(`OriginReading`), `optimizers/potter/dispatch/injections/catalogues.py` (its one read), the landing's origin proof
and form step in `maintenance/`, the check-in's scorer offer, their tests and docs (`docs/concepts/` scoring pages),
the row above.
**Shared with s1-store-walk and s0b-wake:** `tests/test_security.py`, `tests/test_identity.py`: edit only the facts
your links move. Never touch `infrastructure/store/`, `store/io.py`, `application/inner/`,
`application/scoring/turns.py` or `walk.py`, `research/datasets/`, `assets/behaviour_keys.json`.

## Proof
- Each probe. `gate.py --changed` per link; the full gate once at the tip.
- `offline_run.py --against` BASE's home: decisions and requests UNMOVED except legs named under Keys; potter's
  digest unmoved.
- Print each L4 pin seat's `source_pin.instrument` at the tip as `y1-rows` did; it must equal BASE's (`4e2f1338`,
  `b4b90f06`, `e8f1a160`, `a8b76b25`, `991b6190`).

**Push:** `arc/s-scorer-presets`. **Report** (`out/s-scorer-presets-report`, at most 400 words): links as +/−; each
probe before and after; the seat instrument print; moved legs; gate; Rows closed; Rows to file; Symptoms.

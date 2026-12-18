# evj: every shipped judge has a banked verdict a leg replays, and one leg's decisions read a verdict and replay it

You are chain **evj**. Your brief is `briefs/evj-every-shipped-judge-has-a-banked-verdict-a-leg-replays.md`: read it
whole with `git show origin/brief/wave-5:briefs/evj-every-shipped-judge-has-a-banked-verdict-a-leg-replays.md`, beside
`briefs/common.md` and `briefs/evaluator-root-plan.md` (§ 4 "evj", D18). Where the brief and this stub differ, the
brief wins.

- **Model: Opus. BASE: `origin/release/next` at claim** (record its sha after a fresh fetch; `b3c08fa44` at publish,
  evd landed). Every `<BASE>` in the brief is that sha. It waits on no chain.
- **You are the HOLDOUT's author**: legs, world doors and one rule's skip. Nothing under `promptpotter/`, `webapp/`,
  `examples/`, `docs/`, nor `CHANGELOG.md`, `scripts/gate.py`, `scripts/gatehouse/`, `scripts/leg_store.py`.
  common.md's "the holdout is not yours" is for code chains; the brief overrides it for you.
- **Two legs, one link:**
  - `potter/every-judge`: the four shipped judges as their own terms on one campaign (`SHIPPED_JUDGES`, spelled
    `SIMPLEQA, SEALQA, EVIDENCE_RETRIEVAL, ANSWER_GROUNDING`), graders answering `("A", "B", "C", "not A, so C")` by
    request (`--varied-grades`), rows answered padded, blank or empty (`--varied-answers`), and rows carrying short
    turns, long turns past the 6000 tail, or no trace (`--varied-traces`).
  - `potter/graded-fitness-resumed`: `per_sample: graded` (the `simpleqa` term), graders varied, paused inside round
    1's walk (`walked`, `--pause-in-walk=2`) and resumed, so a judged cell replays off its archive row and the
    closed rounds re-grade off their banked verdicts.
- **Trialled once by hand at brief time ($0, both legs green and equal across two builds); your first step is still
  the trial** on your own code. Build each leg alone, twice, in scratch workspaces with the brief's inline harness,
  before the gate. **Only the brief's seven Stops stop you**; every other reading is reported beside its § Expected.
- **No new test.** A leg is not a test: no `Invariant`, no fact. A grader the world never asked fails its leg through
  `off_script` (a leg premise). **One journey hunk, known at brief time:** `served_leg.py::no_bank_row_outside_the_fence`
  skips every shipped judge's grader, not `simpleqa`'s alone, since the three others quote the question unfenced.
  Any other rule or fact red on a new leg is a stop: name it; do not edit it.
- **The holdout lane, serial:** r29c′ link 1 · **evj** · B1's lander patch · … · r19d last, before F. **`scripts/
  offline_world.py` is a serial file:** evj's grader door first, then r16h's web node (`r16h-holdout.patch`), then
  r24g (`served_reads`, `:1424`). r16h's patch also edits `offline_run.py::Knobs.world` (`:933-938`) and
  `FakeBackend.__init__` (`:853-869`); your anchors stay clear of both, so `git apply --check` of r16h's and r21d's
  patches passes on your tip.
- **Defs, so the holdout lane can order patches** (lines at `b3c08fa44`):
  - `scripts/offline_run.py`: imports `:181-182` (abut B1's `:181` patch; B1 is re-cut after you), constants after
    `CAPPED_GRADED` (`:346`), `Knobs` fields after `graded` (`:882-884`), `__post_init__` (`:886`), `config`
    (`:901-915`), `world` at its `grading` lines (`:927-928`) alone, never `:933-938` (r16h's), two rows appended
    last in `potter_legs` (after `:3942`). Not `run_one`,
    `leg_flags`, `run_child_leg`, `unrun`, `_unvouched`, `_bound` (r19d's), `BENCH` (evd's).
  - `scripts/offline_world.py`: one constant beside `:78-79`; `ByCallIdentity.__init__` (`:527-528`), `grading`
    (`:550-556`), `__call__` at `:584` alone, `off_script` (`:612-620`); `FakeBackend.__init__` after `self.nodes`
    (`:871`), one new method `read_apart`, and one added line in `matches` after `:1006`. Not `matches`' interrupt (`:950-953`,
    r29c′'s), its web dict (`:992-994`, r16h's), `respond`, `_priced` or `openrouter_endpoints` (r21d's), or any import.
  - `tests/journeys/served_leg.py`: the `offline_run` import block (`:20-73`), `:84` deleted, `:1964-1977`.
- **WAITS-ON and NOT LANDED:** the brief's tables, checked at your base. Any guard false: stop, build nothing.
- **Keys:** none moves. L, SC, T untouched; `--digests` and `behaviour_keys.json` unchanged; **`WORLD` stays `"5"`**.
  Under `gate.py --py --web --against <BASE>`: every existing leg `UNMOVED; derived UNMOVED` (`potter/capped-graded`
  still answers `"A"`), the two new legs `new leg`; `capo/interrupted` may read a moved `cached` until r29c′ link 1
  lands (named, not yours).
- **Paid stop-if:** if a grounding verdict needs a real reply, spend nothing and stop that leg only: report the
  provider, model, send count and price, drop `potter/every-judge` and land `potter/graded-fitness-resumed`. B1 then
  proceeds on `simpleqa`'s legs, and ev1's check B reads a real home copy's cached replies. The brief-time trial
  found it does not fire.
- **Push:** `wip/evj` after every commit and a `wip:` commit at least every ~20 minutes, then `arc/evj`. **Report:**
  `out/evj-report`, opening with the brief's checklist; the `offline-run.md` rows and ev1's census lines ride it.
  Push nothing else. No paid call, no installs, no xdist, no WSL gate.

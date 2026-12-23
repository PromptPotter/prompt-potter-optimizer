# of1: the offline world answers a request as a provider would

You are chain **of1**. Root **R29**, with R33's two holdout rows. Read `common.md` and `wave-6.md` (`git show origin/brief/wave-5:briefs/<file>`), then `docs/specs/code-debt-cleanup.md` § R29, § R33 and
`docs/developer/offline-run.md` at your base. This stub wins over all.

- **Model: Opus. BASE: `9ad6245bf`** (`origin/wip/ln10`): `git fetch origin wip/ln10 && git checkout -B arc/of1 9ad6245bf`.
- **Why now:** L4 is debugged tonight against this world. A leg that decides by script, not by lever, hides a real fault and shows a false one.
- **The end state:** a scripted reply is a function of what the request asks. It names no asker, counts no sends, and does not hash the prompt's wording. Close these rows, one commit each:
  1. "The offline world's reply names its asker" and "A replayed send does not advance the offline world's turn": both are `offline_world.py::ByCallIdentity`; a turn is the round the request names.
  2. "The scripted backend's answers hash the prompt's wording" (`FakeBackend.matches`): an answer is drawn by what the prompt decides. State in the report how the world knows that.
  3. "Holdout: no invariant judges a lever arm": the invariant reads each submitted overlay against its inner run's filed manifest. Show it red by dropping the `paired_election` edit at spawn.
  4. "No leg runs sibling seats in two orders"; "No offline leg walks an L1-refused arm"; "Holdout: no L4 leg's inner run fires L2"; "The world's comment on a retyped citation is stale".
- **Decisions of every leg may move once, by the script alone.** After commit 2, prove by a throwaway edit that a reworded reply form leaves every leg's decisions UNMOVED under `--against`.
- **Files:** `scripts/offline_world.py`, `scripts/offline_run.py`, `scripts/gatehouse/`, `tests/world.py`, `tests/journeys/`, the two docs. `promptpotter/` is not edited: a fault in the product that a leg now shows
  is **reported first in your report, with the leg and the lines**, never patched and never scripted away. Chains `sr1` (R16) and `lv2` (R33, R34) run beside you in `promptpotter/`.
- **No migration code. The suite does not grow without need:** prefer a knob on a standing leg to a new leg, and an invariant to a test. State `test_lines` before and after.
- **Proof:** the full gate `--py --web --against 9ad6245bf` at the tip, `--changed` between.
- **Push:** `wip/of1` after every commit, then `arc/of1`, `out/of1-report`, under 90 lines. No paid call, no xdist, no WSL gate, never `--no-verify`.

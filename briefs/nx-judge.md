# nx-judge: the offline run reaches the new round's three blind spots

Base: `origin/base/roots84` (its whole history is the operator's collecting branch; not `release/next`, not `main`). Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md` and the `CLAUDE.md` of each layer you touch. Also `tests/CLAUDE.md`, `docs/developer/offline-run.md`. Work on `arc/nx-judge`. You wrote none of the engine; that is why it is yours: you own `scripts/offline_run.py`, `scripts/offline_world.py`, `tests/journeys/` and nothing under `promptpotter/`.

The offline run is what says "this change moves what the loop decides". The new round left places it never visits:
1. **A writer's thought that is cut.** At its cap the call is asked once more, from its own notes, without thinking (`infrastructure/llm/openai_compat.py::continuation`). No leg cuts a reply. Give the world a writer that is cut, in one leg that exists if one can carry it.
2. **The price half of the winner's rule.** Every model of the world costs the same and every prompt answers at one price, so "as right and cheaper wins", the goal's price limit (`domain/round_ending.py::RunGoal`) and `then: price` are reached by no leg. Give answers a price that follows what is sent.
3. **`served_leg.py::read_within_draw`** reads the role "parent", which no line files. Find what it was meant to hold (a question a writer read is asked in no race, no test) and make it hold that over every leg.
4. **A route's second host** (`openai_compat.py::_admitted_send`, `domain/export.py::SentRequest.past_first_host`): a host that refuses is followed by the next, books nothing for the refusal, and a cell stays gradeable. One property, in the leg that is cheapest.
5. A limit so tight that the run stops before its first round, and one that stops it between a writer's reply and its race: the bill never passes the limit.

**Must hold.** Each new reach is proved by breaking the code once in your session (name the line, the leg that goes red), then restored. No new test function where an invariant over all legs says it. The whole offline run gets no slower than one tenth; report both times. Decisions of the legs you do not touch stay as they are.
**A fault you find in `promptpotter/`** is not mended: it goes first in the report with the leg that shows it. The repository is public: a way to spend past a limit is written nowhere, say only "one finding held back, ask me".
**Report** (at most 30 lines): the five, each reached how; sabotage lines; times; faults.

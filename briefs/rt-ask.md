# rt-ask: an ask has one allowance (R16)

Base: `746e5507e3` on `origin/base/roots14`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/specs/backbone-v2.md`. Your root is R16 in `docs/specs/code-debt-cleanup.md`, its last two rows; when they close, the root goes with them.

**1. One allowance for asking again.** An ask nobody answered is sent again by three rules that know nothing of each other: `application/scoring/replies.py::answered` (a grader's), `application/inner/spawn.py::inner_end` (an L4 inner run) and `infrastructure/backend.py`'s own row (a backend's cell). In an L4 run they multiply, up to four asks for one row, each of them paid for. `infrastructure/llm/send_pacing.py::SendBudget` already carries the attempts and the clock of a send, and is handed down by scope. The end state: whoever opens an ask states how often it may be sent and by when; every layer below spends from that one budget and holds no count of its own; an inner run, which has a task and a budget of its own, is handed its allowance by its spawner.
- Say in the report, as a table, what each of the three seats asks at most, before and after, for: no answer, a refused connection, a 429 with a stated wait, a 5xx, a schema the reply fails. **No seat may ask more often than today, and none may give a row up that is answered today on its second ask in an ordinary run.** Where the two pull apart, the money wins, and the report says it.
- A repair of a reply that fails its schema is a second ask of its own kind (`send_pacing.py`'s ladder): leave it, but it spends from the same budget.
- What the reserve prices a cell at (`capabilities.py`, `sample_measurement.py`) is read off the same number, never typed beside it.

**2. A sum with an unknown part is unknown.** A step with one send that reported nothing and one that answered counts the tokens of the second and calls them the step's: `StepUsage.counted` is unknown only where no send was counted, so a formula's `tokens` reads a partial sum where its `cost` reads unknown. One rule for both axes, at the one place that adds them.
- Name every reader whose value moves (a formula, the row, the export, the page): each now says unknown, in the word it already has for it ("—").

**Smaller:** the counts and loops of two of the three rules go; lines end below the base.

**Files:** `application/scoring/{replies,walk,sample_measurement}.py`, `application/inner/spawn.py`, `infrastructure/backend.py`, `infrastructure/llm/{send_pacing,openai_compat,capabilities}.py`, `domain/spend.py`. Not yours: `application/scoring/closed_rounds.py`, `domain/{evaluator,scoring}.py`, `application/evidence/`.

**Proof.** With offline sends that fail on purpose: a silent backend, one that answers on the second ask, a grader that never answers, an inner run cut off, each inside and outside L4; count the sends on both trees. No offline leg's decision or request moves, since none of them fails an ask; a moved digest is a fault. One check stays only for a loss that is silent and cannot be undone. At most two links, one per row.

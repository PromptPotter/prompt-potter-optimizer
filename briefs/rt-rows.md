# rt-rows: a model's row says what may be asked of it, and nobody guesses (R42, whole), and CAPO's floor

Base: `ad72984a52` on `origin/base/roots20`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5. Then R42 in `docs/specs/code-debt-cleanup.md`: its three rows are yours and the root goes with them. The operator said yes to each on 28 December.

**1. One shape for all three.** A model's row in the catalogue states what may be asked of it: its answer floor, its levels, its hosts. A place that guesses instead goes.
- *Judges:* the shipped graders (`assets/checkin/graders.yaml`) ask for the answer length their model needs, 8,000 tokens where they ask 1,024, and `preflight.py::call_refusal` loses its exception for a judge: one rule for every seat. Prefer that a judge's text names no number at all and takes its model's, if the row can hold it; say which you built and why.
- *Hosts:* a row that states its hosts is answered by those and by no other (`openai_compat.py`, `allow_fallbacks`). A row that states none is routed as today. When the named hosts are down the call waits and fails by the ordinary rule, and the failure's sentence names the hosts asked.
- *Levels:* a level nobody stated is unknown, so nothing is refused on it: `capabilities.py`'s `STANDARD_EFFORT_LADDER` as an answer about a listed model goes. A page that offers levels offers the stated ones and says that they are not stated where they are not. A host's refusal of a level then reads as its own words.

**2. CAPO may not stop a candidate before six rows** (operator: yes). Today the floor is `min(elimination_n_min, cells)` of a block, so a block of five cells stops at five. The bench's `elimination_n_min` is the floor whatever a block holds: a candidate short of it goes on to the next block. Shipped settings (30 rows a block) never reach it. Its own commit. `docs/methods/candidate-elimination.md` § CAPO's race says it.

**Size:** both links end smaller. **Known:** treatment digests of the judged sets move, and CAPO's keys. No other optimizer's key, request or decision on a shipped dataset: offline runs, base against tip.
At most three links.

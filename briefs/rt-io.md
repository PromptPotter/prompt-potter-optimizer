# rt-io: a scored answer costs its own work, not eleven file openings (R37)

Base: `9cc85cda4b` on `origin/base/roots2` (`promptpotter/assets/behaviour_keys.json` is not yet rebuilt there, so a first `offline-run` writes it: do not commit that file, the lander does). Read `briefs/common.md`, `briefs/roots_common.md`, R37 in `docs/specs/code-debt-cleanup.md`, `promptpotter/infrastructure/CLAUDE.md` and `promptpotter/infrastructure/store/CLAUDE.md`.

**Why.** Profiled on the operator's desk (Windows, one plain potter leg, 862 scored cells, no model waited for, 17 s): about 11,000 file openings, 2,811 calls of `store/io.py::append_lines` with 3.4 s in them, `llm/telemetry.py::claim_campaign_price` 3.4 s in all. There an append costs 0.5 ms and a new file 1.0 to 1.4 ms. A line recorded today opens the log, then stamps two subjects (the campaign and its workspace's `campaigns/`), each opened and closed; a priced answer takes a campaign lock and an append of its own; the lines of one cell land one by one. A real run pays all of it, and so does each of the 110 legs.

**The end state.** The lines one event of the loop makes land in one append, with one stamp per subject it moved. An answer's claim, bill and score are one write where they are one fact. Fewer writers and fewer doors, not a buffer beside them.

**What must hold**, and what you prove of it
- A paid answer is on disk before the loop acts on it, and a crash at any point loses no bill and re-buys nothing: the crash and resume legs, and a kill between any two writes you joined.
- Two processes on one campaign price a key once. A listener hears every move. No handle stays open where a delete or a move waits for it (Windows).
- No timer, no flush on a clock, no queue that a crash empties.

**Links, one commit each**
1. **The census, a table in the report:** openings, stats, locks and fsyncs per scored cell and per round, by call site, counted by wrapping `os.open` and `open` in one leg; then which of them carry the same fact. If the census says the cost lies elsewhere than named here, follow the census.
2. **The dearest site first**, then the next, each a link that ends smaller in hand-written lines. Stop when what is left is under a fifth of today's count, or when the next one would add code.

Stay out of `domain/standing.py`, `domain/narration.py` and `application/projections/` (chain rt-arm), of import order and a campaign's start (rt-start), and of `scripts/` and `tests/` but for what you delete (rt-legs, rt-suite).

**Stop** when a decision or a request of any leg differs. **Report** openings and seconds per cell before and after, median of five on one box; say that your box is Linux and what of it you expect on Windows.

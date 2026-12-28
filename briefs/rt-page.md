# rt-page: the page names and draws what is served, and keeps no copy of it (R40, R24)

Base: `bd680183f3` on `origin/base/roots8`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/specs/backbone-v2.md`, the headings R40 and R24 of `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md` § The old ways, `webapp/CLAUDE.md`, `webapp/lib/address.ts`, `webapp/lib/state/workspace.tsx`, `webapp/lib/types/selection.ts`, `promptpotter/application/{dashboard_rows,served_dashboard}.py`, `application/views/render/export.py`.

**The operator:** "I like my interface: it stays as it looks. The code behind it is an entangled mess: simplify it."

**The root.** The server hands out one object for a subject, under one address, and the browser spells the same thing a second time:
1. **A candidate is its address.** Some answers name it by round, key and label alone, so the browser keeps `CandidatePick` (round and arm), `DocumentAt` over it, `pickOf`, `formatPick`, `parsePick` and `pickedAddressOf` to get from one to the other. Every served candidate carries its address; the hash, the picked state and each component hold that string; the round and the arm are read off the served candidate where they are drawn. The converters and both types go. A link somebody saved opens as before.
2. **The export writes the candidate it holds.** `export.py::_late` writes `spend` and `launches_unreplayed` null beside the line's `Candidate`, which holds both. It writes that candidate.
3. **The check-in's page draws the served draft.** Its own copy lags: an edit clears the last turn's proposals on the server and the page keeps them with a live Apply until a reload. The copy goes. An edit clears only the proposal it answers.
4. **A press is written once.** `pause` and then `cancel` are sent from two files: one hook, both callers read it. What a button looks like stays.

One commit a link, in this order, each ending smaller in hand-written lines, functions and types; close its row in `code-debt-cleanup.md` and its line in the roadmap's table with it. If a link needs a second concept to work, stop at the one before and say what stands in the way.

**Files another chain owns:** `application/{read_params,cycle_reads}.py`, `application/evidence/` and the page's hooks over `/feed` and `evidence` (a page asks only for what moved). A change there is a renamed field and nothing else; say which.

**Nothing looks different.** Pictures before and after of the seven main views, desk and phone widths, compared to the byte or the difference named. The one behaviour that changes is link 3's: a proposal that was already answered can no longer be applied.

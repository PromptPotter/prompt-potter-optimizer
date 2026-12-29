# rt-again: one way to start again from a campaign that stands

Base: `f74d150477` on `origin/base/roots56`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `promptpotter/application/CLAUDE.md`, `docs/specs/backbone-v2.md` § Law 1. Work on `arc/rt-again`. Beside you: `rt-cut`, `rt-cut-page` (its About tab, uploads and welcome text), `rt-gauge` (account tabs, jobs button).

**Why.** There are two ways to start from what a campaign began with, and neither is whole:
- "Duplicate" in a campaign's menu (`hierarchy_listing.py::_campaign_acts`) asks a name and a price and starts at once. Nothing can be changed first.
- The "Origins" list in the empty chat (`DatasetPickList.tsx`, `origin_listing.py`, the read `origins`, the command `open-origin-draft`, `draft_from_origin`) opens the setup filled, but knows only the oldest campaign of each origin, and reads every campaign's rounds to print one score.

**The operator decided:** "Duplicate" opens the filled setup page, where everything can be changed before Start. The "Origins" list goes, with its read, its command and its models.

**After.**
1. One command opens a check-in on what exists: a dataset, or a campaign's own start. Decide which of today's commands carries it, by what deletes most; no second one beside it.
2. "Duplicate" sends it for the campaign whose row was pressed, never for another one of the same origin, and the page goes to the setup, as "Steer & fork" does.
3. The setup holds what that campaign started with: dataset, backend, models, the starting prompt, scoring, optimizer and its settings, limits, who pays. As today's Duplicate it joins the same campaign, draws the next rows, and proposes the name with "-2"; the person can change each of these. What a duplicate sends today and the check-in cannot hold is the gap to close: close it in the draft (`DraftFile` holds its roots and limits), never by a flag the setup passes on.
4. A plain copy is then: Duplicate, Start. What starts is the same as today's Duplicate starts, field by field; show it.
5. A chat host, the API and the terminal reach the same act on the channel they have. The terminal's `--root b:…` stays.
6. A campaign whose dataset is gone, an L4 campaign, an older release's row: say what each does today and keep it, or refuse in one served sentence.

**Also, one line:** `docs/specs/roadmap.md` § Small open items gains the stage page: `/stage/` shows the followed run's name, climb and three figures in large type and is linked in Preferences; it is meant as the demo view and is unfinished. No date, no plan.

**Size.** Smaller than the base in package and page together.
**Pictures** (`out/rt-again-report`), base beside tip, desk and phone, light: the empty chat, the row's menu, the setup after Duplicate.
**Rules.** One commit. No line in `CHANGELOG.md`. No new test; a test of the old command goes or is re-pointed. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 45 lines): what went; the field-by-field table of point 4; the cases of point 6; lines + and −.

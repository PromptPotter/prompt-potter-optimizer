# rt-gauge: storage, activity and "is money being spent" drawn with the parts the rest of the page uses

Base: `f74d150477` on `origin/base/roots56`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `webapp/components/CLAUDE.md`, `briefs/rt-lean-report.md` § Part 1 (rows 2, 5, 9, 21). Work on `arc/rt-gauge`. `rt-cut` and `rt-cut-page` run beside you: `storage_report.py` loses its kind "connector", `TopStrip.tsx`, the About tab and `vite.config.ts` are theirs.

**Why.** The operator keeps four features and doubts how they are built: "it might have accumulated organic growth and is maybe badly, inconsistently, piecewise designed".
1. **Storage** (`maintenance/storage_report.py`, `AccountStorageTab.tsx`, `LeafSplit.tsx`, two reads; 350 lines): seeing what fills the disk stays. Whether it is a tab of its own is open.
2. **Activity** (`account_activity.py`, `AccountActivityTab.tsx`; 265 lines): spend over time by model or key stays. "Maybe we can reuse the same object as for the candidate timeline."
3. **The running-jobs button** (`JobsDock.tsx`, over the edge of the left sidebar; 133 lines): "important, it tells whether money is spent at the moment", and later the way into a window of its own.
4. **The coloured tab icon** (`SurfaceFavicon.tsx`; 86 lines): local or deployed at a glance. "Maybe redesign and couple it with the floating button?"

**First read, then decide, and say it in the report before the pictures:**
- What each of the four asks the server, and what the rest of the page already holds that answers the same (the campaign list's sizes and spends, the machine's read, the masthead's figures).
- Storage: one way a size is counted, one way it is split, one read. Can a campaign's row, the account's total and the file pane say the same number from the same place? Where would a person look for it: propose ONE place.
- Activity: `components/ui/Plot` knows no campaign any more and draws lanes on a shared axis. The charts become its lanes, or you show why not. The server's side groups the charge book: does the usage read already do that?
- Button and icon: one mark with one state, "nothing runs", "runs, spending", "waits for you", in the button and in the tab icon, on the same served fact; local or deployed stays readable in both. No canvas drawing if an SVG icon can do it.

**Then build the shape you propose on your branch**, each of the four in its own commit so that one can be refused alone. It must end smaller than the base in each of the four; what cannot is left as it is, and the report says so. The look stays the page's own: its colours, its type, its parts, nothing decorative, no new component library, phone first.

**It is visible, so nothing lands before the operator has seen it.** Pictures, base beside tip, desk and phone, light and dark: the storage view with data and empty; the activity with a week of spend and with none; the button and the tab icon in each state; the sidebar around the button. One line under each pair says what changed.

**Rules.** No line in `CHANGELOG.md`. No new test. No new dependency. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-gauge-report`, at most 60 lines, pictures beside it): what was double; the proposal for each of the four in at most five lines; lines before and after for each; what you left.

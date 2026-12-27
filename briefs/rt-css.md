# rt-css: a colour, a tone and a label's style are stated once, and no style stands that nothing wears

Base: `9cc85cda4b` on `origin/base/roots2` (`promptpotter/assets/behaviour_keys.json` is not yet rebuilt there: `offline-run` is not yours, leave that file). Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md` and the `CLAUDE.md` of each web-app folder you touch.

**The operator:** "maybe we can also remove more styling code", and: the interface stays exactly as it looks. So this chain only deletes and unifies, and every picture stays the same.

**The end state.** One home per colour, tone, spacing and label style (`webapp/app/styles/foundation/tokens.css`, which mirrors the site's brand file); one class per look; every rule and every custom property has a wearer. About 3,800 lines of CSS stand at your base.

**Links, one commit each**
1. **The pictures first, no commit:** a script outside the tree that opens the built web app on the repository's own served fixtures and takes every page, panel, popover, hover card and dialog the playwright check reaches, in the light and the dark theme, at a phone's and a desk's width. Base against base must be equal to the pixel; freeze what moves by itself.
2. **Lay `cb47fbadbf`** (`origin/arc/ln33`, one commit, +91 −173). Its message says the page looks the same; nobody checked. Check it: a tint written as `color-mix` can differ from its old number triple by a step, and each such difference is listed. **Leave out its `SteerForkPanel.tsx` hunk** (`NO_OVERLAY`) unless you prove that `NodeConfigEditor` no longer re-seeds on a fresh object: typing must never be dropped.
3. **What nothing wears goes:** classes no component names (count dynamic names and CSS modules before you say so), custom properties nobody reads, media blocks that repeat the default, rules a later rule of the same weight always overrides.
4. **One look written several times becomes one class**: fact lists, chips, captions, rows with a value at the right, panel heads. Only where the pictures stay equal; two looks that differ on purpose stay two.

Not yours: layout, wording, component logic, `webapp/lib/derivations`, `webapp/components/searchpoint` beyond a class name, and the settings editor (chains rt-arm and rt-lock are there).

**Stop** at a picture that differs: undo that part and name it in the report with both pictures' paths on your `out/` branch. **Report** lines of CSS and of components, classes and properties gone, and the count of pictures compared, all equal.

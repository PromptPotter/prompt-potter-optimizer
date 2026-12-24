# ui2: the desk. Windows that dock, float, pop out and come back

You are **ui2**. Read `briefs/common.md`, then `briefs/ui-shared.md` (it wins), then this page (it wins over both). `git show origin/brief/wave-5:briefs/<file>`. The stage comes from `out/us1-report` (`ui-shared.md` § The stage).
**Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`git fetch -q origin release/next && git checkout -B arc/ui2 276af8ceb`).

**The idea.** The owner's own: "the windows are arrangeable and unpinnable, like when you have OBS, you can take out the windows and move them around. Maybe that is the simplest way to put it." One window manager, small and yours, carries the whole app, and everything that is today a view, a tab, a dialog, a popover, a hover card, a drawer, a side list or a detail pane becomes ONE
thing: a window over one subject.

**Push it to its end:**
- **One heading for every window**: a grip in the middle or at the left, the subject's name with its one result, at most three controls, then pop out, full size and close. Drag the grip: it docks left, right, above, below or as a tab on another window, with the target shown while you drag; let go over nothing and it floats. Pop out puts it into a browser window of its
  own (the same page at an address that names only that window), and closing that brings it back to where it was. Edges drag to resize. All of it works by keyboard and by a menu on the grip as well.
- **The layout is data**, a small tree of splits, tabs and windows, held in the address or on the device, so that a layout can be named, kept, sent as a link and put back with one press. Three come with the app: watching a run, studying it, comparing. A first-time visitor gets one window and never needs to know that windows move.
- **One pick moves the desk.** Picking a candidate, a round, a row or a node in any window moves every window that follows; a pinned window stays with its subject. So two pinned windows of the same kind side by side ARE the comparison: today's separate machinery for comparing goes.
- Windows that move are a pleasure to use when they are quick and calm: positions change by `transform`, the content never re-reads or flickers, nothing jumps when a run writes.
- **The phone**: the same tree, one window at a time, with a strip of the open ones at the thumb and a swipe between neighbours. No second layout code.

**Where it can fail:** twelve windows and no idea which one matters (decide what the desk shows first and why); a window manager that eats the lines the design should save (keep it under a few hundred, one file, no library); a phone that feels like a shrunken desktop.

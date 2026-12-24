# ui1: the thread. One conversation holds everything

You are **ui1**. Read `briefs/common.md`, then `briefs/ui-shared.md` (it wins), then this page (it wins over both). `git show origin/brief/wave-5:briefs/<file>`. The stage comes from `out/us1-report` (`ui-shared.md` § The stage).
**Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`git fetch -q origin release/next && git checkout -B arc/ui1 276af8ceb`).

**The idea.** The page the owner likes best is the one drawn inside Claude (`webapp/app/boxes/`, 29 lines over the shared panes): a row of chips, a box, "Expand", and the chat around it. Make THAT the whole app. A campaign is a conversation with Potter: what you gave it, what it asked, the run as one living message that redraws in place, the answer when it is
done, and under it whatever you ask for next. There is one place to act, the line at the bottom: type, or press one of the few chips that fit this moment (the server already serves which acts an offer holds). There is no title bar of figures, no tab strip, no preset bar, no second navigation.

**Push it to its end:**
- One kind of thing in the thread: a **box**. A run, the candidates, one candidate, a node with its prompt and knobs, a table of rows, the money, a comparison, a form with its price are all the same box: a line that says what it is and its one result, the content, and at most three controls. Closed, a box is that one line. Open, it is as tall as it needs. Full
  screen is the same box, larger. A box asked for twice moves to the end instead of standing twice.
- Boxes keep living: an older box of a running campaign goes on moving where it stands, and what it says is always now.
- A box opened from within a box (a candidate in the chart, a node in the graph, a row in the table) comes below it, and the thread stays the record of what was looked at. Decide how a person gets back up: that is where this idea succeeds or fails.
- The conversation is the memory: leave and come back and it stands as it was. The list of campaigns is a list of conversations, nothing more.
- On a wide screen the thread keeps a reading width; decide what the rest of the width is good for (a box pinned beside the thread is the obvious one) and add only that.
- The same tree of components is what a chat host draws: the browser's app is the box page plus a list and an input line. The code path that tells the two apart should nearly vanish.

**Where it can fail:** a long thread in which nothing is found again; the study of many candidates and rows, which wants room and not a chat bubble; a live run that scrolls away. Answer each with one plain mechanism.

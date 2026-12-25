# rv8: does the web app still do what it did?

Tip `74877d51f` (`arc/ln30`), base `11e2129c3` (`arc/sl1`), `webapp/` alone.
**Yes, but for one thing a screen reader hears.** One minor finding; nothing serious.

**How it was compared.** Two pages side by side over two copies of the same laid runs: the tip's page, and the base's
`webapp/` built over the tip's server (only its contract constant changed). So a difference is the page's, never the
engine's. After every act the script compared the address, the focus, every command body, every error, and the page's
whole accessibility tree. The base's page over its own server and own runs was opened too, 3 runs in 9 views: same places.

## Findings

### 1. An archived run's ⋯ menu and pin are announced as unavailable (minor)
Somebody using a screen reader opens the Archived list and hears that the row, its pin and its "Campaign actions" menu
are disabled, though that menu holds Unarchive and Delete and still works.
- **v0.9.2:** no. There, as at the base, only the row's inner label button is disabled. `7ed01932` brought it.
- **Proof:** archive a run, show Archived, read Chromium's `Accessibility.getFullAXTree`; the same at 1440 and 390 px:
```
base  treeitem "… Support tickets, question f" disabled=false
base  button   "Pin beside the leader"         disabled=false
base  button   "Campaign actions"              disabled=false
tip   treeitem "… Support tickets, question f" disabled=true
tip   button   "Pin beside the leader"         disabled=true
tip   button   "Campaign actions"              disabled=true
tip   press on ⋯: Duplicate, Move to campaign…, Remove from campaign, Rename, Unarchive, Delete
```
- **Tried to refute:** mouse, finger and Tab still reach and open the menu, so nobody who sees the page loses anything.
  un3 and ln29 foresaw the row being announced as disabled; neither names the pin and the menu. `aria-disabled` holds
  for everything inside the element that carries it. A tool that respects it (Playwright's own `click`) refuses the menu.
- **Root:** `webapp/components/ui/Tree.tsx::TreeRow`, which states about the whole row what holds for its press alone.

## Seen on both
- A follower who opens the host's exhibit at Leader reads "Could not load the origin comparison. `graded_by` … names no
  campaign to read an evaluator off" (400), and its samples read answers 404.
- Saving a rename or a move opens the campaign's own dialog on top. It looks meant; one line in case it is not.
- The first Confirm in Steer & fork straight after typing sends nothing, the second does (already in the ledger).

## Claims tested and true
Same address, same commands sent, same words, unless said otherwise.
- **Opening:** runs, inner runs, candidates, samples and nodes from sidebar, bars, tree and timeline; the timeline at 51 places.
- **Keyboard:** arrows, Enter, Space, Home, End and Tab in the sidebar; bars and timeline. After a mouse press on a
  sidebar row the focus is on the row, no longer on a button in it; the arrows and Enter go on from there.
- **Back and Forward:** Back leaves the app on both, and Forward returns to the last address.
- **Panes:** opened, two side by side, closed in either order; all nine at 390 px, with no sideways scroll.
- **Steer & fork:** prompt, numbers, menus, a refused number, Cancel and reopen, Confirm: one `fork-cycle` with the same
  body, and the page moves to the fork. Duplicate and Verify likewise.
- **Check-in:** a refused file, an upload, a second draft beside it, a discard, an upload under a name in use, a refused
  field, another optimizer and back, the sent Start.
- **A live run:** Pause, Resume, +1, Skip (one the server refused, 409), a raised limit, a refused one, a lifted one,
  the cap at 0 with its question, Max speed on and off six times and pressed twice at once.
- **Max speed off** returns to the look-ahead that stood before it (un1, un3).
- **An ended run in Chat:** ended in view, ended while Chat is hidden, after another run was opened, after a reload (un1).
- **While it is open:** renamed, moved, taken out of its campaign, archived, unarchived, deleted here and in a second tab.
- **The server killed and started again** under a live run in two tabs: both pages keep their last figures, then move
  again without a reload. No request repeats faster than at the base, down or up.
- **Idle for 6 s in six views:** the same reads, the same number of times.
- **Signed out and in** (a stand-in for Google, the app's own sign-in behind it): a shared link signed out, the sign-in
  and consent, sign-out, a second tab after it, a new account, the follower's view of an exhibit.
- **Settings:** all seven account tabs, each preference on and off, the allowance; `/boxes/` light, dark and pressed; the empty app.
- **Two tabs and the theme** (un1 calls it a difference): better at the tip. At the base a press in a tab that had not
  seen the other tab's change left the page as it was; at the tip every press flips it.
- **Errors:** no uncaught error on either page in any scene; every failed read is one both pages make.

## Seen, not proven
Nothing.

## Not read
- **No `/embed` address** exists at the tip or the base; `/boxes/` inside the kit's stand-in host was read in its place.
- Acts nobody has reached: a snippet dragged or inserted (the stage's library is empty), Re-run of a degraded turn, steer
  and verify on an inner run's point, a pipeline of several target models, deleting empty forks.
- Heatmap tiles and sample rows were opened as views; pressing a single tile or row failed in my script on both pages.
- An accepted Skip, and a check-in's Start followed to its run: the commands were the same, the arrival was not awaited.
- A follower whose exhibit changes while they watch; a real Google or GitHub sign-in; Firefox and Safari.
- `webapp/app`'s styles were read in part: pixels at rest were compared before this chain.

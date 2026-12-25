# ln29: the four web clean-ups, joined

Base `2f30c5239`, tip `arc/ln29` (`f5228b8cf`): 26 commits, one root each, cherry-picked in the order un2 (5), un1 (5), un3 (5), un4 (8), then three of mine. No merge, no CHANGELOG line, no test added.

## Conflicts
- `PipelineSetupSection.tsx` (un2, un1): `onApply={applyPatch}` alone stays; both props the chains had each dropped are gone. `remote/RemoteControl.tsx` (un1, un4): imports only, the union.

## What only the joined tree showed
- `useActivePointer` and its type had lost their last reader (un1 and un4 each took some): removed.
- `NO_OVERLAY` and its comment in `SteerForkPanel.tsx`: `NodeConfigEditor` keys on content, so a fresh `{}` re-seeds nothing. Both gone.
- Three missing spaces the chains left in code; the ledger's count of `lib/derivations` files, 25 to 24.
- Looked for and not found, by a scan of exports, classes and tokens and by reading the diff: a second name for one thing, a comment citing something removed, a layer left with one user that would be shorter gone.

## The closing edits
- The raw svg in `providers.tsx`, `AuthCore.tsx` and `SnippetLibrary.tsx` is the kit's `Icon`; `.origin-row > .origin-label` states only what differs. Profile, login page, snippet library and origin rows: equal to the pixel, light and dark.

## Pictures, tip against base
- Every moment, light and dark, empty app and box among them. Light: 53 of 60 equal (base against base 46). Dark: 43 of 56 (base against base 36 of 50).
- What differs is the kit's noise: under 100 stray pixels; `steer` still scrolling; `ask` and `ask-price` list two drafts of one name in either order; one base take of `answer` and one of `self` differ from the other base take too.
- `live` and its films: one run a build, each over its own copy of the stage, compared by eye: the same page.

## Presses, tip against base (page text, fields, states, address, clipboard, commands sent)
- Every distinct control in 26 views, each pressed on a fresh page: 485 states equal. The sidebar and what menus and dialogs hold: 243 equal.
- Scripted: sidebar by keyboard and touch, archived rows, steer with a prompt and with a parameter, key, token, consent, a pick over a reload, a dead session, failed reads, a missing chunk, an upload left in flight, `/stage/`, a check-in from drop to discard, and on a live run pause, resume, one round and skip. Same texts, same commands.
- Differences, each foreseen by its chain: an old link to a node the pipeline does not hold shows no price card (un2); a sidebar row is one tree item and an archived one is `aria-disabled` (un3).
- Not repeated here, so resting on un1, un2 and un4: a run ending while Chat is hidden, a steer that sends a snippet version, review through Start, two tabs, the tone sheet, reduced motion.
- Reached by nobody: a reader who may not file, Chat acts on a phone, Re-run of a degraded turn, a snippet's drag, steer, fork and verify on an inner run's point, a pipeline of several target nodes.

## Gate
- `--web` on each of the 26 commits: 6 of 6 green. `--py --web --against 2f30c5239…` once at the tip: 32 checks green, `equals-main` among them, every offline leg UNMOVED.

## Lines
- `count.sh webapp`: 34456 to 33357, 334 files to 323. The diff: +1096 / -2207 in 125 files. ts/tsx +1023 / -2073, css +61 / -110, tests +5 / -16, docs +7 / -8.

## Left
- No ledger row was closed by the four chains but the count above, so none leaves.
- Seen, on the base too: in Steer & fork, the first press on Confirm straight after typing in a prompt field sends nothing; the second does. Cause not traced.
- Not built, the operator's: the check-in's draft copy, one way to let go of a candidate, the seven hand-drawn buttons.
- Kit: `shoot.mjs` starts a second run when `serve --live` already started one; for one run, let its `live` read `GET /stage`.

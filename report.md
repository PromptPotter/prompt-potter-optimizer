# un1: what a person does on the page is called directly

`arc/un1` at `509b04f15`, five commits on base `6aa3c724c`. `webapp/` **+362 / −651, net −289 lines**, 38 files; every commit falls. No page change found.

## Findings
- **A3 + S5, built** (`d8834c4b9`, +59/−117): `lib/api/account.ts`, `lib/api/ingest.ts` and `useMachineStatus.ts` are gone; each act calls `commands[kind]`. `postLogout` sits in `commands.ts`, `base64Of` beside the upload.
- **S2, built in part** (`c733b35b8`, +14/−32): `useAuthGate` and `useCampaignPipeline` are gone; banner and Stage read `activeRead()`. Left: `useActivePointer` (its last reader is `FileTree.tsx`, un4's), `useSearchpointRead` and `useVerify` (un2's).
- **A1 + S4, built** (`e824c227e`, +98/−187): thread, theme and incident list are module stores; the thread provider is gone. An ended run is filed from a state array, not the finding's ref, so an ending seen while Chat was hidden is still filed after moving to another run. `useLaunch.test.ts` lost the wrapper it no longer needs.
- **A2 + S6 + A7, built for the halves that hold** (`b1ba32fa5`, +84/−185): the check-in flow takes the subject and navigates itself; its parts read `useIngest()`. Left: the draft copy in the ready phase. Without it the review card disappears when its draft answers 404.
- **A4, built** (`509b04f15`, +107/−130): `useRemoteModel.ts` is gone; the remote control's parts read the dashboard. `RunLimitsControl` keeps its three props.

## Checks
- Every commit: tsc 0, eslint 0 errors, vitest 13 of 13. `gate.py --web` at the tip: 6 of 6 green.
- `gate.py --changed`, every commit: 28 checks, 1 red: `surface-ledger`, `package_lines (112724, 112723)`. The bare base is red with the same two numbers. The gate also notes the offline legs as unvouched; `offline-run` was not run.

## Pictures (112 at the tip against the base)
- 85 equal, 27 differ. The base against itself: 89 equal of 112 (two missing, see the last section but one).
- 24 of the 27 differ by 1 to 65 stray pixels; the base against itself strays by up to 45.
- `compare` (light): same page, other scroll position. Three repeats at the tip gave the base's exact file.
- `ask`, `ask-price` (light): the sidebar order of two drafts with one name. Three base takes gave three different files, and one tip take equals one of them.
- Taken once at the tip, not after each commit: an earlier take was spoiled by my editing the tree it was served from. `box` could not be taken on either build (the kit has no `box.html`).

## Pressed, base and tip side by side
- 16 scripted scenes, comparing page text, commands sent and console errors: consent, keys and tokens, preferences, a dead session, every way into a check-in, an upload in flight while moving away, discard, review through Start, inner to outer run, Stage, a run ending while Chat is hidden. 15 gave identical transcripts.
- The 16th, the remote control on a live run: the same commands sent; the transcripts differ only in timing (when a press reads as saving, which depths are still open).
- **Not pressed:** a reader who may not file, Chat acts on a phone, the Re-run of a degraded turn, a skip that succeeds.

## Two tabs open (the one difference, foreseen by S4)
- After another tab changes the theme, toggle and switch follow this tab. The incident list loads with the page, so another tab's later incidents are not shown.

## Seen and left
- Dropping a file sometimes answers 500 (`KeyError: 'slug'` in `draft_build.py::_field`), on the base too: 1 of 5 light base takes, 2 of 4 at the tip. Cause not found; it is server code.

## Needs the operator's yes
- Dropping the check-in's draft copy (A7's other half, about 20 lines), because the review card would then close when its draft is gone.

# rt-sheet: what the page shows now beside the last release, and five sentences for whoever runs it at home

Base: `origin/base/roots78`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `webapp/CLAUDE.md`, and `git show origin/out/rt-welcome-report:report.md` § "Yours to decide on the page". Work on `arc/rt-sheet`. Beside you `rt-regroup` rewrites history without changing a file; you share nothing.

**Link 1, one commit, the five sentences.** The page says to somebody alone on their own machine what is true there. Where the server has no accounts (`PROMPTPOTTER_AUTH=off`; the page already knows this from a served fact: use it, add none):
1. The payer: "host key" reads "your key".
2. A missing key: "put KEY in the .env that holds your keys, then restart", not "the box's operator may set KEY".
3. The consent question ("PromptPotter keeps the prompts you submit and uses them to improve the tool") is not asked: README says "We never see your data", and on that machine nobody does. Look whether the consent is a file the server writes; then the server says "not asked here" at that one place, for every door.
4. The sign-in page of a server with no provider set shows no button that cannot work, but: "No sign-in is set up here. Alone on this machine: PROMPTPOTTER_AUTH=off in the .env."
5. The end of a finished run shows the winning prompt itself (it is served already for the copy menu) or, where that would be a second drawing of it, the button that opens it.
On a hosted server nothing changes. If the terminal has a text replacement for the same words (`views/render/phase.py::own_words`), look whether the word can be right at its source for both, so that the replacement goes; do it if it is smaller. This commit is visible, so it stays apart from everything.

**Link 2, no commit: one sheet of pictures.** What a person sees at the base of link 1's tip beside v0.9.3 (`git worktree add` the tag, its own `.venv` not needed: serve its built page against made-up data the way the picture kit in `scripts/` or the tests' harness does; if v0.9.3 cannot be served in your session in 30 minutes, show the tip alone and say so). One picture each, desktop width, cropped to what changed, the change marked with a frame, before on the left, after on the right:
versions of a dataset (", version 2" beside the name) · the mended run page · the campaign menu · the setup page with its limit and wish · the copy menu with its new entries · the keys page · Discard asking first · who wrote a line · the final test waiting for its yes · storage and activity · the words "hands-on" · the five sentences.
Together on ONE HTML page `sheet.html` with a heading of at most eight words each and one sentence below each picture: what it lets a person do. Plain words, no internal terms. Made-up data only, no dataset row that comes from a real person.

**Must hold.** `offline_run.py --digests` identical to the base. No new test function. **Size:** link 1 at most +25 package lines and +15 page lines; prefer less.
**Report** (`out/rt-sheet-report`): `report.md` (at most 40 lines: each sentence before and after, lines + and −, what was left out and why), and in the same branch `pictures/sheet.html` with its PNG files, sheet as one tall PNG too.

# rt-twice: one pane whose facts are worded once, for the page and the terminal

Base: `7d9f4d1363` on `origin/base/roots65`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/specs/backbone-v2.md`, `webapp/CLAUDE.md`, `promptpotter/presentation/CLAUDE.md`, `promptpotter/application/evidence/CLAUDE.md`. Work on `arc/rt-twice`. Nobody works beside you; the round gate's page (`webapp/`'s draft view, `cycle_acts.py`, `domain/change.py`) has a landing waiting, so leave those files alone.

**Why.** The server already words many facts once and hands them out as rows (`Said`: key, tone, label, detail); the chat, the terminal and the page show the same row. Some panes of the page still take raw values and lay each fact out by hand, with its own words, order, tones and empty cases, while the terminal and a chat word the same facts again in Python. A fact worded twice drifts. About eighteen panes do it. Nobody knows yet whether ending it makes the whole smaller, so **this chain is the test, on one pane: the comparison's verdict** (`HeadToHeadVerdict` on the page, its words in the terminal and in a chat).

**1. Count first, before you write a line.** Every fact the pane shows; for each, where the page words it, where Python words it, and whether the words agree today. Then the lines, both sides together, that would go and that would come. If the honest count saves fewer than 100 lines, **stop there and report the count**: that is a full result, and the answer for the other seventeen panes.

**2. If it holds, build it.** The facts are worded once, where the server words the others, in the shape that is there (no new kind of row unless a fact truly needs one; say which and why). The page draws rows and keeps what only a page can do: a chart, a hover, a link, a choice. The terminal and the chat read the same rows. What each side worded by hand goes in the same commit.

**3. The page looks as it did.** Same facts, same order, same places, same colours, desk and phone, dark and light: the operator does not want a changed page. Prove it with pictures of base and tip side by side for at least five states: two starts apart, two alike, unread, one side still running, three or more starts. Where the words of the two sides differed, take the page's, and list each such place.

**4. The rest, by the same measure.** Off what you learnt, a table of the other panes that word facts by hand: lines out, lines in, what a page would lose, in the order you would take them. Read off the code; mark what you did not count.

**Must hold.** What any optimizer step is sent and what the loop decides, equal byte for byte; `behaviour_keys.json` unmoved.
**Size.** `package_lines` + `browser_lines` together at least 100 fewer than the base, else nothing is built.
**Rules.** One commit. No line in `CHANGELOG.md`. No new test. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 60 lines).

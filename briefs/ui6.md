# ui6: from nothing. Keep the data, delete the interface, and add back only what a job needs

You are **ui6**. Read `briefs/common.md`, then `briefs/ui-shared.md` (it wins), then this page (it wins over both). `git show origin/brief/wave-5:briefs/<file>`. The stage comes from `out/us1-report` (`ui-shared.md` § The stage).
**Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`git fetch -q origin release/next && git checkout -B arc/ui6 276af8ceb`).

**The idea is yours.** Five others work out one idea each: everything as a chat thread with boxes; a desk of windows that dock and pop out; the machine as a map; the whole run as one picture on one axis; a report that writes itself. You are free of all five and may take from any.

**Start by deleting.** Your first commit removes `webapp/components`, the styles and everything in `webapp/lib` that is not the server's data (`api`, the read cache, the live stream, the served types and what they need), and puts one page there that prints a run's name and state. From then on every line has to earn its place. Do not open the old components to see how it was done, unless a
detail of the server's contract forces you to; read what the server serves, and `features.md`.

**Then work job by job.** Write down the eight or so jobs people really come for (get a better prompt · see that it works and is worth waiting for · trust the result · understand why · make it do something else · keep the money in hand · judge an optimizer against another · study what an optimizer does inside). For each, sketch in `design.md` the smallest thing that does it completely on a
phone, and only then look for the few shapes that serve several jobs at once. Those shapes are your components. If two jobs want two different screens, say why one will not do.

**What we hope for from you** is what nobody who knows today's app would think of. Be bold in the form and strict in the count: the fewest places, the fewest kinds of thing, the fewest words, the largest answer. When you have it, look at it as a designer whose name will stand under it.

**Where it can fail:** a beautiful front with the owner's depth missing behind it (`features.md` is the check), or a sixth version of a dashboard with a side bar and tiles.

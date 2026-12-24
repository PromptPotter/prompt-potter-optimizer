# us1: the stage on a cloud machine

All fifteen moments and both films are here, each opened and read by eye; the page faults of every take: 0. `stage/README.md` works word for word.

**Commands**, from the checkout's root (`python` = `.venv/bin/python`)
- `uv sync --locked --all-extras` 7 s · `(cd webapp && npm run build)` 2 s
- `python -X utf8 briefs/stage/stage.py lay /tmp/stage`: about 2.5 min (finished 9 s, fork 10, paused 4, halted 2, compare 18, draft 3, self 99), at most 350 MB
- `... serve /tmp/stage --port 8021 --live`: 8 s, 300 to 480 MB, and 220 to 300 MB for each live run · `... serve /tmp/empty --port 8022`: 220 MB
- `node briefs/stage/shoot.mjs --base http://127.0.0.1:8021 --empty http://127.0.0.1:8022 --out /tmp/pictures`: the whole set 5 min 49 s, films included, with another live run in flight on the same server; two or three moments with `--only` take well under a minute. The first page after a server's start takes up to 7 s.

**Mended or added in the kit**
- `shoot.mjs`: the box was laid out at half its width on a phone (sandboxed frames now stay in the page's process); a picture waits until no pane says it is still reading; a failed press leaves `-failed.png` and exit 1; three pictures at a time; every moment has its press; `--empty` and `--only` work.
- `stage.py`: the app's own `/stage/` page was hidden by the kit's door. New: the check-in answers with a proposal and one question, scenes `draft` and `self`, the stand-in chat host `/stage/box`, live runs with a readable group name. Nothing upstream brought `draft` or `self`, so they are written here.
- `support-mails.csv`, the file that `ask` drops in.

**Is the world believable?** Yes. `finished` goes from 46% to 79% held out by rules a person can read, on real mails; round 3 brings nothing; candidates lose for a reason their own rule states ("Any mention of money means billing"); $0.02 a run. In `self` one rule for the optimizer loses by 21 points, one changes nothing, one wins by 3; $0.18.

**Today's frame**, in points; the same on `answer` and `live`
- 390x844: 244 above the first word of the pipeline, 336 above the first line of the chat. Bars: header with figures 201, pane title 23. Covered from below: 170 (message box 62, run controls 57, tab bar 51).
- 1440x900: 250 and 384. Bars: header with figures 138, view tabs 48, pane title 23. Covered from below: 124 (message box 70, floating run controls 38, gaps).

**What the app itself shows wrongly or poorly**
- The "5 now right" list is cut to a sliver at both sizes (`why-rows`). `self-rows` calls every inner run a "Miss", the 0.73 ones too.
- Pinned runs in Leader carry raw ids that run over the next column (`compare`). Answers appear as raw `**technical**`. The campaigns view is empty on a wide screen: its list is the sidebar (`list-1440`).
- A page open beside a live run costs the server most of one core (63% with two pages; 82% with the `self` run on the same data root).

**Still poor**: the text of `trouble` ("offline: the backend is down") is the offline world's; a film runs a little over 25 s, since it starts with the page's load; every optimizer sentence comes from a fixed set.

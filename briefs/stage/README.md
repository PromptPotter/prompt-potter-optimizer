# The stage

A data root full of realistic runs, and PromptPotter's web app served over it. Nothing here calls a model or a
backend: `scripts/offline_world.py` answers in the same process, so nothing costs money and no key is needed.

You need a checkout of this repository with its Python environment (`uv sync --locked --all-extras`: the chat box needs
the `mcp` extra; `python` below is the checkout's own interpreter, `.venv/bin/python`) and `webapp/node_modules`. Run everything from the checkout's root.

## Three commands, in this order

1. `(cd webapp && npm run build)`, again after every change to the page. It worked when `webapp/out/` exists.
2. `python -X utf8 briefs/stage/stage.py lay /tmp/stage`
   lays the runs, two to three minutes, most of it for `self`; `--only finished fork` lays those alone. It worked when each scene said `stage: <scene> laid in N s` and the command ends
   without an error. Laid scenes stay: a second `lay` adds only what is missing. Delete the folder to begin again.
3. `python -X utf8 briefs/stage/stage.py serve /tmp/stage --port 8021 --live`
   serves the app until you stop it. It worked when it prints one line of JSON: `base` is the page, every other name a
   scene with its address. `--live` also starts a run you can watch. Open `<base>/#/<address>/chat`.

For the empty app, serve a folder that holds nothing on another port:
`python -X utf8 briefs/stage/stage.py serve /tmp/empty --port 8022`.

Then the pictures:
`node briefs/stage/shoot.mjs --base http://127.0.0.1:8021 --empty http://127.0.0.1:8022 --out /tmp/pictures`. It says
which Playwright and which browser it took, then a line a picture, then how many faults the pages had (`errors.log`).
`--only answer why` takes those moments alone. A moment it could not reach is named at the end and leaves
`<name>-<size>-failed.png`, the page as it stood; without `--empty` it leaves out `start` and `ask`. `ask` leaves two
check-ins behind: before you take `start` again, stop the empty server, delete its folder and serve it anew.

## The scenes

- `finished`: support tickets sorted into five queues, four rounds of five candidates. Two rounds win, one brings
  nothing, the last one wins again; the held-out rows go from 46% to 79%.
- `live` (with `--live`): the same task on a prompt nobody ran before, about three cells a second, five rounds, two to
  three minutes. `curl -X POST <base>/stage/live` starts another one and answers the line of JSON again; `curl
  <base>/stage` answers it without starting anything.
- `fork`: a run of two rounds, then a line of its own from round 1's winner with one field rewritten by hand.
- `paused`: stopped by its operator in the middle of round 2. `halted`: its backend stops answering in round 1.
- `compare`: one campaign of three roots, `potter`, `capo` and `gepa`, on the same tickets and the same first prompt.
- `draft`: a file somebody dropped in (`support-mails.csv`), its columns read, one question open. Its address is
  `#/<draft>`, with no view behind it.
- `self`: the optimizer on its own prompt. Each row is a whole small run on the tickets. One change to it loses by far,
  one makes no difference, one wins.
- The box: `<base>/stage/box?address=<address>` draws `/boxes/` inside a stand-in for a chat host; `&views=` and
  `&theme=dark` say what it draws.

## The pictures

`shoot.mjs` exports `studio({ base, out, dark })`, which gives `shot(where, name, { act, dark })` and
`film(where, name, seconds, { size, act })`; the head of the file shows a script that uses them. A picture is
`<name>-390.png` (390x844 at double density, touch) and `<name>-1440.png`; a dark one ends in `-dark`. A film is
`<name>-390.webm` with eight stills, `<name>-390-1.png` to `-8.png`; without an ffmpeg you get the stills alone.
The browser is looked for in `STAGE_BROWSER` (a program or a folder), `PLAYWRIGHT_BROWSERS_PATH`, `/opt/pw-browsers`,
`~/.cache/ms-playwright`, then `chromium`, `google-chrome` or `msedge` on the PATH.

## What is real and what is not

- Real: every command, every file under `<home>/data`, the whole server, the rounds, the statistics, the elections.
  Start, pause, resume, skip, verify, fork, held-out and the check-in run and answer as they do in production.
- Made up: the tickets, the optimizer's proposals (fixed sentences, tried in a fixed order), and the model's answers,
  which follow from the sentences a prompt holds. Prices are list prices for tokens nobody used.
- A run started in the page is a process of its own and goes on for a minute or two after the server is stopped.

## Is a changed page the same page?

Take the pictures of both builds over the same laid runs with a stopped clock, then compare them pixel by pixel:

`node briefs/stage/shoot.mjs --base http://127.0.0.1:8021 --out /tmp/before --now 2026-12-25T00:00:00Z` (again with `--dark`, again for the other build), then
`node briefs/stage/same.mjs /tmp/before /tmp/after --out /tmp/differs`.

It says how many pictures are equal, and for each other one how many pixels differ and where, and leaves before | after | the differing pixels in red. Take one build twice first: what differs then is the kit's noise (a page
photographed while it still scrolled). `--now` also stands every CSS animation still.

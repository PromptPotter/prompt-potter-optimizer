# The new interface: what all of its designs share

Six agents work at the same time, each alone, each on ONE idea of what PromptPotter's web app could be. Fresh judges and the owner compare the results by picture, by film and by lines of code. One design (or two, joined) is then built to the end. You are not making a mock-up:
you turn the real app, on the real server's reads, into your design, as far as your session carries.

Your own page (`briefs/ui<n>.md`) gives your idea and wins over this one. This one wins over `common.md`, of which only these parts hold for you: the environment (the pinned uv, `npm ci`), base first, no paid call and no key, the Windows lines, save often, never end your turn while something of yours still runs, no pull request, no force-push.
Off for you: the census and its stops, the stop rule, "never re-read a file", one commit a link, digests and equals-main, the 400-word report. `wave-9.md` does not apply. Never commit `briefs/`. Trailer of every commit: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

## What the app is for

PromptPotter improves a prompt by experiment: a person gives a prompt (or a whole pipeline of model calls) and examples with known answers; an optimizer writes new versions round after round, runs each on examples, races them, keeps the best, and proves it on examples nobody tuned on. Three people sit in front of the page:
1. **Somebody with a prompt that is not good enough**, on a phone or a laptop. They want: start it, see that it works, get the better prompt, know how sure that is and what it cost.
2. **The owner, who builds and studies optimizers.** Everything interests them: every candidate and why it was born, every row and every answer, the optimizer's own calls and prompts, each node of the pipeline and each knob, money by kind, optimizers compared, a self-optimizing run with whole runs inside it.
3. **Somebody talking to Claude**, where one box of this page is drawn inside the chat (`app/boxes`, MCP).

## What the owner asked for (24 December)

- The interface has grown over a year and is tangled: hard to read, and hard to change. **"Simpler should be the code. The GUI itself needs to be as good as, I mean, much better than now."**
- **"The expressivity and the tools and the features and the surfacing of the nodes, this kind of complexity we want to keep."** Not every view has to stay, but the whole usefulness of "the very animated GUI and dashboard" does. Layers that do not suit are redesigned.
- What they like: the boxes drawn inside Claude ("a pretty clean look already, and maybe that requires less code"), and windows that can be arranged, unpinned, taken out and moved, as in OBS ("maybe that is the simplest way to put it").

## What is wrong today

`out/us1-report` holds today's app at the moments below, at both sizes, in `shots/` and `films/` (they arrive one by one: look again later if some are missing). Look at them first. What fresh eyes said of it:

- **Frame before content.** On a phone 254 of 844 points stand above the first word of a view, and a bar of 52 below it: more than a third of the screen. On a desktop 234 of 900 points are the title, a strip of twelve figures and words that wraps, three preset buttons and the pane's own bar.
- **Three ways to go to the same eleven places** (the strip of words, the preset buttons, the side list), all equally loud, so nothing says where to look first.
- **The thing people come for, the better prompt, is on no first screen.** The leader's page opens with "prompt length 286 → 1,108 chars", "7 keys the same", "prefix c0%", "behaviour check targets_a_cluster ✓ 5/5".
- **One result is told as five numbers** (33 % → 71 %, +65.0, 75 %, 65 %, +10.0), each against something else, side by side, none marked as the one that counts.
- **The list of campaigns** names each one by a cut-off dataset name and its price, never by what came out: four of them read "house-log-tria…".
- **Workshop words**: "pass stopped triggered", "δ 1.26 logits", "round 3 draw rows the line had read 0", "3 promoted, 1 separated".
- **Half of a wide screen stays empty** while the text beside it is set in 11 px.
- In the code: about 34,400 lines of ts, tsx and css without generated files and tests, for eleven views. `briefs/stage/features.md` § Tangles names the worst.

## The rules

1. **Nothing useful is lost.** `briefs/stage/features.md` (`git fetch -q origin brief/wave-5 && git archive FETCH_HEAD briefs/stage/features.md | tar x`; if it is not there yet, begin with the app itself and look again: it arrives within your first half hour, and no `design.md` is finished without it) lists what a person can do, learn and see move today, each marked core, often, rare or question. In your design every core entry is on the first screen of the place it belongs to, or one press away; often: two; rare: reachable. What you decide to drop you name, with the reason. The nodes, their prompts and
   their knobs stay first-class.
2. **The code gets much smaller.** Measure with `briefs/stage/count.sh` (lines by folder; generated files and tests aside), before and after. A design that rearranges today's components is not one of the six ideas: you replace mechanisms. Aim for ONE of each: one frame that holds any content, one way to open the detail of a thing, one way to say
   a state or a failure, one way to say a number, one list, one chart. What your design replaces is deleted in the same commit, so that at the end the app has one interface, yours. A file kept from today is kept because it is good. **Lines count only beside the coverage table** (§ Hand in): a small app that does half is not a smaller app.
3. **No new dependency.** No component library, no CSS framework, no chart library, no web font from elsewhere.
4. **The page never invents.** It computes no score, no rank and no order; what is not known is said as not known, never 0; every failure is said in the server's words where it happened, with what to do next. A number whose setup has changed is no longer shown as one. The client's data layer (`webapp/lib/api`, `read-cache.ts`, `live-stream.ts`, the served types) is
   sound: keep it unless your design makes a part of it needless. If a small change of what the server serves (a sentence worded once, a field that saves a fold in the page) deletes code on the page, make it in `promptpotter/application/views/` or its neighbours and name it; no engine, no file format, no prompt text changes.
5. **Phone first.** 390 by 844 is designed before 1440 by 900, one column, thumbs, targets of 44 points, nothing that only a hover tells. The wide screen then uses its width.
6. **Alive.** A run in flight is the moment this app is for: rows landing, a candidate falling behind and leaving the race, a new leader, money ticking. Motion always carries a fact, runs on `transform` and `opacity`, and stands still under `prefers-reduced-motion`.
7. **The brand, not a template.** Tokens in `webapp/app/styles/foundation/tokens.css` (change them if your design needs another scale: say so): light is warm bone paper, near-black ink, ONE cobalt accent, oxblood for depth, no orange anywhere; dark is charcoal with bone ink and one amber accent; green means a measured gain and nothing else. Both themes are equals. Type
   sizes and spacing are a scale with few steps, and the largest thing on a screen is the most important one. Quiet notes, loud data. No card inside a card, no row of equal tiles with a number each, no decoration.
8. **Words for the reader.** A sentence before a table; the user's words before the engine's: a person must not need to know what a cycle, a cell, a ruler or an arm is, and the owner must still find the exact term one press deeper. The server words what is served; a better word is changed there, once.
9. **Accessible**: keyboard for everything, visible focus, contrast 4.5 to 1, names on icon buttons, `aria-live` for what moves by itself. No CSS anchor positioning (Safari 17 has to work).
10. **What binds by law or safety stays as it is**: the terms and consent step, sign-in, the account's deletion, who may read what. Restyle them; change no logic.

## The stage

The kit that all six use stands in `stage/` on `out/us1-report`, proven on a cloud machine like yours: `git fetch -q origin out/us1-report && mkdir -p briefs && git archive FETCH_HEAD stage | tar x -C briefs` (`README.md` first): `stage.py lay` fills a data root with an ordinary finished run, a steered fork, a paused and a halted run, optimizers compared, a self-optimizing run with runs inside it and an unfinished check-in; `stage.py serve --live` serves the app over it, every press answered without a network call, one run in
flight at a pace one can watch; `shoot.mjs` takes the pictures and the films. If something of it breaks with your design (it presses today's controls to reach a moment), mend your copy and say so.

**The moments every design shows**, each at 390×844 and 1440×900, light; 3, 4 and 6 also dark:
1. `start`: the empty app, before anything exists. 2. `ask`: a dataset dropped in, its open questions, the price, Start. 3. `live`: a run in flight, mid-round. 4. `answer`: a finished run, the first thing a person sees. 5. `why`: one candidate opened: its change to the prompt, the rows it fixed and broke. 6. `nodes`: the pipeline and the optimizer's own nodes, one opened
with its prompt and knobs. 7. `rows`: which examples still fail, across candidates. 8. `steer`: a hand edit and a fork about to start. 9. `money`: what it cost, by kind and by round. 10. `compare`: two or three optimizers on one task. 11. `self`: a run that optimizes the optimizer, with its inner runs. 12. `trouble`: the halted run. 13. `list`: many campaigns.
14. `account`: keys and usage. 15. `box`: the same thing drawn inside a chat host (`/boxes/`). And two films of 25 seconds each of `live`, one a size.

## How to work

1. **Think before you build.** Look at the pictures of today's app, then open it on the stage. Then write `design.md` (at most 90 lines): your idea in three sentences; the few places there are and how one gets from each to each; the ONE frame, detail, state, number, list, chart; where each group of `features.md` lives; what is deleted; what you doubt.
   **Push it to `wip/<id>` before you write a component**: a session can end at any moment, and whoever goes on starts from your page and your last push.
2. **Build the spine first**: moments 4, 3, 5, 1, 2 on real reads, on the phone. Then the wide screen. Then the rest in the order core, often, rare. If your session will not carry everything, finish fewer places completely rather than all of them halfway, and give each missing feature the place it would have in `design.md`.
3. **Look, then rework.** After each stage open every picture (your Read tool shows images) and write down, as a hard judge who has never seen the app, what is unreadable, equal, cramped, empty, untranslated or ugly. Then change it. Do this at least three times; the report says what each pass changed. A person who has never seen the app must be able to say from picture 4, in ten
   seconds: what came out, how sure that is, and what to do next.
4. `npm run build`, `npm run typecheck` and `npm run lint` pass at the end, and so does `python scripts/gate.py --py` where you changed the server. The web tests of code you deleted go with it; a test of a send that cannot be taken back (a wrong edit, limit or payload; a second press filing twice) keeps its fact on your code. Do not run the full gate, and leave the rules in
   `webapp/CLAUDE.md` as they are: say in the report which of them your design ends.
5. Push `wip/<id>` after every working step. Work until it is good: this is the longest and freest job the project has given out.

## Hand in

- `arc/<id>`: your app, in a few commits that say what each does.
- `out/<id>-report`:
  - `report.md`, at most 60 lines: the idea, what is where, lines by folder before and after, what you dropped and why, what the server serves differently, what is not finished, your own hardest criticism of it. And `design.md`.
  - **`coverage.md`**: every entry of `features.md` by its number, with its mark, `built`, `placed` (only in `design.md`) or `dropped`, where it is, and the presses from a run's page; above it the count of each by mark.
  - `shots/<moment>-390.png`, `shots/<moment>-1440.png`, the dark ones with `-dark`; `films/live-390.webm`, `films/live-1440.webm` with their eight stills each (`films/live-390-1.png` and so on). Under 25 MB together.
- The repository is public: describe no weakness of the released version that somebody could use against a running installation, and show no data but the stage's.

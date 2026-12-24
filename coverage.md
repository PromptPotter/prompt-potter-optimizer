# Coverage: every entry of `features.md`

| mark | built | partly | dropped | all |
|---|---|---|---|---|
| core | 41 | 4 | 0 | 45 |
| often | 43 | 17 | 2 | 62 |
| rare | 17 | 2 | 2 | 21 |
| question | 1 | 1 | 4 | 6 |
| all | 102 | 24 | 8 | 134 |

"Presses" counts from the page of the run. **partly** says what is missing; **dropped** says why. The number is the entry's own.

| # | what a person can do | mark | state | where it is now, or why not | presses |
|---|---|---|---|---|---|
| 1 | Start a new campaign from anywhere, and be told on an empty page what to bring | core | built | Home: "Bring a file"; wide: "New conversation" over the list; the empty page says what to bring | 1 |
| 2 | Bring your examples as a file, any table or JSON with any column names, see it read, choose when the name is taken | core | built | Home: file button or drop anywhere on the page; a taken name offers "use those", "keep both" | 1 |
| 3 | Start from data already on the server, seeing its title and size or why it cannot start | core | built | Home: "Or start from examples already here", what cannot start folded with its reason | 1 |
| 4 | Start again from an earlier starting point, its prompt unchanged, seeing its score and how often it was used | often | built | Home: "Or go again from an earlier start", score and times used | 2 |
| 5 | Run a campaign once more under a new name with a new draw, price first | often | built | "This conversation" box: "Start it once more", price before the press | 3 (typed on the line, or its row in the index) |
| 6 | Pick up an unfinished set-up or throw it away | often | built | its row in the list; "Throw this away" at the foot of the set-up | 1 |
| 7 | Say the task in your own words, or let the assistant work it out from the rows | core | built | set-up: typed on the line while it is the open question, or "Work it out from the examples" | 0 |
| 8 | Watch the assistant work, read what it makes of the data and what would run, ask again when it found little | often | built | set-up: "Potter reads your examples", its assessment, "Ask again" when it found little | 0 |
| 9 | Take its proposals one by one, each beside its evidence, and answer its questions | core | built | set-up: each proposal with its evidence and "Use this" (or Yes and No); questions with their answers as buttons | 0 |
| 10 | See the whole set-up at a glance, what each part says now, the part that needs you standing open | core | built | set-up: the questions first, then one line per part, folded | 0 |
| 11 | See the first rows; name the data; say which column asks, which one answers, and for a file whether the answers are a fixed set | core | built | set-up: first example on top, the columns asked as questions; the rest in the Data fold | 0-1 |
| 12 | Give the list of possible answers, from a column or a file | often | built | set-up, Pipeline fold: from a column or a file | 1 |
| 13 | Change the scoring rule, one line of text for each of its parts | often | built | set-up, Scoring fold | 1 |
| 14 | Say when it must stop: dollars, tokens, rounds, time, or a score surely reached | core | built | set-up, Limits fold | 1 |
| 15 | Know before Start what is missing and how to mend it, the most it can cost, whether machine and backend are ready | core | built | the line says what is missing, then the most it can cost; backend and machine trouble in the set-up | 0 |
| 16 | Start and be taken to the run; when it is refused, get the set-up back with the reason | core | built | Start on the line; a refusal stands in the set-up | 1 |
| 17 | Read in one sentence what it is doing now, and each warning as it comes | core | built | the line of the run box; notices under it as they come | 0 |
| 18 | Follow the examples in the order they are asked: done, now, next | core | built | The examples: the one before, the one being asked, the next two | 1 |
| 19 | See its data, its models, its state, rounds, candidates and lives; once it ended, how, why and what to do next | core | partly | run box and set-up box; the reason of an end and what to do next stand open; "lives" (fresh launches of one run) are not counted out | 0-1 |
| 20 | See which step of the optimizer works at this second | core | built | The steps: the line names the step at work, its row is marked | 1 |
| 21 | Watch several candidates being measured at once, their bars moving | core | built | run box: bars grow in place, marks fill example by example | 0 |
| 22 | See every step of the run as a mark in time, press one to see the whole page as it stood then, come back to now | often | built | "Step by step": press a step, the thread stands as it was then; "Back to now" | 2 |
| 23 | See how many runs are at work, jump to one, or let the page follow the newest | often | partly | the list marks every run at work; no "follow the newest" switch | 1 |
| 24 | Trust that the page follows the run at work and every figure moves by itself, a pulse on what is alive | core | built | everywhere; motion only on what is alive | 0 |
| 25 | Read how the run ended, what it changed and what to do next, as a message | core | built | run box and answer box; both survive a reload | 0 |
| 26 | Read the drafts when a run waits for you, and let it measure them | rare | dropped | no page sets a run to wait for hand-written drafts, so nobody meets it | - |
| 27 | Show a run large across a room | rare | dropped | `/stage/` is gone: the run box at full screen shows the same live run | 1 (full screen) |
| 28 | Who leads, how much better than the start, and how sure that is | core | built | answer box | 0 |
| 29 | Every candidate as a bar, round by round, the leader crowned, each value with its band by pointer or arrow keys | core | built | run box: a bar per candidate, round by round, the picks inked, each with its range; press or arrow keys pick a round. The range in numbers is one press further | 0 |
| 30 | Choose what the bars show: plain or combined score, the leaders only, the share that was replayed | often | dropped | one measure is drawn, the one the server names as the run's; a second makes two charts of one question. The replayed share is in the money box | - |
| 31 | How measuring a candidate ended: on how many examples it stands, that it was stopped early, and why | core | built | candidate box: how it ended in a sentence, marks for each example | 1 |
| 32 | What each candidate was made from, the whole family with its forks, and why a fork was cut | often | built | "What came from what": the way to the best one, then all by round with "from"; forks | 2 |
| 33 | What the start and the pick score on held-out examples | core | built | answer box (unseen examples stand first) | 0 |
| 34 | Which rounds went wrong or crowned nobody, whether the start was healthy, and what to do | often | built | run box: each round's ending in a sentence, its health and advice | 0-1 |
| 35 | How many rounds moved the search, how many are real gains, how much work that took | often | built | run box, foot: rounds with a new best, how many by more than luck, candidates tried | 0 |
| 36 | Compare candidates only on examples they all answered, and choose which | often | built | The examples, "Arrange them": every number read on one round's examples; any set typed under "What came from what" | 3 |
| 37 | Choose that set by a moment inside a round; see who else was read on the start's examples | question | dropped | a second way into 36 | - |
| 38 | Ask "what if": another scoring rule, or nobody stopped early; see who would lead and where the search would have turned, and under the other rule go on from there for real | rare | built | "What came from what", "What if it had been judged another way?", and go on from there for real | 3 |
| 39 | Be told that what you see is such a what-if | often | built | a line over the thread until it is left | 0 |
| 40 | Read the rule every candidate is scored by | often | partly | set-up box, "Every setting it runs with" | 2 |
| 41 | Open a candidate and let go of it again | core | built | any row or bar; the cross closes it | 1 |
| 42 | Choose whose page you read: the best, the newest, a round's leader | often | partly | no switch: each candidate opens as its own box, "Why C4.2?" for the best | 1 |
| 43 | Read its whole prompt and settings, the best one's first of all | core | built | Take this prompt; the full text of any candidate in its box | 1 |
| 44 | See what changed against the start | core | built | answer box, the two texts as one change | 0 |
| 45 | Read the idea behind a new candidate: its claim, the example it cites, the rows it aims at, the exact edits | often | built | candidate box: claim, cited example, exact edits; the rows it aimed at only through the cited one | 1 |
| 46 | Its score, how sure, and whether it truly beat its parent | core | built | candidate box | 1 |
| 47 | Every measured quantity from the start's value to its own, with tokens, replays and cache | often | partly | score, tokens' cost, archive share; not every measured quantity from start to own | 2 |
| 48 | Which examples it fixed and which it broke, each with old, new and wanted answer | core | built | candidate box: fixed, broken, each with old, new and wanted answer | 1 |
| 49 | Copy it as text or data, with its scores or every answer | often | partly | "Take it with you" copies all candidates as text; no copy icon on a single one | 2 |
| 50 | Every example with how hard it is and how well it goes, opening into each candidate's answer; or one candidate's alone | core | built | The examples | 1 |
| 51 | The map of examples against candidates, filling in while it runs | core | built | The examples: one mark per candidate on each row, instead of a separate map | 1 |
| 52 | Show only right, wrong, failed or ungraded answers | often | built | The examples: four presses over the list | 2 |
| 53 | How many examples are never, sometimes or always solved, and the totals | often | built | the line of The examples | 1 |
| 54 | Open one answer: question, wanted, given, error; step to the next or the one before | core | built | an example's box shows asked, wanted and every answer; next, before | 2 |
| 55 | Follow that answer through every step of the pipeline: what went in, what came out, model, time, tokens, cost | often | partly | an answer's box: every step, in, out, model, time, tokens, cost; one scroll instead of four tabs | 3 |
| 56 | Arrange by example, by candidate or flat, rank them, hide the unmeasured | often | partly | order and scope; one candidate's own list from its answers; no flat table | 2-3 |
| 57 | Read every campaign's answers on this data; see which examples came into or left each round | rare | built | "Arrange them": answers of every run; which rounds asked what, how many for the first time | 3 |
| 58 | Pause | core | built | the line | 1 |
| 59 | Start or resume, run just one more round, and know why you cannot | core | built | the line: Go on, Just one more round, Run more rounds, or why not | 1 |
| 60 | Skip the candidate being measured, keeping what it has | often | built | Faster: "Skip C1.3, keep its answers" | 2 |
| 61 | Say how many examples and how many candidates go out at once, up to top speed, for this round or every round | often | built | Faster | 1-2 |
| 62 | See the calls that are out, what holds one up, and at which provider | often | partly | Faster: how many are out, what holds one up; not a list of every call | 1 |
| 63 | Change a candidate's prompt, settings or limits by hand and go on from it, told at each edit what will run | often | built | candidate box, "Change it and go on from here" | 2 |
| 64 | See which numbers no longer hold while you edit: they turn "?" | often | built | the same box: numbers turn "?" while it is edited | 2 |
| 65 | Check a candidate on fresh examples: how many, or the hardest; watch it, stop it, read whether it held | often | built | candidate box, "Check it on more examples" | 2 |
| 66 | Grade the start and the pick on the held-out examples, watch it, stop it | core | built | the line, first press once a run has ended | 1 |
| 67 | Go to a fork, back to its parent or on to the newer one; delete forks that never ran | rare | built | "What came from what": its other lines, clear the empty ones | 2-3 |
| 68 | Know that a run was steered by hand and cannot be repeated exactly | rare | built | run box, the last line under its figures | 0 |
| 69 | Know what you may press, and why not | often | built | beside each control, in the server's words | 0 |
| 70 | The pipeline from question to answer: the example passing through, each step's model, what may change there, pipelines nested inside | core | partly | The steps: a numbered list, not a graph; a nested pipeline is named, not drawn; the example passing through is in 18 | 1 |
| 71 | Open a step: what it is for, its prompt in parts, which version, changed or not; for the best, the newest or a round's candidate | core | built | a step's box, "As run by" any candidate | 2 (one from the steps) |
| 72 | Its settings: which are searched, locked and why, or ignored by the model; the model's price, size and efforts | often | built | a step's box, Settings | 2 |
| 73 | Choose the pipeline's variant, a step's model and settings, add a model | core | built | set-up, Pipeline fold and a step's box | 1-2 |
| 74 | Write a step's prompt in parts, your pipeline's or the optimizer's own | core | built | a step's box in the set-up, "Change it and go on" in a run | 2 |
| 75 | Say what the search may change: a tick for each value, a lock for each part | often | built | the same places | 2 |
| 76 | A library of proven phrases: search, tap or drag one in; see where a phrase came from, reword it, take it out | often | partly | under every prompt you edit: search, press, its source; drag is gone | 2 |
| 77 | The shape of the answer, and which field of it is graded | often | built | a step's box, "The shape of its answer" | 3 |
| 78 | The backend: name, address, whether it answers, how it is connected, calls it repeated, another version than before | rare | built | foot of The steps | 1 |
| 79 | Which optimizer runs, from which paper, in which version; choose it | often | built | set-up; The steps | 1 |
| 80 | Its loop as a graph, for any round | core | partly | The steps lists the loop; what each step did is chosen by round inside the step, not drawn for a round as a whole | 1-2 |
| 81 | What a step was asked, what it answered and thought, call by call | often | built | an optimizer step's box, call by call | 2 |
| 82 | Its settings: what differs from the paper, what each is for, which two fight each other | often | built | its settings with what each is for; two that fight are said on top of The steps | 1-2 |
| 83 | Change or reset them before a start, say what is tried each round and what may be borrowed | often | built | set-up, Optimizer fold | 1 |
| 84 | What the run cost by kind, what replays saved, against its limit | core | built | What it costs | 1 |
| 85 | The same round by round or candidate by candidate, under the bars if you like | often | partly | What it costs, "Round by round"; one candidate's cost in its box; not under the bars | 2 |
| 86 | What the gain cost: points for a dollar and for a candidate, working time for a point | often | partly | points for a dollar in the answer box; not per candidate, nor working time for a point | 0 |
| 87 | Change or lift a limit while it runs, seeing what is used; let it stop after this round | often | built | What it costs, "Its limits" | 1 |
| 88 | Count the average price of a call against the limit, not the highest | rare | built | What it costs | 1 |
| 89 | What your account spent and what is left of the host's allowance | core | built | foot of the list ("You"); on a phone from home | 0-1 |
| 90 | Money, requests and tokens over time, by model or by key | often | built | You: "Where did the money go?" | 2 |
| 91 | Runs at once and campaigns today against their limits, what waits and its place in line; take a waiting run back | often | built | You: "What is left to spend?" | 2 |
| 92 | Use your own provider key | often | built | You: "Whose keys pay?" | 2 |
| 93 | Start several optimizers, or one with other settings, from one set-up, price and time first | often | built | set-up, Optimizer fold, "Compare several optimizers" | 2 |
| 94 | Hold a candidate or another run beside this one, in its own colour in every view, kept in the link | often | partly | "Hold to compare", kept in the link; no colour of its own | 2 |
| 95 | The start, the leader and the held ones in one table; open one | often | built | Compare | 1 |
| 96 | Who won, whether the comparison is fair, who did more for the money, and the next step as a button | often | built | Compare: verdict, fairness, the next step as a button | 1 |
| 97 | The same verdict again after a rename or a move | question | dropped | it opened by itself over what you were doing | - |
| 98 | The held ones example by example, on any quantity or a formula of your own | often | built | Compare, "Measure it another way" | 2 |
| 99 | Pairs with their band and p, the noise, how many more examples would settle it, skill corrected for hardness, two settings crossed, edits ranked | rare | partly | Compare, folds: pairs, noise, examples needed, two crossed, edits ranked; not the skill corrected for hardness | 2 |
| 100 | The inner runs of a candidate as bars: open one, be told you are inside, go back | rare | built | candidate box: the runs it was tried on, each its own box; never photographed (moment 11) | 2 |
| 101 | A round's gain over the last adopted one, and how noisy the reading is | rare | built | candidate box: its difference against the one it had to beat, with its range | 1 |
| 102 | Zoom out to the loop around the pipeline, or in to the pipelines inside it | often | partly | a step names the pipeline it runs; an inner run opens from its candidate; no zoom | 2 |
| 103 | All campaigns at a glance: state, money, rounds, last activity, models, which belong together | core | partly | list: state or result, money, last activity, groups; rounds and models are in the conversation | 0-1 |
| 104 | Open one as you left it | core | built | its row; boxes, folds and scroll as they were left | 1 |
| 105 | Its card without opening it: figures, settings, size on disk | often | partly | "This conversation" after opening it, no card on hover | 2 |
| 106 | Unfold it to forks, candidates and attempts set aside | often | partly | forks and candidates in the conversation, not under the row | 2 |
| 107 | Narrow the list: active or archived, one data set | often | built | typing on home's line narrows by name, data and state; put away ones in a fold | 0-1 |
| 108 | Rename it, group it, archive it, bring it back | often | built | "This conversation" | 2 |
| 109 | Delete it, keeping its results if you want | rare | built | "This conversation" | 3 |
| 110 | Open views side by side, close them, or take a ready-made set | often | dropped | one box beside the thread on a wide screen is the only second view; sets and tabs are gone by the idea | 1 (beside) |
| 111 | Type a view's name to open it | question | built | it became the line at the bottom: any text finds a box | 0 |
| 112 | Share or bookmark exactly what you see; the browser's Back leaves the app | often | built | the hash holds every open box; Back steps back | 0 |
| 113 | Take the result away: a notebook, a deploy file, a folder for an agent, a text or report to paste | core | built | Take this prompt | 1-2 |
| 114 | Read the files a run wrote; copy a step, a round, an answer or an entry as data, and the run's id | rare | built | "Which files did it write?"; copies in the steps and answers | 2 |
| 115 | A round's file drawn as a table of its candidates and answers | question | dropped | the run box and The examples show the same round | - |
| 116 | What takes space on disk; pack, restore or delete stored answers, shown before it happens | rare | built | You: "What takes up space?" | 2 |
| 117 | Sign in, told what an account gives, and land where you were | core | built | its own page, and in the thread's place | 0 |
| 118 | How data is handled, terms, privacy, imprint | rare | built | sign-in; You: about | 2 |
| 119 | Agree to the terms | core | built | gate before anything else, logic unchanged | 1 |
| 120 | Who you are here and what you may do; sign out while runs go on | often | built | You: "Who am I here?" | 2 |
| 121 | Delete your account | rare | built | same box, folded, address typed out | 3 |
| 122 | A token for a program of yours | rare | built | You: keys, "Let a program act for you" | 3 |
| 123 | Follow the host's example run while you have none | often | built | You: "How should it look?"; the example on the empty page | 2 |
| 124 | Light or dark; fold or widen the list | often | partly | theme built; the list does not fold | 2 |
| 125 | Version, maker, licence, support, the last failed requests to copy | rare | built | You: about | 2 |
| 126 | How the page states who made it | question | partly | the raw record alone, folded | 3 |
| 127 | Things announced and not there yet: thinking, web search, code, a search | question | dropped | nothing happened on a press | - |
| 128 | Reach everything by keyboard | rare | partly | every control is a native one with a visible focus; walked by code, not with a screen reader | 0 |
| 129 | Do all of it on a phone: one view at a time, swiped or opened by its word, the list as a screen of its own | often | built | one column; a box takes the whole screen; the list is the home page; no swiping, boxes are pressed or scrolled to | 0-1 |
| 130 | The most urgent problem in one line, with Pause where it helps | core | built | line over the thread; Pause is always on the line below | 0 |
| 131 | That the connection is lost and back, the last figures kept; why there is nothing to see; which record cannot be read | often | built | in its place; last figures kept | 0 |
| 132 | That a link is old or its run gone; why sign-in failed; that an account is switched off | rare | built | in the thread's place | 0 |
| 133 | Announcements of the host, put away one by one | rare | built | empty page and home; all of them under You: about | 0-2 |
| 134 | See one run in a chat app, moving, to read only, choosing among six views | often | partly | `/boxes/`: the same boxes, five kinds (answer, run, money, examples, steps) | 0 |

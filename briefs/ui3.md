# ui3: the map. The machine itself is the interface

You are **ui3**. Read `briefs/common.md`, then `briefs/ui-shared.md` (it wins), then this page (it wins over both). `git show origin/brief/wave-5:briefs/<file>`. The stage comes from `out/us1-report` (`ui-shared.md` § The stage).
**Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`git fetch -q origin release/next && git checkout -B arc/ui3 276af8ceb`).

**The idea.** PromptPotter is a machine with a visible shape: your examples go into your pipeline, its answers are judged, and around that turns the loop that writes new versions, races them, elects one and thinks about what still fails. Today that shape is a small drawing on one tab. Make it the place: **one map, and every fact stands where it arises.** The spend stands
at the node that spends it. The candidates stand where they are written and thin out where the race drops them. The score stands at the judge. The crown stands at the election. What the optimizer thought stands at the node that thought it. You go somewhere by going closer.

**Push it to its end:**
- **Zoom is the navigation**, in three or four clear steps, never a free float in which one gets lost: all campaigns as small living maps · one run's loop · one node, opened in place with its prompt, its knobs, its last calls and what they cost · one call or one answer, as text. Each step has an address; back is the way out; a line says where you are.
- **A run in flight moves on the map**: rows travel through the pipeline and come out right or wrong, candidates race side by side and leave the track, the loop's active part breathes, the leader changes place. This is the picture people should remember the app by. It must also be true: every moving thing is one served fact.
- Seen from the middle distance the map still answers the first question: what came out, how sure, what now. Decide where the result stands (it is the machine's output, so it has a natural place), and make it the largest thing when the run is done.
- **Self-optimization comes for free**: the outer machine's pipeline IS another machine, so its node opens into the same map.
- Comparing optimizers is two or three machines fed by the same examples, side by side.
- Acting happens at the place it concerns: a knob is turned on its node, a candidate is skipped on the track, a line is steered and forked where the prompt is written, money is capped where it leaves.
- On the phone the map runs downwards and a node opens as a full page.

**Where it can fail:** a pretty diagram with the real work still in tables elsewhere; text too small to read at any zoom; the study of 40 candidates by 100 rows (the judge's inside: find its form there). SVG and CSS transforms carry this; no canvas library, no graph library.

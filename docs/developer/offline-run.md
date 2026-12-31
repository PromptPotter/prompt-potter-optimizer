# The offline run — every optimizer end to end, zero spend

`scripts/offline_run.py` runs a real campaign per installed optimizer through the embedded launch (`run_campaign`), bench pass included, with every network edge answered in-process. It is **the one supported way to prove that a change leaves the loop's decisions, or the optimizer's requests, where they were**, and the one way to produce a peer's campaign tree without a provider account. A developer tool, not an entry point.

## Running it

```bash
python scripts/offline_run.py                    # every leg, about a minute on 4 cores; prints the folder
python scripts/offline_run.py --optimizer capo   # one optimizer's legs; --straight, its straight run alone
python scripts/offline_run.py --digests          # the L4 identity digests
```

A **leg** is one small campaign in a process of its own (`scripts/offline_run.py::run_bounded`), with a real store and no model. The run empties its folder and builds each leg fresh into it, `<workspace>/<leg>/`: this tree's own (`scripts/processes.py::legs_home`), or `--into DIR`. A workspace per optimizer, because the archive and the δ ruler pool across a workspace's campaigns. `scripts/offline_run.py::LEGS_AT_ONCE` processes run at once; one past `scripts/offline_run.py::LEG_WAIT_S` is ended and fails the run. A leg's script is its `scripts/offline_run.py::Knobs`, laid in `scripts/offline_run.py::beside`.

**The gate runs it once** (`offline-run`), and every reader after it reads that folder: `journeys` judges the legs. `optimizer-plugin` builds the example's straight run into a folder of its own. CI runs every leg on Linux, and on Windows the suite and the legs that end a process (`scripts/offline_run.py::WINDOWS_LEGS`, `INTERRUPTED`). `pytest tests/journeys` by hand judges the legs the last run left, whatever was edited since: run the builder first.

## Why it cannot be mistaken for a real run

- It writes only into the legs' folder.
- It never bills: every `*_KEY` / `*_TOKEN` is blanked, the provider keys carry a sentinel, every `httpx` transport and `urllib.request.urlopen` is answered locally, and name resolution raises.
- Every campaign it mints is labelled `OFFLINE — …`.

## The legs

A fact in `tests/journeys/` judges what a leg filed; the leg's own process fails only on what it cannot build on (a run that never paused, a scripted drop that never fired). What only its live process sees it files as `read.json` (`scripts/offline_run.py::READ`), unjudged.

| Leg | What it runs |
|---|---|
| `<optimizer>/` | the straight run. Its behaviour, and the package lines it ran (`ran-lines.json`), key its optimizer |
| `unbroken/`, `broken/` | each optimizer's pair on a warm ruler, billed: whole; and pressed, paused inside round 2's walk and resumed, which must decide, ask and pay what the whole one did (`tests/journeys/leg_reads.py::acted_otherwise`). `SKIPS`'s pair is skipped, both runs, and never pressed. In potter's the writer is cut and finishes from its notes, and an answer costs what its prompt does, under a goal that limits it: as right and cheaper wins, as right and dearer loses, more right past the limit loses |
| `capo/seed-1/` | CAPO straight on another draw, whose race settles an arm `locked_in`: its behaviour key hashes both |
| `capo/dropped-replayed/` | a second campaign replaying a reply and a cell whose send was dropped once: the unread bill replays unread |
| `capo/interrupted/`, `interrupted-twice/` | the Ctrl+C contract in a real CLI: `new` under one and two SIGINTs exits 130 with its slot and lock released, and `resume` ends the cycle on one `start-run` |
| `potter/rebased/` | a line forking at every L2 (`scripts/offline_run.py::run_rebasing`): the forks share one budget, L2's steer reaches L1, a dropped arm is shown |
| `potter/gate-lost/` | a launch killed with its ledger open at round 1's arms gate, then resumed: no closed round is entered again |
| `potter/capped/`, `capped-unmeasured/` | the cap lowered with calls out: the search stops past it by at most its last admission's bills; and the same where cells report no cost, so each bill is a floor |
| `potter/capped-at-start/`, `capped-as-written/` | a cap its start leaves too little of for a round's first call, so no round sends; and one lowered as the writer replies, so its reply is never raced |
| `potter/unpriced/` | sends that report tokens and no cost: each priced at its host's listed row, never billed; and the shipped `bench_trigger: manual`: the final test its ending offers is pressed past it and bills the price it said (`scripts/offline_run.py::offer_pressed`) |
| `potter/upgraded/` | a home the last released engine wrote (`scripts/offline_run.py::RELEASED`), which this tree lands: each run it cannot read is set aside whole and listed, every file of it and of the accounts byte for byte; and a campaign of its own, whose routes' first hosts refuse every send (`scripts/offline_run.py::REFUSING`) |
| `nested/l4/` | the L4 fixture (`promptpotter-self/smoke`) in a copy of potter's straight root: an outer campaign whose every cell runs an inner one. Its inner half is the estimator key's corpus |
| `potter/l4-forked-in-walk/` | an L4 outer paused as an inner cell sends, then forked: the fork leaves its parent's tree as it found it and replays what that scored |
| `potter/l4-mixed/` | an L4 outer over potter and CAPO seats: an edit reaches the seat it names, a seat cut in flight is counted and billed |
| `controlled/` | the controlled comparison ([`../architecture.md`](../architecture.md) § The controlled comparison): three roots started in one act, between a foreign and a lone campaign (`scripts/offline_run.py::one_family`, `scripts/offline_run.py::head_to_head_read`) |

**Every leg is held to its records** (`tests/journeys/served_leg.py::INVARIANTS`): what each data root serves at the tree, the dashboard and the head-to-head is compared with its ledger lines and archive rows, read raw. An invariant never compares two folds: a fold's own fault reads alike in both. A rule names the legs that feed it a case, and fails where none was built. A landing plans every root too (`tests/journeys/test_landing.py`).

In a leg's directory:

| Path | What it is |
|---|---|
| `data/` | its data root: browse it with `PROMPTPOTTER_HOME=<leg>/data` on the server |
| `requests/<node>_<call>.json` | every LLM request as sent, beside the fake's answer |
| `trace.json` | `scripts/offline_run.py::BehaviourTrace`: every decision under the trace's own name, canonical (ids by label, hashes by first appearance), each request's hash and the world's version (`scripts/offline_world.py::WORLD`) |
| `bill.json` | what its ledger billed beside what its world answered |
| `run.log` | all its process said |

## Proving parity

**A committed key moves where a decision or a request did.** The whole run regenerates `promptpotter/assets/behaviour_keys.json` and exits 1 on a line `wrote …` where one moved, so the gate is red until the move is committed, and the diff names it.

- An optimizer's key hashes its straight run's decisions and requests, and its members' code that run cannot vouch for, by AST (`scripts/offline_run.py::unrun`; its blind spot: [`architecture.md`](../architecture.md) §0.5). Renaming a local or moving a module leaves it; so does an import re-pointed.
- The estimator's hashes the nested L4 leg's inner half, written into its directory as `estimator_corpus.json`, so a reader opens what the key hashes; two trees' files side by side show what moved it.
- A key that would hash an id cut from a held key is `refused …` and nothing is written (`scripts/offline_run.py::cut_from_keys`): one run proves the file a fixpoint.
- A minor interpreter bump re-keys every built-in once, as CPython's line table moves.

To see what moved, build both trees and compare a leg's traces, which two runs of one tree file byte-identical:

```bash
python scripts/offline_run.py --into /tmp/after          # and in a worktree of the base: --into /tmp/before
diff /tmp/before/potter/trace.json /tmp/after/potter/trace.json
diff -r /tmp/before/potter/requests /tmp/after/potter/requests
```

Requests moving while decisions hold is a rendering change; decisions moving is a behaviour change. A change that should not re-key an inner L4 cell leaves `--digests` equal.

## What is faked, and how

`scripts/offline_world.py` is one LLM provider, one backend and one router over every network edge; the suite's `offline` fixture installs the same one.

- **The bank**: synthetic JustLogic-shaped rows for `justlogic/d234`, written before the session opens.
- **What answers a cell**: one solver on two wires, the model's own for a cell `direct` sends and TermNorm's for a definition naming it; right with probability `k/10`, `k` read off the `Variant <tag>:` marker in the prompt, each draw keyed on the row and on what the prompt decides (`scripts/offline_world.py::FakeBackend.decided`), so a reworded frame moves nothing. Potter's markers follow a script whose stalls fire L2; `FakeBackend(hardness=…)` spreads `k` per row so a δ ruler fits; `FakeBackend(priced=True)` prices a cell by its marker and lets one prompt answer as another.
- **The optimizer LLM** answers by what the request asks (its node, and its round or seed), never by asker, count, wording or arrival order: a structured call gets a minimal valid instance of its schema.
- **The clock**: a held send's wait is answered unslept and no heartbeat ticks; every cell takes the one `CELL_SECONDS` the world serves.

**Adding an optimizer needs nothing here**: it runs as its manifest declares, a folder in the install's `optimizers/` included. `examples/optimizer-plugin/` is that case, and `gate.py --only optimizer-plugin` holds its straight run to the invariants.

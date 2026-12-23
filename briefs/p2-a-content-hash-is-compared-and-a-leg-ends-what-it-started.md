# p2: a content hash is compared, and a leg ends what it started (p2 and p3, one chain)

**ROOT: Proof** (`docs/specs/code-debt-cleanup.md` § R29, § R30: the offline world is the one judge). **p3 is merged here:** both rows live in
one file set (`scripts/offline_run.py` and its page), and each landing there rebuilds every leg cold. **The root sentence:** the judge
hides nothing a leg left behind: neither a hash that moved in what it filed, nor a process still running after it. **Rows it dissolves:**
1. § R29, **"The derived canon masks three content hashes"** (link 1).
2. § R30, **"A pool leg's worker is waited on unbounded"** (link 2). Its Windows half closes on the lander's read
   (§ Lander's checks), never on this chain's word.

**Two links, independent: a stop in one does not hold the other. Judge lane, no key.** Model: Opus. Chain id `p2`. Push only
`wip/p2` (a `wip:` commit about every 20 minutes), `arc/p2`, `out/p2-report`. No paid call, no xdist, no WSL gate.
**BASE:** `origin/release/next` at your claim, after a fresh fetch, WITH p1 landed (`5732c279b`, guard 1). It waits on no
other chain. Start with `git checkout -B arc/p2 <BASE>`; record the sha. Counts were read at `928d7871d`: cite defs, recount.

**FILE SET, by def** (any other file or def is a cut):
- `scripts/offline_run.py`, link 1: `DerivedCanon` (`whole`, its docstring), `Canon.whole`'s comment if it goes stale,
  `seat_names`, ONE new def `_by_name`, its import lines (`laid_chain`).
- `scripts/offline_run.py`, link 2: `Workers` (`run`, `close`, `started`, ONE new method), ONE constant beside
  `TERMINAL_WAIT_S`, ONE new def printing a leg ended at its bound (`run_legs`'s `terminal` calls it for the lines it
  prints today), `lost_launch`'s park, `lost_child`'s spawn.
- `docs/developer/offline-run.md`: one clause in the derived-canon sentence, one in the pool sentence.
- **Never:** `promptpotter/**`, `tests/**`, `scripts/{offline_world,leg_store,last_green,gate,processes}.py`,
  `scripts/gatehouse/*`, `assets/behaviour_keys.json`, a `Leg` row, a knob, what any leg asks or asserts; `Canon.whole`'s value, `extract`.

## House rules
`common.md` binds you; where this brief differs, this brief wins.
1. **No new test function.** Proof is the probes, the printed throwaways (never committed), `gate.py --changed` per link, and
   at the tip `scripts/gate.py --against <BASE>` and `offline_run.py --digests`, at base too.
2. **No designed red but one:** `equals-main`, by link 1's rule (§ What turns red). Any red at base stops you, named.
3. **No lander file:** `CHANGELOG.md`, `roadmap.md`, `code-debt-cleanup.md` ride your report.
4. A refusal of the gate's `surface-ledger` check is a stop, both numbers printed (none is expected: it counts package and
   test lines, and you edit neither). **A moved choice stops you; a print or a name a decision here commands does not.** Read both sides' derived values, take
   out the accepted rule, compare the rest. Never judge by `equals-main`'s colour.
5. A link is one commit naming `p2 link N`. The co-author line names the model you run as.

**GUARDS** (at `<BASE>`, on `scripts/offline_run.py` unless said; any false: stop that link, say which; run `\|` as `|`):

| Guard | `git grep -cE …` | Must print |
|---|---|---|
| p1 landed | `"_call_labels\("` | 3 |
| one mask left, the trace's | `'"<id>"' <BASE> -- scripts tests/journeys tests/rules` | `scripts/offline_run.py` 1 |
| the derived canon falls to it | `"super\(\)\.whole\(v\)"` | 1 |
| the L4 table, one def and one call | `"seat_names\("` | 2 |
| the three waits on a worker | `"worker\.(communicate\|stdout\.readline)\(\)"` | 3 |
| the lost launch parks for good | `"threading\.Event\(\)\.wait\(\)"` | 1 |
| who a leg starts | `"create_subprocess_exec\|subprocess\.(Popen\|run)\("` | 3: the lost launch, the worker, the terminal |
| the names are free | `"LEG_WAIT_S\|_by_name" <BASE> -- promptpotter scripts tests` | nothing |
| both rows stand | `"masks three content hashes\|A pool leg.s worker is waited on unbounded" <BASE> -- docs/specs/code-debt-cleanup.md` | 2 |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Link 1: the derived canon compares every content hash

**Symptoms.** `DerivedCanon.whole` reads a call id by its call and every other 32-hex value as `<id>`. Since p1, what is left under
that mask is content hashes alone, at four tails: `dataset_hash`, `instrument_id`, `config_key`, and the ruler's
`excluded[]` (config keys; the row does not name it). `hash`, its 16-hex twin, already does it right: the name its table
gives, else the value itself. One L4 fact stands behind the mask: an outer's bank hashes each row's pin, whose
`instrument` hashes a treatment, and an outer's `config_key` hashes the cell estimator. Unmasked bare, both would move on
every landing that moves a treatment or the estimator.

**Decided.**
1. **One rule for both widths.** `DerivedCanon.whole` returns `self.calls.get(v) or self.hash(v)`. No `<id>` fallback stays:
   it is the mask. A run-minted id reaching a derived file then differs between two builds and is seen.
2. **`Canon.whole` keeps `<id>`.** The trace's mask is an input of every behaviour key; the derived files are where a moved
   hash is read. (Lead ruling 1.)
3. **`seat_names` names an outer's two wide hashes**, as it names its cell sets: recomputed from filed parts with each code
   digest replaced by its name. `_by_name(o, names)` returns `o` with every string `names` holds replaced.
   - Each drawn bank, once its rows are named: `<bank {stable_hash(_by_name({"rows": bank.banked()}, seats))}>`.
   - Each arm's `config_key` in the outer's round files, off `stores.archive.config(key).node_configs`:
     `<config {stable_hash(_by_name(laid_chain(…), {estimator: "<estimator>"}))}>`.
   - A plain campaign sharing a root with an outer (the nested entry's) reads by such names too. They hash its content, so
     a moved row or configuration still moves them.
   - `instrument_id` (`<dataset_hash>@<estimator>`) needs no entry: `Canon.s` reads each embedded half.
4. **An arm the archive holds no configuration for** (never measured: one on `potter/l4-renamed-rows`) reads as itself, so an
   estimator move prints its key as moved. Say so in the docstring; build nothing for it.

**Trialled** by the brief's writer, on Windows, as a patch over copies of standing homes: this shape re-derived
97 leg workspaces in each of two builds, either side of a treatment move (`928d7871d`, the later build read off its time). At every
path both builds hold, no 32-hex value and no such name differed; none raised; the only `<id>` left was the literal in
potter's prompt text.

**Probes.**

| Check | Before | After |
|---|---|---|
| `git grep -c "super().whole(v)" -- scripts/offline_run.py` | 1 | nothing |
| leaves of every built leg's `derived-values.json.gz` equal to `<id>` or starting `<id>@` | all four tails | none (a longer text holding `<id>` is potter's prompt: `answer_format`, `problem_description`) |
| `python scripts/offline_run.py` (default flags) | `unchanged` twice | `unchanged` twice |

**Proof.** A printed throwaway on a copy of potter's straight workspace, at base and at tip: edit one arm's `config_key` in a
round file, call `file_derived`; base reads alike, tip moves (the row's re-test). The same for `dataset_hash` in
`export.json`. On a copy of an L4 outer: replace the estimator inside the chain and in the table; the `<config …>` name holds.

**Stop-if.**
- Any `trace.json` byte, request or bill moves; `behaviour_keys.json` or `estimator_corpus.json` is written; a `--digests` line differs.
- Two builds of the tip (the second in a fresh clone or an emptied leg store) differ in any derived digest: name the path
  and the value's maker. A minted id is there, and it is named by its table or the link stops; the mask never returns.

## Link 2: a leg ends what it started

**Symptoms.** `Workers` waits on a worker at three sites with no bound: `run`'s `readline`, and `communicate` in `run` (an idle
worker closed before a cold leg) and in `close`. And killing a worker does not end what its leg started: `lost_child`'s
launch parks on an event nothing sets. Trialled on Windows with a hung `gate-lost` leg: the worker ended at the bound, `Workers.run`
returned 1, and **the launch was still alive**. With decision 3 it was gone.

**Decided.**
1. **One bound on all three waits:** a context manager on `Workers` that arms a `threading.Timer` ending the worker, so the
   blocked read or `communicate` returns at the pipe's end, on both platforms. On exit it cancels **and joins** the timer.
   Past the bound is what the timer recorded, never `poll()`: an answer arriving as the bound falls is a failed leg.
2. **`LEG_WAIT_S = 1800.0`, beside `TERMINAL_WAIT_S`, which stays.** They bound different walls: a terminal's verb runs 3 to 7 s,
   a pool leg up to 291 s on the desk (`potter/l4-pin`, a loaded pool; CI's are unread). A rail, never tuned to pass.
3. **The lost launch ends with its leg.** `lost_child` opens its stdin as a pipe; `lost_launch` parks by reading that stdin to
   its end, then `os._exit(1)`. No process is hunted, and `scripts/processes.py` is not touched.
4. **Named.** Past the bound, print the leg's log, the bound and the log's last lines as `terminal` does, through one def the
   two share. `run` returns non-zero, so `ran` counts and names the leg. A worker that does not exit after its last leg is
   ended and printed by that leg's log (`started` keeps it), and `close` raises `SystemExit`, so the build fails and files
   no further entry.

**Probes.** `threading.Event().wait()` in the file: 1 → 0. Waits on a worker outside the bound: 3 → 0.
**Proof (printed, never committed).** Save as `/tmp/p2_hung.py`, run with `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=.:scripts`
from a scratch worktree where `lost_child`, once `parked` is read, writes `launch.pid` and sleeps:

```python
import sys, tempfile, time
from pathlib import Path
import offline_run as run, processes
run.LEG_WAIT_S = float(sys.argv[1])  # 60: the leg alone took 33 s on the desk
ws = Path(tempfile.mkdtemp()) / "gate-lost"; ws.mkdir()
rc = run.Workers().run(["--child", "potter", "--rounds=2", "--rows", str(run.ROWS), "--gate-lost"], ws, run.data_root(ws), cold=False)
time.sleep(2)
print("exit", rc, "; its launch alive:", processes.alive(int((ws / "launch.pid").read_text())))
```

Expect a non-zero exit, the leg named with its log's tail, and `alive: False`; without decision 3, `True`. Also: the same leg
unhung exits 0; a worker made to sleep after its last answer fails the build by its log. End any process you leave.

**Stop-if.** A leg passes the bound on a green tree. A leg's trace, requests or derived values move by this link. The launch's
end needs an edit to `scripts/processes.py`. A leg starts a process the guard does not list.

## What turns red at the landing, and why
| Check | Expected | A regression |
|---|---|---|
| `equals-main` | **RED, link 1 alone, once:** the base's own script files `<id>`. Every leg prints `UNMOVED; derived MOVED` (but `potter/arms-unread/arm-capo`, which held no such entry) on `index.json`, `dashboard.json`, `export.json`, `rounds/*.json` | any trace not `UNMOVED`; `served.json` or `readout.log` moved; an entry outside the rule |
| `offline-run` | green, every entry built cold once (the script is in each leg's key), `unchanged` twice | `wrote`, `refused`, a leg `FAILED` |
| every other check | green | any red |

**The accepted rule**, on the four tails only: `<id>` → that file's own 32-hex value; and in a root that ran an L4 outer, `<id>` → `<bank …>`
or `<config …>`, `<id>@<estimator>` → `<bank …>@<estimator>`. The gate prints only the first moved entry of a file, so **the
report counts every entry by leg and by tail, and prints the count outside the rule: it must be 0.** To check against, a desk
reading of one standing build (`928d7871d`'s, inferred from its time): 23,851 entries on 106 of 107 leg outputs (`dataset_hash` 10,608, `instrument_id` 10,357,
`config_key` 2,431, `excluded` 455). Yours may differ; explain a tail that is not there. Link 2 moves nothing.

**From this landing on**, a chain that moves a bank, an instrument or an arm's sent configuration prints it on these tails. That
is the row's purpose: its lander reads it as commanded or not.

**Keys.** L, T, P, B, SC and `WORLD` hold; `--digests` equal; no step, no data moves. No package line changes.

## Order: who edits the same defs
Read off each brief, patch or branch; "inferred" where said.
- **b2 with b2c:** same file, no shared def (its import block, `Harness`, `Knobs`, `digests`); the import lines may need a hand merge. **r16h's patch** (`Knobs.world`, one
  line; `offline_world.py`), **e2b** (no hunk in the script), **r16f** (no judge file), **h1f** (one opening line), **r19d** (`unrun`,
  `_unvouched`, `_bound`): no shared def. Either order.
- **cmp2a, hcmp:** the comparison legs' defs and leg rows; none of yours. Either order.
- **l4w: shares `seat_names`.** Its patch rewords that def and renames its `cell_key` import, and is not cut yet: **p2 lands
  first, and the patch is cut on it.** l4w's pin loses a field, so an outer's `<bank …>` moves there, as commanded.
- An unlanded `arc/` hunk in one of your defs at claim: stop and name it.

## Lander's checks (the desk, on Windows; the chain claims neither)
1. **The hung leg:** link 2's throwaway, as above, on the landed tree in a scratch worktree. Same prints.
2. **The detached worker.** By source no leg starts one: a terminal runs its own job (`CommandCall.here`) and
   `jobs/spawning.py::start` serves the other doors (inferred: read, not traced). The mechanism, read with a stand-in: a build
   calls `end_children_with_this_process()`, then `subprocess.run(child, timeout=4)`; the child starts a sleeper under
   `spawning._DETACHED` and sleeps; print `processes.alive(sleeper)` one second after the timeout and one second after the
   build exits. The brief's writer read **True, then False**: the kill leaves it, and the build's job object ends it with the
   build. Repeat it: this stand-in is the read that closes the row's Windows half.

## For the lead (recommendation first)
1. **The trace keeps its mask.** Unmasking `Canon.whole` would move every behaviour key to say what the derived verdict now says.
2. **Two bounds, not one:** 300 s would fail a loaded `l4-pin`; 1800 s on a terminal would hide a dead pause for half an hour.

## Report
As `common.md` says, and: each guard; both probe tables; the throwaways at base and tip; the entry counts; the slowest leg
walls you read; `--digests` at both; +added / −deleted.
**Rows closed:** row 1; row 2 less its Windows half, which the lander strikes on check 2. **CHANGELOG** (Development): a parity check
shows a moved dataset, instrument or arm configuration, and a stuck leg fails by name.
**Symptoms, never fixed here:** `_shared` reads a filed answer's address as `<answer>`, whose first half is a config key.

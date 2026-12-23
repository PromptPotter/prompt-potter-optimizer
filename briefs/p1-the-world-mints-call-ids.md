# p1: the judge names each optimizer call (the world's mint of call ids holds)

**ROOT: Proof** (`docs/specs/code-debt-cleanup.md` § R29 and § R30: "the offline world is the one judge"). **Rows it dissolves:**
1. § R29, **"The offline world's call ids are masked, not minted"**: the judge's canon turns every 32-hex id into `<id>`, so
   equals-main cannot tell an arm whose `built_from` names the wrong optimizer call from one naming the right one.
2. § R30, **"A terminal leg's child runs uncapped"**: a real-CLI leg whose pause never stands parks its build until the runner's kill.

**Two links, judge lane, no key.** Model: Opus. Chain id `p1`. Push only `wip/p1` (a `wip:` commit about every 20 minutes), `arc/p1`,
`out/p1-report`. No paid call, no xdist, no WSL gate. **This is a judge chain: it never edits `promptpotter/`.**
**BASE:** `origin/release/next` at your claim, after a fresh fetch; record the sha. Every line and count below was read at
`df33c3038` (B1: the evaluator object and its data migration, b1b2 and b1b3 as one commit): **cite defs, and recount at your base.**

**Keys** (`code-debt-cleanup.md`'s legend, plus SC): **L** the landing key · **T** a treatment digest, cell address or bank cut ·
**P** potter's behaviour key · **B** every built-in's key or `WORLD` · **SC** `SERVED_CONTRACT`. **This chain moves none** (§ What moves).

## Symptoms
1. `scripts/offline_run.py::Canon.s` returns `"<id>"` for any 32-hex value it has no label for (two sites). A call id is
   `uuid.uuid4().hex`, so every one reads `<id>`.
2. In a leg's derived values the masked paths are `rounds/*.json` → `arms.*.built_from[].call_id`, and the served reads'
   `audits[].nodes.*[].call_id`, `current_round.nodes.*[].call_id` and `current_round.candidates[].built_from[].call_id`. An arm built
   from the critique's reply and one built from the generator's read alike; so do base and tip where a change re-points one.
3. Arm keys, cycle ids and snippet ids are already named by the ledger line that places them (`_id_map`, `_cycle_labels`,
   `_snippet_ids`); a call id is the one ledger key the canon names by nothing.
4. `run_legs`'s `terminal` waits on `subprocess.run` with no bound, and `.github/workflows/ci.yml` names no `timeout-minutes`.
5. A terminal leg's exit code is filed (`<verb>.exit`) and never counted in `failed`, so a dead terminal is named only by a journey.

## The root
The judge masks no optimizer call: it names each call id by the call's own identity (node, round, seed), and it bounds every child
it waits on. The mint holds: a call is an event of the world it is made in, minted once by the run that makes it, live or offline.

## Settled: who mints, and what the world is in code (`df33c3038`)
- **One mint.** `promptpotter/application/bench/llm_call.py::_asked` lays `call_id=uuid.uuid4().hex` on its `_Call` before the reuse
  cache is asked (`context.cache.answer`). A live send, a replayed reply (`cached: true`) and a failed or cancelled call all file under
  that one id; a replay never reaches the wire, so nothing below `_asked` could mint for it.
- **What reads it.** Filed: `LLMCallStartRecord`, `LLMCallRecord`, `LLMCallProgressRecord` (`domain/records/llm_calls.py`), and
  `ReplyItem.call_id` inside every `built_from` (`domain/arms.py`; on `arm`, `round_proposed` and `round_closed` lines). Read:
  `round_audit.py::build_node_block`, `dashboard_fold.py` and `narration.py` (open calls), `heartbeat.py::CallBeat`. Each reads it for
  equality alone: no sort, hash, seed or key takes a call id (`joined_items` dedupes whole `ReplyItem`s; `arm_key` hashes position
  and individual).
- **A caller states nothing.** A member receives `Replied.call_id` and hands it back through `Replied.item()`; it never names an id.
- **The world.** The package holds no world object. The offline world (`scripts/offline_world.py::install_network`) is the network
  doors plus three one-binding swaps (`send_pacing.held_wait`, `heartbeat.sleep_measuring_suspend`, `engine_backend.stopwatch`). It
  answers the optimizer LLM by call identity (asker, node, seed, turn: `ByCallIdentity`), and the filed `llm_call` line carries
  that identity (`node`, `round`, `payload.config.seed`).
- **Why the mint stays where it is.** A world-side mint sees no call identity (its doors take no argument), so it would count
  arrivals, which concurrent arms reorder; and it would make a leg's ledger unlike the one a live run writes. The identity it lacks
  is what the judge reads off the line already filed. The defect is the mask, so the fix is the label, on the channel arm keys ride.
- **Not call ids, left alone:** the spend book's `hold_id`, `SendWaiting.send_id`, `ReplayPart.replay_id`, a kept answer's ref
  (`measurement_archive.py`): each names another subject (a hold, a wait, a replay's meter, an answer) and stays `<id>` / `<answer>`.

## FILE SET (any other file is a cut)
- `scripts/offline_run.py`: `Canon.s` (its two `"<id>"` sites read one hook), `Canon` (the hook, beside `hash`), `DerivedCanon`
  (`__init__`, the hook's override), one new def `_call_labels`, `derived_files`, `campaign_derived` (the inner runs' calls); for
  link 2 `run_legs` (`terminal`, and where its futures are read) and one constant beside `TAIL_WAIT_S`.
- `.github/workflows/ci.yml`: `timeout-minutes` on its two jobs (`check`, `windows`).
- `docs/developer/offline-run.md`: one clause where it says what a derived file's canon names.
- `scripts/complexity_ledger.py::BASELINE`: only a row the count passes, its reason in the report.
- **Never:** `promptpotter/**`, `scripts/offline_world.py`, `scripts/leg_store.py`, `scripts/last_green.py`, `scripts/gatehouse/*`,
  `scripts/gate.py`, `tests/**`, `promptpotter/assets/behaviour_keys.json`, a `Leg` row, a knob, a scenario.

## House rules
`common.md` binds you; where this brief differs, this brief wins. It differs:
1. **No new test function.** The proof is the probes, § Proof, `gate.py --changed`, and at the tip `scripts/gate.py --against <BASE>`.
2. **No designed red.** Any red at base stops you, named.
3. **No lander file.** `CHANGELOG.md`, `docs/specs/roadmap.md` and `docs/specs/code-debt-cleanup.md` ride your report.
4. **The holdout is yours and only the defs above.** No scenario changes: every leg runs what it ran.
5. **Entry-point parity:** nothing an entry reaches changes; the judge reads what all five entries file.
6. **No step, no `WORLD` bump.** `landing_key.json`, `behaviour_keys.json` and `estimator_corpus.json` must not move.
7. `--against <BASE>` builds the base's legs itself; base reads run in `git worktree add <scratch> <BASE>`, removed at the end.
8. The co-author line names the model you run as.
9. **A moved choice is a stop; a print or a name a decision here commands is not.** A choice: an arm elected or cut, an order, an
   ending, a fork, a score, a count, which call or cell is sent. Read both sides' `trace.json`, `requests/` and derived files out of
   the leg store, take out the accepted paths (§ What moves) and compare the rest; never judge by `equals-main`'s colour.

## NOT LANDED
`git grep -c '"<id>"' origin/release/next -- scripts/offline_run.py` prints 2, and `git grep -c "_call_labels" origin/release/next
-- scripts/offline_run.py` prints nothing.

## WAITS-ON (at `<BASE>`; any false: stop, build nothing, say which; run `\|` as `|`)
| Guard | Check | Must print (at `df33c3038`) |
|---|---|---|
| B1 landed | `git cat-file -e <BASE>:promptpotter/domain/evaluator.py && echo ok` | ok |
| one mint, in the caller | `git grep -c "uuid.uuid4().hex" <BASE> -- promptpotter/application/bench/llm_call.py` | 1 |
| the mask | `git grep -c '"<id>"' <BASE> -- scripts tests/journeys tests/rules` | `scripts/offline_run.py` 2, no other file |
| the label channel | `git grep -cE "_id_map\(\|_inner_ids\(" <BASE> -- scripts/offline_run.py` | 6 |
| one derived canon | `git grep -cE "DerivedCanon\(" <BASE> -- scripts/offline_run.py` | 2 (the class, and `derived_files`) |
| the hook's twin | `git grep -c "def hash(self, v: str) -> str:" <BASE> -- scripts/offline_run.py` | 2 (`Canon`, `DerivedCanon`) |
| no judge names a call id | `git grep -cE "call_id\|built_from" <BASE> -- scripts tests/journeys` | nothing |
| the trace picks none | read `ROUND`, `LEDGER`, `INDEX`, `HELD_OUT` in `scripts/offline_run.py` | no path ends in `call_id` or `built_from` |
| the terminal waits unbounded | `git grep -c "timeout=" <BASE> -- scripts/offline_run.py`; `git grep -c "subprocess.run(" <BASE> -- scripts/offline_run.py` | nothing; 1 |
| CI names no bound | `git grep -c "timeout" <BASE> -- .github/workflows/ci.yml` | nothing |
| both rows stand | `git grep -cE "call ids are masked, not minted\|A terminal leg's child runs uncapped" <BASE> -- docs/specs/code-debt-cleanup.md` | 2 |
| the world's label | `git grep -n "^WORLD = " <BASE> -- scripts/offline_world.py` | `WORLD = "5"`, or what i2 or a money chain left: record it |
| no other chain's hunk | `git log origin/release/next..origin/arc/<id> -- scripts/offline_run.py` for each open `arc/` | nothing, or name the arc and stop |

**Where the landed tree contradicts a decision below, stop on the green prefix and name the def; never redesign it.**

## Link 1: the canon names each call id by the call it is

### Decided
1. **One hook, as `hash` is.** `Canon.s`'s two `"<id>"` sites return `self.whole(id)`. `Canon.whole` returns `"<id>"`: the trace's
   canon (`extract`) is built as today and labels nothing new, so no `trace.json` byte moves. `DerivedCanon.whole` returns its call
   label where it holds one, else `"<id>"`.
2. **Call labels are held apart from `ids`.** `Canon.__init__` cuts every `ids` key to its 6 to 12 character prefixes (`short`), and
   `minted` reads `short` before it asks `isdecimal`: a random id's all-digit prefix would relabel a count somewhere in a readout,
   on some builds. So `DerivedCanon` takes `calls` as its own argument, matched whole only.
3. **The label is the call's identity, never its arrival order.** `_call_labels` reads `llm_call` lines:
   `<call {node}@R{round} s{payload.config.seed}>`, `R-` where the line files no round. Two lines of one ledger with one
   (node, round, seed) take ` #2`, ` #3` in ledger order (a resume's re-ask is sequential). A `llm_call_start` no `llm_call` closes:
   `<call {node}@R{round} unanswered>`. Concurrent arms append in arrival order (`_ledger` sorts for that reason), so a counter
   would flake; the seed is the world's own key for the call.
4. **Scope is the campaign and its inner runs.** In `derived_files` the map covers every ledger of the campaign (`ledgers`): the
   cycle's own calls bare, another cycle's under that cycle's label (`labels`), so a fork's arm naming its parent's call reads apart
   from one naming its own re-ask. An inner run's calls are named under its cell, as `_inner_ids` names its arms; `campaign_derived`
   hands them in beside `_inner_ids(stores)`.
5. **A call id no ledger line holds stays `<id>`.** Against a side that labels it, the diff shows it. No canon failure is added:
   the other 32-hex values of a derived file (§ Report, rows to file) are no call ids and `whole` cannot tell them by value.
6. **The label must pass the rest of `Canon.s` unchanged** where it lands inside prose (`_SHORT_HEX`, `_CYCLE`, `_CAMPAIGN_ID`). If a
   node name or seed makes a later pattern fire, re-spell the label; never loosen a pattern.

### Probes (`df33c3038` → after; run `\|` as `|`)
| Check | Before | After |
|---|---|---|
| `git grep -c '"<id>"' -- scripts/offline_run.py` | 2 | 1 (`Canon.whole`) |
| `git grep -c "_call_labels" -- scripts/offline_run.py` | nothing | its def and its readers |
| `<id>` under a path ending `call_id`, over every built leg's `derived-values.json.gz` | every such path | none |
| `<call ` in any `trace.json` | none | none |
| `git diff <BASE> -- promptpotter tests scripts/offline_world.py scripts/gatehouse scripts/leg_store.py` | – | empty |
| `python scripts/offline_run.py` (default flags) | `unchanged` twice | `unchanged` twice: no `wrote`, no `refused` |

### Proof (printed, never committed)
Save as `/tmp/p1_probe.py`; run from the repo root at base (in the scratch worktree) and at the tip, after `--against` built both
sides: `PROMPTPOTTER_HOME=$(mktemp -d) PYTHONPATH=.:scripts python -X utf8 /tmp/p1_probe.py <workspace>...`. A `<workspace>` is a
directory of the leg store holding its own `data` root (`data_root`): the script reads that root alone, and the outputs beside it
that hold no `data` of their own, never the other legs nested in the directory. Give it at least: potter's straight workspace,
`potter/resumed`, `potter/healed`, `potter/l4-forked-resumed`, `capo/diverged`, and the nested entry's potter workspace (its L4 leg
files `l4/trace.json` beside that workspace's root; the L4 leg has no root of its own). It copies what it edits.

```python
import collections, gzip, json, shutil, sys, tempfile
from pathlib import Path
import offline_run as run
def calls(o, at=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from calls(v, f"{at}/{k}")
    elif isinstance(o, list):
        for v in o: yield from calls(v, at)
    elif at.endswith("/call_id"): yield o
def outputs(ws, name):  # its own file, and each output beside its root that is no leg with a root of its own
    return [p for p in (ws / name, *ws.glob(f"*/{name}")) if p.is_file() and (p.parent == ws or not (p.parent / "data").is_dir())]
for ws in map(Path, sys.argv[1:]):
    seen, said = collections.Counter(), collections.Counter()
    for filed in outputs(ws, run.DERIVED_VALUES):
        said.update(calls(json.loads(gzip.decompress(filed.read_bytes()))))
    for ledger in (ws / "data").rglob("cycle_events.jsonl"):
        lines = [json.loads(x) for x in ledger.read_text("utf-8").splitlines()]
        seen.update((ledger.parents[1].name, x["node"], x.get("round"), x["payload"]["config"].get("seed")) for x in lines if x["record_type"] == "llm_call")
    print(ws, "calls", sum(seen.values()), "repeats", {k: n for k, n in seen.items() if n > 1}, "seedless", sum(k[3] is None for k in seen),
          "masked", said["<id>"], "labelled", sum(n for k, n in said.items() if k != "<id>"))
    # The re-test: one arm of one round file re-pointed at another call of its own ledger.
    home = Path(tempfile.mkdtemp()) / "ws"
    shutil.copytree(ws, home, ignore=lambda d, names: [n for n in names if Path(d) == ws and (ws / n / "data").is_dir()])
    read = lambda: {p.relative_to(home).as_posix(): p.read_text("utf-8") for p in outputs(home, run.DERIVED)}
    doc = next(p for p in sorted((home / "data").rglob("rounds/*.json")) if any(a.get("built_from") for a in json.loads(p.read_text("utf-8"))["arms"].values()))
    held = json.loads(doc.read_text("utf-8")); arm = next(a for a in held["arms"].values() if a.get("built_from"))
    ids = [r["call_id"] for x in (doc.parents[1] / ".runtime/cycle_events.jsonl").read_text("utf-8").splitlines() if (r := json.loads(x))["record_type"] == "llm_call"]
    arm["built_from"][0]["call_id"] = next(i for i in ids if i != arm["built_from"][0]["call_id"]); doc.write_text(json.dumps(held), "utf-8")
    before = read(); run.file_derived(home)
    print("   a re-pointed built_from in", doc.relative_to(home / "data").as_posix(), "MOVES the derived values" if read() != before else "reads alike")
```

| Line | Base | Tip |
|---|---|---|
| `repeats`, `seedless` | record them (the brief writer's scan of a pre-B1 leg store: 1,038 `llm_call` lines, 31 replayed, 4 failed, no repeat, none seedless, no start left open) | the same |
| `masked` / `labelled` | all / 0 | 0 / all |
| a re-pointed `built_from` | **reads alike** | **MOVES the derived values** |

The script was written from the source, never run: mend what it trips on, keep what it prints. Re-point a name the base spells
otherwise (`DERIVED`, `DERIVED_VALUES`, `file_derived`); it edits no judge file. No link was trialled in a worktree.

### Stop-if
- Any `trace.json` byte, request, bill or served read moves on any leg, or a derived value outside § What moves' rule.
- The default run prints `wrote` or `refused`, or `behaviour_keys.json`, `estimator_corpus.json` or `landing_key.json` differs.
- A label differs between two builds of one tree (run the default build twice; the derived digests are equal).
- `repeats` is non-empty where the repeated lines are not one after another in their ledger, or a call is seedless: the identity is
  not the call's; name the leg and the node, build nothing past the hook.
- The canon raises on a label (`the canon places no minted id` / `no cycle`) and re-spelling the label does not end it.
- A fix needs a file under § FILE SET's **Never**.

**Never a stop:** every `call_id` entry of every leg's derived values moving once from `<id>` to its label; `equals-main` red on
those paths alone; a BASELINE raise.

## Link 2: a terminal leg's child is bounded and named

### Decided
1. **One bound, one constant** beside `TAIL_WAIT_S`, read by `terminal`'s `subprocess.run(timeout=…)`. Size it from the terminal
   legs' measured wall at your base (time `new` and `resume` on both interrupted legs, cold, three times) as a rail well clear of the
   slowest; report the walls and the bound. It is a rail, never tuned to pass.
2. **A child past its bound is a failed leg, named.** `terminal` ends the child and everything it started, prints the leg, the verb,
   the bound and the last lines of `<verb>.log`, and returns non-zero; the timed-out verb counts in `failed[CLI_HOST]`, as `ran`
   counts a pool leg. `interrupted` still files `<verb>.exit`, so the journeys read what they read.
3. **The kill takes the tree.** A terminal's CLI may start its job's worker (`application/worker.py::work`). Where `subprocess.run`'s own kill leaves one alive
   (check on Windows and on Linux), use the door the gate's children already die by (`scripts/processes.py`), reading it, not editing it.
4. **CI states its own bound:** `timeout-minutes` on `check` and `windows`, sized from the gate's recorded wall
   (`docs/operations/gate-readings.md`) as a rail; report the reading you sized it from.
5. **A pool leg's worker is the same wait** (`Workers.run`'s `readline`). Bound it with the same constant if one edit in `Workers.run`
   does it and kills the worker; otherwise it is a row to file (§ Report), not a second mechanism here.

### Probes
| Check | Before | After |
|---|---|---|
| `git grep -c "timeout=" -- scripts/offline_run.py` | nothing | `terminal`'s (and `Workers.run`'s, if bounded) |
| `git grep -c "timeout-minutes" -- .github/workflows/ci.yml` | nothing | 2 |
| printed, never committed: the bound set to a second, the `capo` full entry built | – | exits non-zero, prints `interrupted` (or the twice leg), its verb and log tail; no process of the leg survives |

### Stop-if
- With the real bound, a terminal leg times out on a green tree, on either platform.
- Ending the tree needs an edit to `scripts/processes.py` or `scripts/gatehouse/*`: name it, land decision 1, 2 and 4, file the rest.

## What moves
- **Derived values, on every leg that sends an optimizer call. Accepted by rule, not by path:** a value whose only change is an
  `<id>` becoming a `<call …>` label, whole or inside a string (`Canon.s`'s second site labels an id a string embeds). Symptom 2's
  four paths are where one potter leg holds them; list every path you meet, by leg. Nothing else: no trace, request or bill.
- **L, SC hold:** no package file changes; `call_id: str` keeps its shape on every record.
- **P, B hold:** a fingerprint hashes each straight draw's `decisions` and `requests`, then the un-run code of member and toolkit
  files (`draws_material`, `unrun`, `_toolkit`). No trace path holds a call id (the `<id>`s a trace does hold are `dataset_hash`,
  `instrument_id` and prompt text, untouched: `Canon.whole` is `"<id>"`), no captured request holds one, and no member or toolkit
  file is edited. The estimator hashes the L4 leg's inner half, the same picks. `WORLD` holds: the world is not edited.
- **T holds, and so does every banked L4 cell:** `domain/l4/cells.py::cell_key` hashes the root cycle id, the round budget, the
  treatment digest and the evaluator's part ids; none reads a call id, a judge file or `WORLD`'s line.
- **The leg store rebuilds once:** `offline_run.py` is in the legs' replay key, so every entry is cold on this landing.
- **`--digests`:** every line equal at base and tip.

## Data step
None. No record, file or key changes shape or value: a filed `call_id` stays the 32-hex string its run minted, and a step home reads
as it read. `STEPS` gains nothing; `landing_key.json` must not move.

## Order against the chains beside it
- **i2** (the test world's label leaves the behaviour key): no shared def (it re-points one line each in `digest_names` and
  `digests`, and a comment in `offline_world.py`). Either order. p1 bumps no `WORLD`, so it does not need i2 to stay seat-free.
- **lv1** (what L4 varies is a declared lever of a manifest node): no shared file by the sequence's file list (potter's manifest and
  members, `dispatch/`, `optimizer_contract.py::outer_levers`, `l4/cells`); its brief was unwritten when this one was, so
  **unverified**. Its legs are the lander's appended rows, read by this canon like any other.
- **r19d** (the behaviour key reads what un-run code means, never its spelling): one shared file, `scripts/offline_run.py`, no shared
  def (`unrun`, `_unvouched`, `_bound`, `draws_material`, `behaviour_keys` are its; `Canon`, `derived_files`, `campaign_derived`,
  `run_legs` are yours). It stops on another chain's unlanded hunk in that file, so **p1 lands first and r19d rebases**; its
  `--against` then reads call labels on both sides.
- **r24g** (a cycle named by its address) and **r16h** (a cell's parts are read once) must be out of the judge files at your claim:
  the last WAITS-ON row.
- **After you:** p3 (a leg's state dies with its leg) and p2 (a door for every fact) take the same file.

## For the lead (recommendation first)
1. **The shape: the judge names each call, and the mint holds.** Recommended, as written, and it is the root, not the cheaper
   half. A call id's readers name one ledger line, an event; the closure of what they name is that line, so its key is minted at the
   event and the label is that line read back. The ledger row words the other shape ("the world mints its own deterministic call
   ids, and the canon leaves them standing"). `install_network` could rebind a mint as it rebinds `held_wait` and `stopwatch`, but
   those doors take no argument, and a mint door sees no call identity (node, round and seed live on `LLMCallContext`, in no
   scope): it would count arrivals, which concurrent arms reorder. Handing it the context makes the id a function of
   (node, round, seed), which a resume's re-ask repeats on two lines. Either way it moves no fingerprint. If you want it anyway it
   is a code half (one binding in `bench/llm_call.py`) and a judge half (the swap, a `WORLD` bump), briefed apart.
2. **p1 voids no seat.** The sequence marks it "B, seat: yes" because minted call ids would move every trace's decisions; at B1 no
   trace path holds a call id, and this shape edits no world. So p1's place before gate K (the kept seats' purchase) is only who
   rebases in `offline_run.py`. Recommend p1 → r19d as sequenced. If p1 is late, r19d (which does move every key) lands first,
   before K, and p1 rebases on it and lands whenever, printing every seat's instrument equal.
3. **`built_from` stays out of the trace.** Which reply wrote an arm is a derived value today. Picking it into `ROUND` would put call
   labels in every fingerprint: P, B and T once, before K. Recommend no: the arms' prompts and order are already picked.
4. **Owner of the row below on three masked content hashes.** Recommend p2 (a door for every fact), waiting on this landing.

## Report
As `common.md` says, and: the base sha and each guard's print; both probe tables; the throwaway at base and tip; the terminal
walls, the bound and the CI reading; `--against <BASE>`'s accepted paths by leg (counts); `--digests` at both; +added / −deleted.
- **Rows closed:** § R29 "The offline world's call ids are masked, not minted" (its re-test, worded for the landing: a re-pointed
  `built_from[0].call_id` moves a leg's derived values and equals-main prints both calls); § R30 "A terminal leg's child runs
  uncapped". § R29's and § R30's status lines gain "p1"; keys: none.
- **Rows to file, each under its root:**
  - R29, chain p2, waits on p1, file `scripts/offline_run.py::DerivedCanon`: **the derived canon masks three content hashes**
    (`dataset_hash`, `instrument_id`, `config_key` read `<id>`), so a moved dataset, instrument or arm config reads unmoved. Root: a
    content hash reads by a name its table gives it, as `digest_names` names a 16-hex one. Re-test: an edited `config_key` moves.
  - R30, chain p3, only if Link 2 decision 5 was not one edit: **a pool leg's worker is waited on unbounded** (`Workers.run`).
- **Roadmap § Sequence:** "the offline world mints its call ids" reads "the judge names each optimizer call"; it leaves the list of
  what moves a seat.
- **CHANGELOG:** none for a user. Development: a parity check now shows which optimizer call wrote an arm, and a stuck terminal leg
  fails by name instead of hanging the gate.
- **Symptoms, never fixed here** (package code, outside a judge chain): `scoring/judges/call.py::_sample` mints a `CallBeat` id that
  no `llm_call_start` pairs with, though `LLMCallProgressRecord` says it pairs by `call_id` (no leg sees it: the world ticks no beat).

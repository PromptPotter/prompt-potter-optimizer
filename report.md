# r30i report

[A probes: TAKEN, PYTHONPATH line nothing → 1; "whichever venv" 1 → 1] [A proof 1: TAKEN, 7 of 7 doors import the scratch tree] [A `--against <BASE>`: TAKEN, 86 of 86 legs UNMOVED; derived UNMOVED] [A falsifier (i): TAKEN, control gate-lost `cycle_6505fa170298` vs authored-arm `cycle_a889dd04cd17`; treatment both `cycle_a889dd04cd17`] [A falsifier (ii): TAKEN, control "the data root was written under landing key 24351de7ad4b7980, which no step leaves" (equals-main "filed no base"); treatment builds, gate exit 0] [B probes and Canon calls: TAKEN, `cycle_id[:` 1 → nothing, `_CUT` 3 → nothing, `6-hex` 2 → nothing; calls as the brief, held root `[:12]` `<cycle>` → refused] [B fork-holding legs: TAKEN, 4: capo/diverged (3 forks), potter/forked-drifted, potter/forked-origins (2), potter/rebased] [B1: TAKEN, those 4 `derived MOVED readout.log`, residual 0 on all 7 forks, other files none; 0 moved off the list] [B2: TAKEN, 86 of 86 UNMOVED] [landing key unchanged: TAKEN] [C: TAKEN, potter/criteria/halved no line → UNMOVED; derived UNMOVED; 86 → 87 lines, the 86 byte-equal; `gone` green, `new leg` green, `no base` red] [C2: TAKEN, exclusion read as deliberate; example edit selects optimizer-plugin absent → present, offline-run present → present (served-values' nested builder, both sides), journeys absent → absent; engine edit optimizer-plugin absent → absent; `--changed` built the nested entry alone, 25.1 s] [house rule 1: TAKEN, `ansi.py` alone from B1 on, 1 line each way, nothing before]

BASE `dfe47d0cb` (origin/main last dated Sat Dec 12 01:54 2026 +0100). Arc `arc/r30i`, tip `b34ea3f59`.

| Link | Commit | scripts/ | docs/ | promptpotter/ |
|---|---|---|---|---|
| A | `88376f06f` | +3/−2 | +2/−2 | 0 |
| B1 | `6ed1a1c7b` | 0 | 0 | +1/−1 |
| B2 | `b636f893c` | +9/−14 | +5/−5 | 0 |
| C | `b0da68fb4` | +56/−23 | +1/−1 | 0 |
| C2 | `b34ea3f59` | +5/−3 | 0 | 0 |

`test_lines` 17576 → 17576, `test_facts` 231 → 231, `test_files` 89 → 89; no fact added, none deleted. Store key moved at A, B1, B2 (every entry rebuilt); C and C2 moved check keys only. L, T, P and behaviour keys unmoved: `--digests` equal at base, A, B1, B2 and tip; `behaviour_keys.json`, `estimator_corpus.json` untouched.

**Tip:** `gate.py --py --web --against dfe47d0cb`: 31 green, equals-main red only by B1's design (the 4 legs, residual 0 again against BASE); 83 UNMOVED; no `gone`, no `new leg`. `gate.py --changed` green (23 checks).

**Decided in-run:** link A reads `sys.path[0]` after the insert (a named constant broke ruff's E402 allowance). Link C adds a red `no trace` verdict, the mirror of `no base`, where this tree holds a leg's directory and no trace: `gone` there would hide a loss. C walks each side's workspace, since the controlled entries share one home. Falsifier (ii)'s field went on `operator notices` (`outbound.py::FiledNotice`): a command payload or `CycleStart` field trips a spelling check, and a `CycleIndex` field moves no landing key. Link A's proofs ran on `b7ae8e1fd`, whose tree is the arc's `88376f06f`.

**What A does not fix:** a base older than link A is still built by its own older builder, so its lost children import the invoking tree. The tip's BASE `full/potter` entry was rebuilt that way. Wipes: none. The by-hand evictions removed only my own scratch entries.

## Appendices

**CHANGELOG lines:** "`gate.py --against` builds the base revision with the base's own code in every process." · "The readout's `Initialized` line names its cycle by its whole id." · "`equals-main` names a leg only one side holds, and no longer fails on a new one."

**Rows closed:** **A base build's lost child runs the gate tree's engine** · **A world's child process imports the venv's tree** · r16b item 9 · **h10b Symptom E** · **`ansi.py:68`'s string cut** (and the canon's cut) · **h16d's `_traces` one level deep** · **h16d's any-`no base` red** · **h10b Symptom D**. None is filed in the ledger, so there is nothing to strike.

**Rows to file:** none. Census note: `journeys` alone runs most of `tests/journeys/` (test_straight, test_spend, test_resume, test_landing, test_terminal, leg_reads, conftest), and its `changed_paths` do not name them. These are judge facts, not a scenario, and selecting `journeys` under `--changed` pulls `offline-run`'s every default entry (160–185 s cold here). C2's stop-if leaves that cost for the lead to decide, so `journeys` was not edited.

**Symptoms:** `scripts/gate.py` has no dry-run listing, so C2's selections were read by calling `graph.query` directly (`c2_select.py` below).

**Proof scripts** (verbatim, all in the session scratchpad, uncommitted): `doors267.sh`, `falsifier_i.sh`, `falsifier_ii.sh`, `canon_calls.py`, `fork_legs.py`, `b1_residual.py`, `c_throwaways.sh`, `c_newleg.py`, `c2_census.py`, `c2_select.py`; follow.

Proof 1's throwaway line (scratch `offline_world.py`, after its first promptpotter import), and its tally per door (door, process script, tree):
```
import os, promptpotter as _pp_probe  # THROWAWAY r30i proof 1
with open('<scratch>/doors.txt', 'a') as _f: _f.write(f"{os.environ.get('PP_DOOR', '?')} {os.getpid()} {Path(sys.argv[0]).name if sys.argv else '-'} {_pp_probe.__file__}\n")
     13 base offline_run.py /tmp/wA
      4 base offline_world.py /tmp/wA
     13 gate offline_run.py /tmp/wA
      4 gate offline_world.py /tmp/wA
     13 hand-none offline_run.py /tmp/wA
      4 hand-none offline_world.py /tmp/wA
     13 hand-other offline_run.py /tmp/wA
      4 hand-other offline_world.py /tmp/wA
      1 plugin __main__.py /tmp/wA
      2 plugin offline_run.py /tmp/wA
      1 pytest-none __main__.py /tmp/wA
      2 pytest-none offline_world.py /tmp/wA
      1 pytest-other __main__.py /tmp/wA
      2 pytest-other offline_world.py /tmp/wA
```
Doors: gate = `gate.py --only offline-run` in the scratch tree; base/hand-none/hand-other = `doors267.sh`; pytest-other/pytest-none = `pytest tests/edges/test_reaper.py` (world.py imports offline_run; its `vanished` world child) under PYTHONPATH=<main clone> and none; plugin = `gate.py --only optimizer-plugin`. Each process names `/tmp/wA` (the scratch tree); the venv's editable install names the main clone.

### doors267.sh
```
#!/bin/bash
# Proof 1, doors 2, 6, 7: W's own builder started under three environments; each bumps W's key first.
S=/tmp/claude-0/-home-user-prompt-potter-optimizer/4f98ad35-3da9-547f-b5f8-50d11914e0b2/scratchpad
PY=/home/user/prompt-potter-optimizer/.venv/bin/python
MAIN=/home/user/prompt-potter-optimizer
cd /tmp/wA
for door in base hand-none hand-other; do
  echo "# THROWAWAY key bump $door" >> scripts/offline_world.py
  case $door in
    base)       env PP_DOOR=$door PYTHONPATH=$MAIN VIRTUAL_ENV=$MAIN/.venv $PY scripts/offline_run.py > $S/door-$door.out 2>&1 ;;
    hand-none)  env -u PYTHONPATH PP_DOOR=$door $PY scripts/offline_run.py > $S/door-$door.out 2>&1 ;;
    hand-other) env PP_DOOR=$door PYTHONPATH=$MAIN $PY scripts/offline_run.py > $S/door-$door.out 2>&1 ;;
  esac
  echo "$door exit $?"
done
```

### falsifier_i.sh
```
#!/bin/bash
# Link A falsifier (i): the mint edit alone, in a scratch tree of the base (control) and of link A (treatment);
# the base's full/potter entry evicted, then the gate --against that base; read the base entry's root cycle dirs.
S=/tmp/claude-0/-home-user-prompt-potter-optimizer/4f98ad35-3da9-547f-b5f8-50d11914e0b2/scratchpad
MAIN=/home/user/prompt-potter-optimizer; PY=$MAIN/.venv/bin/python; export PATH=/tmp/uvpin/bin:$PATH
STORE=$MAIN/.gate_cache/legs/full/potter
run() {  # $1 label, $2 base rev, $3 its stored potter home
  local w=/tmp/f-$1
  git -C $MAIN worktree add -q --detach $w $2
  sed -i 's/stable_hash(\[origin_hash, measured_address(declaration)\], length=12)/stable_hash([origin_hash, measured_address(declaration), "r30i-falsifier"], length=12)/' $w/promptpotter/application/initialization/mint.py
  git -C $w diff --stat | tail -1
  rm -rf "$STORE/$3"
  (cd $w && $PY scripts/gate.py --only offline-run,equals-main --against $2 > $S/fals-i-$1.log 2>&1; echo "$1 gate exit $?")
  local home; home=$(git -C $MAIN worktree add -q --detach /tmp/look $2 && cd /tmp/look && env -u PYTHONPATH $PY scripts/offline_run.py --optimizer potter 2>&1 | awk '/^leg potter /{print $3}'); git -C $MAIN worktree remove --force /tmp/look
  echo "$1 base entry $home"
  for leg in gate-lost authored-arm; do
    echo "$1 $leg: $(find $home/potter/$leg -maxdepth 7 -type d -path '*/cycles/cycle_*' -not -name '*_fork_*' | xargs -n1 basename | sort -u | tr '\n' ' ')"
  done
  git -C $MAIN worktree remove --force $w
}
run control dfe47d0cb 264d22d272beac80c0efa76d
run treatment b7ae8e1fd 52077c2fb450abe93efd9e15
```

### falsifier_ii.sh
```
#!/bin/bash
# Link A falsifier (ii): a stepless landing-key move alone (one field added to the keyed row `operator notices` (outbound.py::FiledNotice),
# landing_key.json regenerated, no step), in a scratch tree of the base (control) and of link A (treatment);
# the base's full/potter entry evicted, then the gate --against that base.
S=/tmp/claude-0/-home-user-prompt-potter-optimizer/4f98ad35-3da9-547f-b5f8-50d11914e0b2/scratchpad
MAIN=/home/user/prompt-potter-optimizer; PY=$MAIN/.venv/bin/python; export PATH=/tmp/uvpin/bin:$PATH
STORE=$MAIN/.gate_cache/legs/full/potter
run() {  # $1 label, $2 base rev, $3 its stored potter home
  local w=/tmp/f-$1
  git -C $MAIN worktree add -q --detach $w $2
  sed -i '52a\    r30i_probe: str = ""' $w/promptpotter/infrastructure/outbound.py
  (cd $w && $PY scripts/build_specs.py > /dev/null 2>&1; echo "$1 build_specs exit $?")
  git -C $w diff --stat | tail -3
  rm -rf "$STORE/$3"
  (cd $w && $PY scripts/gate.py --only offline-run,equals-main --against $2 > $S/fals-ii-$1.log 2>&1; echo "$1 gate exit $?")
  grep -m3 -E "which no step leaves|filed no base" $S/fals-ii-$1.log | cut -c1-300
  git -C $MAIN worktree remove --force $w
}
run control dfe47d0cb 264d22d272beac80c0efa76d
run treatment b7ae8e1fd 52077c2fb450abe93efd9e15
```

### canon_calls.py
```
"""Link B's Canon calls: run as `python canon_calls.py <tree>`; prints each token's label or the refusal."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "scripts"))
from offline_run import Canon  # noqa: E402

ROOT, FORK = "cycle_a1b2c3d4e5f6", "cycle_a1b2c3d4e5f6_fork_0badf00d"
canon = Canon({}, {ROOT: "<cycle>", FORK: "<cycle>/R1"})
for name, token in (
    ("held root id", ROOT),
    ("held fork id", FORK),
    ("held root id [:12]", ROOT[:12]),
    ("unheld whole id", "cycle_fedcba987654"),
    ("6-hex cut", "cycle_abcdef"),
    ("8-hex cut", "cycle_01234567"),
):
    line = f"cycle={token}  samples=8"
    try:
        said = canon.s(line)
    except SystemExit as refused:
        said = f"REFUSED ({refused})"
    print(f"{name:20} {token:36} -> {said}")
```

### fork_legs.py
```
"""Link B proof 1: the legs holding a fork that initialized. Run as `python fork_legs.py <offline_run stdout>`:
over each `leg <workspace> <home>` entry, every leg's filed derived-values.json.gz, the label keys holding `/R`
whose readout.log entries hold an `Initialized` line."""

import gzip
import json
import sys
from pathlib import Path

homes = [Path(line.split()[2]) for line in Path(sys.argv[1]).read_text().splitlines() if line.startswith("leg ")]
for home in homes:
    for filed in sorted(home.rglob("derived-values.json.gz")):
        if "/data/" in filed.as_posix():
            continue
        values = json.loads(gzip.decompress(filed.read_bytes()))
        keys = [
            label
            for label, files in values.items()
            if "/R" in label and any("Initialized" in line for line in files.get("readout.log") or [])
        ]
        if keys:
            leg = filed.parent.relative_to(home).as_posix()
            print(f"{leg}: {', '.join(sorted(keys))}")
```

### b1_residual.py
```
"""Link B1 proof 2, byte-level: `python b1_residual.py <base leg lines> <tip leg lines> <fork_legs.py output>`.
Per listed leg and fork key K (the derived-values KEY, never read off the tip's line): the base's readout.log
entries under K, the `Initialized` entry's `cycle=<cycle>` rewritten to `cycle=K` and its words re-sorted as
`offline_run.py::_prose` files them, against the tip's entries under K as a multiset: the residual is the
entries only one side holds. Every other (label, file) of the leg must be equal."""

import gzip
import json
import sys
from collections import Counter
from pathlib import Path


def homes(listing: str) -> dict[str, Path]:
    return {
        line.split()[1]: Path(line.split()[2])
        for line in Path(listing).read_text().splitlines()
        if line.startswith("leg ")
    }


def values(home: Path, leg: str) -> dict[str, dict[str, object]]:
    return json.loads(gzip.decompress((home / leg / "derived-values.json.gz").read_bytes()))


def rewritten(entry: str, key: str) -> str:
    if "Initialized" not in entry.split():
        return entry
    words = [f"cycle={key}" if w == "cycle=<cycle>" else w for w in entry.split()]
    return " ".join(sorted(words))


base, tip = homes(sys.argv[1]), homes(sys.argv[2])
for line in Path(sys.argv[3]).read_text().splitlines():
    leg, _, keys = line.partition(": ")
    owner = leg.split("/")[0]
    then, now = values(base[owner], leg), values(tip[owner], leg)
    others = [
        f"{label} {name}"
        for label in then.keys() | now.keys()
        for name in (then.get(label) or {}).keys() | (now.get(label) or {}).keys()
        if not (name == "readout.log" and label in keys.split(", "))
        and (then.get(label) or {}).get(name) != (now.get(label) or {}).get(name)
    ]
    for key in keys.split(", "):
        was = Counter(rewritten(e, key) for e in then[key]["readout.log"])
        got = Counter(now[key]["readout.log"])
        residual = (was - got).total() + (got - was).total()
        print(f"{leg} {key}: residual {residual}")
    print(f"{leg}: other files moved: {others or 'none'}")
```

### c_throwaways.sh
```
#!/bin/bash
# Link C throwaways, uncommitted: (1) a scratch tree with one leg row deleted, --against link C's commit: `gone`, green;
# (3) one base leg's trace.json moved out of the store by hand: `no base`, red (restored after).
S=/tmp/claude-0/-home-user-prompt-potter-optimizer/4f98ad35-3da9-547f-b5f8-50d11914e0b2/scratchpad
MAIN=/home/user/prompt-potter-optimizer; PY=$MAIN/.venv/bin/python; export PATH=/tmp/uvpin/bin:$PATH
C=aca7efd7e
git -C $MAIN worktree add -q --detach /tmp/tC $C
sed -i '/Leg("potter", HEALED_CUT/d' /tmp/tC/scripts/offline_run.py
git -C /tmp/tC diff --stat | tail -1
cd /tmp/tC
$PY scripts/gate.py --only offline-run,equals-main --against $C > $S/c-gone.log 2>&1; echo "(1) gate exit $?"
grep -E ": against $C: " $S/c-gone.log | grep -v "UNMOVED; derived UNMOVED"
$PY scripts/offline_run.py > $S/legs_tC.txt 2>&1
(cd $MAIN && $PY scripts/offline_run.py > $S/legs_C.txt 2>&1)
capo=$(awk '/^leg capo /{print $3}' $S/legs_C.txt)
mv $capo/capo/warm/trace.json $S/warm-trace.json.aside
$PY scripts/gate.py --only offline-run,equals-main --against $C > $S/c-nobase.log 2>&1; echo "(3) gate exit $?"
mv $S/warm-trace.json.aside $capo/capo/warm/trace.json
grep -E ": against $C: " $S/c-nobase.log | grep -v "UNMOVED; derived UNMOVED"
```

### c_newleg.py
```
"""Link C throwaway (2): this tree's entries against a base lacking a leg this tree builds (the scratch tree with
`potter/healed-cut`'s row deleted, its homes off its `leg` lines). Run from the repo root as
`python c_newleg.py <base leg lines>`: prints the rows not UNMOVED and equals_main's exit code rule."""

import sys
from pathlib import Path

sys.path.insert(0, "scripts")
from gatehouse.offline_legs import _red, moved_against, stored  # noqa: E402
from leg_store import EntriesAsked, where, workspace_of  # noqa: E402

legs = {name: workspace_of(name, entry) for name, entry in where(EntriesAsked()).items()}
bases = stored(Path(sys.argv[1]).read_text())
compared = moved_against(legs, bases)
for leg, moved, files, _ in compared:
    if (moved, files) != ([], []):
        print(f"{leg}: {moved if isinstance(moved, str) else (moved, files)}")
print(f"{len(compared)} legs; exit {int(any(_red(v) for _, *vs, _ in compared for v in vs))}")
```

### c2_census.py
```
"""Link C2's census: every landing-tier check, its changed_paths, and each read outside the engine and scripts/
(a scenario or data it may alone run), with the other checks that read it too. Run from the repo root."""

import sys

sys.path.insert(0, "scripts")
from gatehouse.graph import CHECKS  # noqa: E402

for c in CHECKS:
    if c.tier != "landing":
        continue
    reads = [r for r in (c.inputs() or ()) if not r.startswith(("-", "promptpotter/", "scripts/"))]
    print(f"{c.name}: changed_paths={c.changed_paths}")
    for r in reads:
        others = [o.name for o in CHECKS if o is not c and r in (o.inputs() or ())]
        print(f"    reads {r}  (also read by: {', '.join(others) or 'none'})")
```

### c2_select.py
```
"""Link C2's probes: the checks `gate.py --changed` selects (`graph.query`, `_with_builders` included) for one
changed path. Run as `python c2_select.py <tree> <path>...` from that tree."""

import sys

sys.path.insert(0, f"{sys.argv[1]}/scripts")
import gate  # noqa: E402
from gatehouse.graph import query  # noqa: E402
from gatehouse.selection import Selection  # noqa: E402

for path in sys.argv[2:]:
    args = gate._parser().parse_args(["--changed"])
    checks = [c.name for c in query(args, Selection((path,)))]
    watched = {n: n in checks for n in ("optimizer-plugin", "offline-run", "journeys")}
    print(f"{path}: {', '.join(f'{n} {"present" if on else "absent"}' for n, on in watched.items())}")
    print(f"    selects: {' '.join(checks)}")
```

### Canon calls before (B1) and after (B2)
```
held root id         cycle_a1b2c3d4e5f6                   -> cycle=<cycle>  samples=8
held fork id         cycle_a1b2c3d4e5f6_fork_0badf00d     -> cycle=<cycle>/R1  samples=8
held root id [:12]   cycle_a1b2c3                         -> cycle=<cycle>  samples=8
unheld whole id      cycle_fedcba987654                   -> cycle=<other cycle>  samples=8
6-hex cut            cycle_abcdef                         -> REFUSED (offline run: the canon places no cycle at 'cycle_abcdef' in 'cycle=cycle_abcdef  samples=8')
8-hex cut            cycle_01234567                       -> REFUSED (offline run: the canon places no cycle at 'cycle_01234567' in 'cycle=cycle_01234567  samples=8')
---
held root id         cycle_a1b2c3d4e5f6                   -> cycle=<cycle>  samples=8
held fork id         cycle_a1b2c3d4e5f6_fork_0badf00d     -> cycle=<cycle>/R1  samples=8
held root id [:12]   cycle_a1b2c3                         -> REFUSED (offline run: the canon places no cycle at 'cycle_a1b2c3' in 'cycle=cycle_a1b2c3  samples=8')
unheld whole id      cycle_fedcba987654                   -> cycle=<other cycle>  samples=8
6-hex cut            cycle_abcdef                         -> REFUSED (offline run: the canon places no cycle at 'cycle_abcdef' in 'cycle=cycle_abcdef  samples=8')
8-hex cut            cycle_01234567                       -> REFUSED (offline run: the canon places no cycle at 'cycle_01234567' in 'cycle=cycle_01234567  samples=8')
```

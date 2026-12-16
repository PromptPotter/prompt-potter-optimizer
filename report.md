# r30h report

[link 1 probes TAKEN: 3 of 3 + the Canon calls] [`--digests` and key files equal TAKEN] [`--against 18840fd46`: 86 of 86 legs `UNMOVED; derived MOVED readout.log`, first moved entry the `Initialized` line on every one; 0 legs whose first verdict moved by `<other cycle>`] [proof 3: residual 0 on 92 of 92 filed value sets, 127 entries rewritten] [positive control: 86 of 86 `UNMOVED; derived UNMOVED`, root dirs `cycle_6b83e281b839` (tip) vs `cycle_6ac0036bb169` (control)] [its falsifier at BASE: 85 of 86 `derived MOVED readout.log`; `potter/gate-lost` UNMOVED, a harness escape, Symptoms 2] [holdout diff empty TAKEN] [link 2 NOT BUILT: r30i's] [link 3 census NOT BUILT: r30i's] [`≥` NOT BUILT: r30i's] [`unknown` NOT BUILT: r30i's] [link 4 NOT BUILT: r30i's] [falsifiers red NOT BUILT: r30i's]

**BASE** `18840fd46` (origin/release/next, holds r30g: `DERIVED_VALUES` in 3 files, no `--derived`). `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100. NOT LANDED held (`_FORK_ID` 2; the one `--grep r30h` hit is r30g's own body).

## Link 1: `f4cf286b0` test(gate): the canon labels a cycle id, whole or in the readout's cut
- +42/−21 `scripts/offline_run.py`; docs +4/−3 (`offline-run.md` § Proving parity, `gate-readings.md` r30g's reading); `tests/` 0. `test_lines` 17553 → 17553, `test_facts` 231 → 231, `test_files` 89 → 89.
- Probes: `_FORK_ID|_CYCLE_ID|_fork_labels` 8 → nothing; `minted at random` 1 → 0; `def cycle` 0 → 1. Canon calls: `cycle=<cycle> cycle_final <cycle>`; `cycle_fedcba987654` → `<other cycle>`; `cycle_abcdef` and `cycle_01234567` → `the canon places no cycle at`.
- Gate `--py --web --against 18840fd46`: 31 of 32 green (3 unchanged since green), `equals-main` red by design as above.
- Keys: L, T, P, B unmoved; `--digests` byte-equal both sides; `behaviour_keys.json`, `estimator_corpus.json` diff empty. Store key moved: every entry rebuilt cold once.
- Decided in-run: `Canon.cycle` tells a whole id by length (12 hex before any `_fork_`), one pattern `_CYCLE`, `_CUT` its 6-hex length; `_cycle_labels` keeps the duplicate-fork refusal on forks alone. Proof 3 re-sorts each rewritten entry's words, as `_prose` files them. The `/tmp/hb` base run common.md names was dropped: the brief's `--against <BASE>` builds the base in the store. wip/r30h holds the same tree as a child of the first wip (the squash could not fast-forward it).

Wipes: none. Paid calls: none.

## CHANGELOG line
- `gate.py --against` no longer reads a cycle id that moved as a moved derived file: a cycle id, whole or in the readout's 6-hex cut, reads as its cycle's label, another campaign's as `<other cycle>`.

## Proof 3 script
Run per leg-store pair (`.gate_cache/legs/<kind>/<optimizer>/<base key>` `…/<tip key>`):
```python
"""r30h proof 3: per leg, the base's readout entries with the 6-hex cut labelled equal this tree's (multiset); every other file equal."""
import gzip, json, re, sys
from collections import Counter
from pathlib import Path
CUT = re.compile(r'cycle=cycle_[0-9a-f]{6}(?![0-9a-z_])')
base, tip = (Path(a) for a in sys.argv[1:3])
total = 0
for b in sorted(base.rglob('derived-values.json.gz')):
    rel = b.relative_to(base)
    if not (t := tip / rel).is_file(): print(rel.parent, 'NO TIP'); continue
    bv, tv = (json.loads(gzip.decompress(p.read_bytes())) for p in (b, t))
    residual = len(bv.keys() ^ tv.keys())
    for label in bv.keys() & tv.keys():
        bf, tf = bv[label], tv[label]
        residual += sum(bf.get(n) != tf.get(n) for n in bf.keys() | tf.keys() if n != 'readout.log')
        then, now = bf.get('readout.log', []), Counter(tf.get('readout.log', []))
        total += sum(bool(CUT.search(e)) for e in then)
        then = Counter(' '.join(sorted(CUT.sub('cycle=<cycle>', e).split())) for e in then)  # words stay sorted, as `_prose` files them
        residual += sum(((then - now) + (now - then)).values())
    print(rel.parent, 'residual', residual)
print('entries rewritten', total)
```

## Rows closed
- **The readout prints a root cycle id that `Canon` leaves unlabelled** (r30g's, still unfiled: never file it).

## Rows to file
Under **R30 · The gate and the suite cost only what they guard**:
- **No leg reports a moved root address.** After r30h link 1 the readout's 6-hex cut, the one place a leg showed `mint.py::root_cycle_id_of` moved, reads `<cycle>`; a landing that moves an origin or a measured knob reads `derived UNMOVED` on the id alone. Whether a leg must report it is the lead's call. Re-test: r30h proof 4's control (hash one more constant in `root_cycle_id_of` in a scratch tree; `gate.py --only offline-run,equals-main --against <tip>` reads 86 of 86 `UNMOVED; derived UNMOVED`).
- **A base build's lost child runs the gate tree's engine.** `gatehouse/environment.py:123` re-execs the gate with `PYTHONPATH=<invoking tree>`; `offline_world.py::child` runs `offline_world.py` as the child's script, which imports `promptpotter` (`:33`) before any own-tree path insert (`offline_run.py:54` holds one, too late for it). So where `--against` builds a base entry in its scratch worktree, `lost_child`'s first launch (`gate-lost`, whose cycle the child mints) runs this tree's `promptpotter`, and a landing that moves the engine reads that leg unmoved. Re-test: proof 4's falsifier (the mint edit in a scratch tree of the base, `--against <base>` with the base entry evicted): `potter/gate-lost` reads `derived UNMOVED`, target `derived MOVED readout.log`.

## Symptoms
1. `promptpotter/application/views/render/ansi.py:68`: prints `cycle={v.cycle_id[:12]}`, a string cut, so a fork's `Initialized` line prints its root's 6 hex. Suspected root: the line prints the whole id or a named cut (r24e's `views/**`).
2. `scripts/offline_world.py:33` (child entry) with `scripts/gatehouse/environment.py:123`: the falsifier's one UNMOVED leg. Base entry `full/potter/1467be84…` was evicted and rebuilt during the falsifier run (mtime 13:02, after the control entry's 12:59); its rebuilt `gate-lost` cycle is `cycle_f9d3f915521b`, the control's id (the control's `authored-arm` and `banked-arms` hold it too), while its parent-minted legs hold base ids (`authored-arm` `cycle_a889dd04cd17`). Suspected root: the child line puts its own tree first on the path, as `offline_run.py:54` does for itself.
3. `.gate_cache/legs/straight/example` held one entry only (not in the default plan), so proof 3 read no pair there.

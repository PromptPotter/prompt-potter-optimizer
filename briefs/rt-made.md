# rt-made: a file a program writes is not kept in git

Base: `0ba4626c41` on `origin/base/roots35`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/developer/conventions.md`, `webapp/CLAUDE.md`, `webapp/lib/CLAUDE.md`, `deploy-linux/README.md`, `scripts/gatehouse/graph.py`.

**The root.** The repository keeps files that a script writes from other files of the repository. Each landing rebuilds them, each parallel branch collides in them, a check stands guard over each copy, and most of the last regroup's repairs were theirs. The operator's word: no generated files in the repository. What is made is made where it is needed, once, by one door, or it is not needed.

**The operator's test for each file:** it goes if that brings clarity and simplicity and removes a redundancy, never for its size. A file that fails the test stays, and the report says why.

**The files, with what the reading so far says. Prove or refute each row before you build it.**

| File | Reading | Likely end |
|---|---|---|
| `webapp/lib/api/types.generated.ts` (337 KB, moved by 126 commits between v0.9.0 and v0.9.3) | needed to type-check and to edit the page; `vite build` itself drops types | ignored by git, written by one door before type check, tests and dev; a missing Python env is refused by name, with the command |
| `webapp/components/ui/vendor-marks.generated.ts` with `scripts/build_vendor_marks.py` and the `vendor-marks` check | the marks are SVG files in `simple-icons` and in `webapp/assets/vendor-marks/`; the bundler can import them as text | the file, the script and the check go; the page imports the SVGs; the vendor table stands where it is drawn |
| `docs/specs/data-root.generated.json` (200 KB, 67 commits) | a duplicate: `landing_key.json`, written by the same script, holds a digest of every row, so two revisions' tables already name each row whose shape moved | the file goes with `data_root()`, its description and `_by_row`; the release step and the docs that point at it read `landing_key.json`, and the row's own code for the detail |
| `promptpotter/presentation/api/served_contract.py` | written by `build_ts_types.py`, read by the running app | taken from the source it is written from, at import or at the build of the wheel; no slower start |
| `promptpotter/infrastructure/landing_key.json` | `deploy-linux/update.sh` reads the target's out of git before any of its code runs | stays, with its script and its check. Say so where it is declared |
| `promptpotter/assets/estimator_corpus.json` (380 KB on one line, shipped in the wheel) | the only fingerprint that carries its input; at run time it is hashed against the key beside it and nothing else reads it | the file, its size bound, its hash check and the key file's field go, so all fingerprints are kept alike; the offline run leaves the same data in its own output folder, where a reader opens it |
| `promptpotter/assets/behaviour_keys.json` (277 bytes) | the installed program stamps runs with it; making it takes the whole offline run | stays: it is a measurement, not a copy. Say so where it is declared |
| the size baseline in `scripts/complexity_ledger.py` | a ratchet's memory, not a copy | stays |

Look for more of the kind (`git grep -il "generated"`, and what the gate's regenerators rewrite) and treat them the same way.

**What must still be true.** A fresh clone on Linux and on Windows: the README's and `CONTRIBUTING`'s steps work as they stand or say the one new step. The wheel and its smoke (`publish.yml`), the box's release tree (`deploy-linux/release-tree.sh`; check that Python stands there before the page is built), CI and the gate's `--changed`, `--staged` and `--web` runs all build what they read, once. A served field that the page reads and the server dropped still fails the type check. Nothing on the page moves by a pixel; no request, decision or key of an optimizer moves. If a key file's place in a hash makes a key move, stop and say so in the report before going on.

**It must end smaller,** in lines, in scripts and in checks. No new script beside an old one, no cache of a made file, no second way to make one.

**Proof.** A clean clone in a fresh folder: install, gate, build of the wheel, start of the app from the wheel; before and after, the time of a cold gate and of a commit hook. Pictures of every vendor mark, light and dark, equal to the ones before. In the report: a table of what went, what stayed and why, lines and bytes; and what a reviewer can no longer see in a diff.

**Rules.** Edit no file with a script to get round a hook that refused you. The repository is public: a weakness somebody could use is written nowhere, say only "one finding held back, ask me".

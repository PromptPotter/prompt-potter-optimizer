# The web app untangled, its look unchanged: rules for `un1` to `un4`

Layers that only hand a thing on, a fact with two homes, a hand-made twin of a part the kit has: they go. **The page looks and behaves exactly as before.** The operator likes his page as it is ("don't drastically change the
design"): a pixel that moves, a text that changes, a press that lands elsewhere needs his yes, and nobody answers mid-run. So it is not built; it is one line in your report.

This page wins over `wave-9.md` and `common.md`, which bind you where it is silent; your own stub wins over this page.

- **Model: Opus. BASE: `6aa3c724cce5712a5b921801e882be6f1af209f9`** (`origin/arc/ck18`, checkpoint 18 but for its closing commit): `git fetch origin`, `git cat-file -e 6aa3c724cce5712a5b921801e882be6f1af209f9`, `git checkout -B arc/<id> 6aa3c724cce5712a5b921801e882be6f1af209f9`. Never merge, never rebase.
- **Your work is `briefs/<id>-findings.md`** on the brief branch. Every finding was read by a second person who tried to break it: `why` says what holds, `root_fix` names the smallest shape and what has to be carried over,
  `Re-test` what to press. Check each against today's lines first (the findings were read one checkpoint earlier). Take a smaller shape where you see one, and say so. What a finding calls refused, visible or a proposal is not
  built. Two findings of one root are one commit.
- **Commits:** one a root, each green alone, in the order of your stub. No reflow of a line you do not own, no rename for taste, no new part with one user. A comment that states what the code cannot say moves with its code.
- **Lines:** `webapp/` falls, commit by commit. A root that ends up longer than it began is taken back and named in the report.
- **The look, proven.** `briefs/stage/` on the brief branch is a kit that lays realistic runs without any model and photographs the page (its README first; copy it to `/tmp`, never into the repository; it was last used one
  checkpoint earlier, so where it stumbles over the base mend your copy and say what you changed):
  1. `stage.py lay /tmp/stage` once. A worktree of the base and your own tree each get their `npm ci` (or one `node_modules` linked into the other) and `npm run build`.
  2. Serve both over the same `/tmp/stage`, on two ports, each with `--repo <its tree>` (without `--live`).
  3. `node shoot.mjs --base … --out <dir> --repo <tree> --now 2026-12-25T00:00:00Z`, once light, once with `--dark`: first the base twice, then your tip. `node same.mjs <base> <tip> --out <dir>` says which pictures differ, by
     how many pixels, and leaves a sheet for each. What differs between two takes of the base is noise; any other difference is yours and is undone.
  4. For each `Re-test` the kit's moments do not reach, a small script of your own over `studio` (its head shows how): press, type and use the keys at the base and at your tip, and compare what stands on the page after it.
  Repeat step 3 after every commit that touches a component or a style, for the moments it can reach (`--only`); all of it at the tip.
- **Tests:** none new. A test that mounts what you removed is mended in place or, where it held only the layer, deleted. `tests/`' journeys and the gate are not yours.
- **Docs in the same commit:** `webapp/CLAUDE.md`, `webapp/lib/CLAUDE.md`, `webapp/components/CLAUDE.md`, `docs/specs/webapp-v2.md` and a README wherever they name what you moved; their probes stay true.
- **Shared files,** where two of you touch other lines of one file: `components/ingest/PipelineSetupSection.tsx` (`un1` its `flow` prop; `un2` what it hands to the node surface), `components/files/FileTree.tsx` (`un4`; `un1`
  leaves it, `un4` also makes its `useActivePointer` read direct), `components/pipeline/PipelineStack.tsx` (`un4`), `components/shell/remote/RemoteControl.tsx` (`un1`; its two icons are `un4`'s), `app/styles/domains/chat.css`
  (`un1` the layout rules, `un4` the tints), `app/styles/domains/shell.css` (`un3` the tree-item rules, `un4` the tone rules), `components/shell/sidebar/ForestRows.tsx` (`un3`), `components/CLAUDE.md`.
- **Proof:** `python scripts/gate.py --changed` a commit (it also judges the documents you touch); at the tip `python scripts/gate.py --web` once. No line of `promptpotter/`, `tests/` or `scripts/` moves, so the Python half is not yours: at this base its
  `offline-run` is red on two generated files that the checkpoint's closing commit remakes.
- **Trailer:** `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`. Subjects say in plain English what changed; no chain id in them. Push `wip/<id>` after every commit, `arc/<id>` and `out/<id>-report` at the end. No pull request.
- **Report** (`report.md`, under 40 lines): one line a finding (built, how, −/+; or left, why), the pictures (how many compared, equal, what was noise), net lines, what you saw of the same kind and left, what would need the
  operator's yes.

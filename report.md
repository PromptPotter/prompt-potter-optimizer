# un4: a tree is drawn as it is served, and a style is stated once

Base `6aa3c724c`; `origin/main` last moved Fri Dec 18 12:00:05 2026 +0100. Tip `arc/un4`, eight commits, all under `webapp/`: **+260 / -481**, 34456 → 34235 lines by `count.sh`. No test added, mended or deleted.

## Findings
- **S3** built, +97/-173. The read answers one result per root; `PipelineStack` walks each served tree once into layers that hold their inner layers, so no parent key is looked up. The ledger nit that named the hook was already gone at this base.
- **A5** built, +30/-67. `FileTree.tsx`'s `useActivePointer` read is direct; `Stage` and `CriticalAlertBanner` still use the hook.
- **F1** built, +51/-91, the two icons in the remote control included. `THINK_ICON` and `SEARCH_ICON` keep their own svg, as the finding says.
- **F7** built, +13/-25.
- **F4** built, +2/-27.
- **F5** built, +25/-45. The hover card's `node · key` label stays three text runs: joined into one string, its glyphs moved by a fraction of a pixel.
- **F6** built, +7/-15.
- **F8** built but for three rules, +35/-38. Nine of the eleven triplets are gone. `--color-accent-rgb` stays in both themes for three gradients (`.account-slot.queued`, the file chip in `chat.css`, `.wf-hero-node.llm`): mixed colours blend there in OKLab, one step off. The exact form (`in srgb` in the gradient) is, from memory, newer than the build's Firefox 114.

## The look
- Kit, tip against base: light 44 of 52 equal, dark 39 of 48; empty app 6 of 6 (light). Two takes of the base: 40 of 52 and 40 of 48.
- What differed is the kit's noise: single pixels at rounded corners, at most 2 steps; and `steer`/`steer-start`, where the picture is taken while the dialog still scrolls (base against base differs the same way).
- 27 moments of my own at both builds and both themes: zoom strip, a nested read that fails, waits, or names a nest it could not read, folder flips and picks, the copy button's three faces, remote panel, tools, hover card, storage, About, reduced motion, preload and missing chunk, and one live run replayed from recorded answers. Text and requests equal; pictures equal but for the same noise and, in the missing-chunk message, the chunk's name and the port.
- A sheet of every tone and every mixed tint, on five grounds: 0 pixels differ, both themes.
- **Not looked at:** the box a chat host draws (`/boxes/`). `box.html` is missing from `briefs/stage/`, so the kit's `box` moment fails at the base too. The kit's own `live` moment and films were not taken; the replayed run stands in. No scene held a masked node that is also unknown, a queued job, or a recombination list; the first two rest on the sheet or on reading the rules, the third on reading alone.

## Gate
- `--web` green at the tip. `--changed` red on one check at every commit: `surface-ledger`, `package_lines` 112724 against 112723. No line of `promptpotter/` moves here, so it stands at the base.
- `offline-run`, the full Python half and `equals-main` not run, as the rules say.

## Kit, for its owner
- `box.html` is not on the brief branch.
- `POST /stage/live` failed once with "the following arguments are required: job_id" and worked on the next try. Suspected, not proven: a job id that begins with a dash, read by argparse as an option.
- My copy: `same.mjs` also says by how many steps a pixel differs; `shoot.mjs` takes a `before` hook.

## Seen and left
- `providers.tsx`, `AuthCore.tsx` and `SnippetLibrary.tsx` still draw raw svg; not in F1's list and not checked.

## Needs the operator's yes
- Nothing.

# rt-snip: the snippet library beside every prompt goes (operator, 28 December: yes)

Base: `ad72984a52` on `origin/base/roots20`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5.

It ships empty: no pack comes with the app, potter names none (`packs: []`), no file of the repo holds one, and an account can write no first snippet, since an edit is kept only as the next version of one that stands (`SnippetVersion.supersedes` is required).

**Goes, whole, in one commit:** the panel (`webapp/components/node-surface/SnippetLibrary.tsx`, `PromptWithLibrary.tsx`, `lib/state/snippet-drag.ts`, `lib/derivations/prompt-segments.ts` and what only they use), its styling, the read `/library` and `application/library.py`, `config/prompt_blocks.py`, `domain/prompt_block.py`, the packs' files under `block_packs/` with their two `KINDS` rows, the `packs` setting, `snippet_versions` on a point and in every payload, the refusals and error codes only they raise, their tests and docs (`access-model.md`, `deploy-linux/README.md` and the layer `CLAUDE.md`s among them). Afterwards a prompt's editor is a plain text box for each field.

**Stays:** the phrasings earlier runs earned (`application/optimizers/pools/`, `domain/pool.py`) and the example rows; both reach an optimizer without packs. Where a pool's type carries a pack only for the library, the pack goes from it.

**Size:** an earlier count on a scratch copy read about 1,970 lines gone and 95 back, 79 functions and 30 types fewer. Expect as much; say why if it is less.

**Known:** every optimizer's behaviour key and the landing key move, once. No request and no decision moves: prove it with the offline runs, base against tip. The leg `L4_SEAT_REFUSED` breaks a seat by deleting a pack; it may break the seat another way, which is a re-point you name in the commit body.
**Shared with a chain that runs beside you (rt-acts):** `commands/launching.py`, `SteerForkPanel.tsx`. Touch only the lines that name a snippet.
Pictures, desktop and phone: a node's prompt in the setup page and in the steer panel, before and after. One link.

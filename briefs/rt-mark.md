# rt-mark: who wrote a line is one small icon

Base: `origin/base/roots82`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/decisions.md` (who wrote what), `promptpotter/domain/change.py`. Work on `arc/rt-mark`. Beside you: `rt-goal`, `rt-limit`, `eg-round` (it deletes `webapp/components/node-surface/L1Variants.tsx` and parts of `searchpoint/RoundFacts.tsx`: leave both alone).

**The operator's words** on "Every changed line says who wrote it" ("Drafted by l1_generate (deepseek-v4.1-flash-1214)."): "Everything not too eye-catching; I think this is overdone. To keep the usefulness we can have a very small icon that we use throughout, and one can hover over it and then it's shown. In some particular cases we could also have it by default always expanded. That way we keep the objects, with the potential to be expanded later."

**The end state.** ONE component of the page draws who wrote something, everywhere it is said: `components/setting/Changed.tsx` (the `by` behind a line and the sentence under a changed text), a candidate's facts, the round file, the start's own texts, the setup, the list of what was done by hand. It is a very small icon in the secondary text colour, one glyph per kind of author (a person, a step of the optimizer, the check-in, the dataset, the backend, another campaign), whose hover, focus or tap says the full words the server serves today, model included, through the page's existing `HoverCard` or `Popover`. One prop has it stand expanded, words beside the icon. Expanded by default in one place only: the list of what was done by hand in a run, where who did it is the content. The "hands-on" mark on a campaign's row stays as it is.
- One icon per changed block where one author wrote all of it; behind a line only where authors differ within the block.
- Icons come from `components/ui/icons.tsx`, drawn like their neighbours. Reads by a screen reader ("Written by …"), works by keyboard and on a phone, no layout shift.
- The served words stay one function's (`change.py::author_said`); the terminal, the exports and MCP keep them as text.
- What drew these words apart before goes.

**Size.** The page ends no larger than the base.
**Rules.** One commit. No line in `CHANGELOG.md`. Nothing else changes its look.
**Pictures** on `out/rt-mark-report` beside the report, cropped, framed, light theme: a changed text before and after, the icon with its hover open, the list of what was done by hand.
**Report** (at most 25 lines): each place that said an author before and what it draws now, +/− by file.

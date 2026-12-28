# rt-change: one way to show what changed, everywhere (map, design and a working trial; nothing lands)

Base: `adbbe01b62` on `origin/base/roots42`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/specs/webapp-v2.md`, `docs/specs/backbone-v2.md`, `domain/opt_search_point.py` (`candidate_delta`, "the one diff of two individuals"), `webapp/components/searchpoint/SubjectDiff.tsx`, `webapp/app/styles/foundation/tokens.css`.

**The operator, 28 December,** over a drawing of a pull request card: "we also want to have a central mechanism to display changes. That is a styling feature that could bring a lot of clarity. I want to move to using that in place of whatever problematic way we use at the moment. That is a hard job, though."

**The drawing.** A small card. The old line stands on a dark red row, in monospace, opened by "-". Under it the new lines stand on a dark gold row, each opened by "+":
```
- Classify this ticket.
+ Name the one team that can
+ fix it. Outage beats billing.
```
Nothing else on it: no line numbers, no side-by-side columns, no legend. Elsewhere in the same drawing a changed value is the old one struck through and dim, an arrow, the new one large and gold.

**Today, from a first look; check it and complete it:**
- A candidate's prompt: `SubjectDiff` names the changed keys ("✎ instruction") and then prints the whole new prompt. **What the text lost and gained is shown nowhere**, though the whole product is about better prompts.
- An optimizer's proposed edits have a view of their own (`L1Variants.tsx` `Edits`, `EvidenceDetail.tsx`), and the terminal another (`edits_text`, `views/render/candidate.py`).
- A setting: "Changed from … " with Reset in `NodeKnobsPanel`, "·evolved" in `NodeConfigEditor`, a changed mark on a fork's draft, "Differs on: …" on a comparison.
- A proposal in the chat, a cap that was moved, a rewind, a score from its start to its winner: each words old and new its own way.

**What to deliver, in this order**
1. **The map.** Every place, in the page and in the terminal, that shows or should show an old and a new state: what it shows today, from which served value, and what a person cannot see there. One table, a row a place.
2. **The mechanism, as small as it can be.** One served shape for a change (where it is, what it was, what it is now, who or what made it, absent meaning absent), made in one place at the server off `candidate_delta` and what the settings already hold, and one part that draws it, in two forms: text as - and + lines, a value as old, arrow, new. The terminal prints the same shape. Name what each existing way becomes and which code goes. Refute your own first design once.
3. **How a text is cut into lines.** Prompts are paragraphs, and an optimizer may rewrite one word or all of it. Try the choices on real edits from the offline runs and on long prompts: whole lines, sentences, words marked inside a line. Show where each becomes unreadable (everything red, then everything gold) and what the part does then. The standard library first; no new dependency in the core or the page without saying what it would save.
4. **A working trial** on the two places that gain most, the leader against the start and a candidate against its parent, plus one setting. A long unchanged stretch folds to one quiet line that opens.

**The look.** The drawing's idea in the app's own tokens, light and dark. The sign carries the meaning and the colour helps; measure the contrast of both rows in both themes. The rest of the page looks as it does today. A phone shows the same card at its width, and a copied text carries the signs.

**Look out for:** which two states are compared must be said in words (against the start, against the parent, against what you had); a candidate made from two parents; worked examples and the framing the dataset adds, which are part of the prompt and moved by nobody; an L4 candidate, whose change is in an optimizer's own prompt and settings; a key that is new or gone; a secret or a visitor's view, which must see no more than today; a text of tens of thousands of characters.

**Numbers.** Count by `scripts/complexity_ledger.py` what the trial adds and what the finished move would remove, place by place. The finished move must end smaller in forms, and you say honestly by how many lines it grows or shrinks.

**Overlap.** `rt-step` works on the timeline, and later chains on the settings' editors (`rt-onerow`) and on the buttons (`rt-press`): touch neither; say which order you would land them in.

**Pictures:** each trial place before and after, desk and phone, light and dark, with a one-word edit, a rewritten paragraph and a wholly new prompt. Pictures first in the report, since the operator decides by looking.

**Rules.** No line in `CHANGELOG.md`. You write no judge. No optimizer's request, decision or key moves. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report:** at most 80 lines: the pictures, the recommendation, the map, the landings you would make in order.

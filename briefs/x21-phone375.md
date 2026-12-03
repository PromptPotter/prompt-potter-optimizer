# x21-phone375: the phone account view's ⋯ menu covers its own buttons

A one-link FIX on `release/next`. Where this brief and `common.md` differ, this brief wins:
- **Off:** CENSUS FIRST, digests at base, and equals-main (no engine behaviour moves).
- **Still bind:** everything else in `common.md`.

**Base:** `6894f5a558aa7a5f9ca7f77ae566d357b5f63f48` (release/next, carrying all of x21).

**The red:** `cd webapp && npx playwright test e2e/walk/responsive.spec.ts:40 --project=touch`
(`phone-375 › the account view fits its viewport`). It was green at `79451ecd1` and turned red at the printer chain's
`b8cbc6233`, landed in `3d8bc6e05`.

The landing runner's reading: the served bench sentence ("BENCH FITNESS 0.50 → 0.50") wraps the masthead glance to a
fourth row at 375 px, so the `Account tabs` ⋯ menu (`components/account/AccountView.tsx`, a `ToolbarFold`) opens over
its own buttons. Reproduce it first and confirm or correct that reading from the failure's own output.

**Fix the root, phone first** (operator: design for the phone now). Two candidates; pick by what the reproduction
shows and say why:
- **The glance holds its height at a phone width.** The served sentence keeps one line (overflow, with the full text
  reachable through `ui/HoverCard` or `ui/Term`, never `title=`), so no served text length moves the layout below it.
- **The fold's menu places itself inside the viewport and off its own trigger.** This goes in the `components/ui/`
  primitive, so every fold gains it. Never use CSS anchor positioning (operator ruling).

Whichever you pick, the other widths in `responsive.spec.ts` and `e2e/walk/account.spec.ts` must stay green. Add no
test unless the red one fails to pin the cause. If the glance changes, also run `e2e/walk/` for the masthead.

**Proof:**
- the red spec green at your tip, with every `responsive.spec.ts` width;
- `python scripts/gate.py --web`;
- `python scripts/gate.py --changed`.

**Push:** `arc/x21-phone375` (one commit, `fix(web): …`).

**Report** (`out/x21-phone375-report`, at most 200 words):
- the cause as reproduced;
- the fix and why it was chosen over the other candidate;
- the proof, and +/− lines by area.

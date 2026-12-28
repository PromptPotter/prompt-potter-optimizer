# rt-ask: the page asks for a read by its name, as it already sends a command

Base: `d5b7bf1be7` on `origin/base/roots23`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0 and § 0.5, and the `CLAUDE.md` of each folder you edit. Then `webapp/CLAUDE.md` and `webapp/lib/CLAUDE.md`.

`webapp/lib/api/reads.ts` holds 42 `…Read()` functions. 31 of them only repeat a row the server already generates: `quotaRead()` is `{ ...read("quota-status", readUrl("quota-status", {})), auth: true }`, naming the read twice. The generated file has every route, its query and its answer (`READ_ROUTES`, `ReadQueries`, `ReadAnswers`). The commands lost this layer already (`commands[...]`).

**Wanted:** `useRead(read("quota-status"))`, `useRead(read("draft", { draft_id }))`, slots and query typed from the generated table; the 31 go. A small table holds the few facts a kind really has (asked once; a 404 is an honest empty). The 11 that compute something stay functions: health, nested pipelines, cells, dashboard, evidence, pinned, entry, subtree, earlier steps, round, cycle file.
**A fault it closes:** `auth: true` ("wait until signed in, ask for the session again on a 401") is set by hand, on quota, coupon and backends, and is missing on user settings and drafts, though the server refuses an anonymous asker on every read but `me`. Signed in is the rule and `me` the exception, read from the server's own table if it says so there.
**Then look again:** `webapp/lib/api` and `webapp/lib/hooks` for what only served the 31.

**Size:** expect about 165 lines gone and 45 come; some 60 call sites in 38 files change their spelling. The counting probes in both `CLAUDE.md` files that name `reads.ts` or `hierarchyRead(` follow.
**Nobody who is signed in notices.** Pictures, desktop and phone: a signed-in dashboard and check-in before and after (equal), and the page of somebody signed out.
Another chain (rt-box) edits `PromptFieldsEditor.tsx`, `LimitReconcile.tsx`, `SteerForkPanel.tsx`, the sidebar's campaign row and `Roster.tsx` beside you: there, change the spelling of a read alone. One link.

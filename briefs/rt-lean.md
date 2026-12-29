# rt-lean: what can go, by size, and how the account part comes to stand alone. Read only.

Base: `b4a6341d40` on `origin/base/roots51`. Read `briefs/common.md`, `docs/architecture.md`, `docs/specs/backbone-v2.md`, `docs/decisions.md`, `docs/specs/roadmap.md` § Sequence and § The old ways, `docs/specs/code-debt-cleanup.md` with its § Struck. Build nothing, change nothing. Your product is one report the operator reads in ten minutes and crosses out.

**Why.** A lot of old code has gone, so the shape is visible now. The operator will fork this repository for similar webs: sign-in, a person's own provider keys, user management, allowance, bulletins. Everything that is needless there or here should go: adapters, indirections, settings nobody changes.

**Part 1: what can go.** Walk the package and the web app from the largest area to the smallest (`application/optimizers`, `infrastructure/store`, `application/scoring`, `application/bench`, `infrastructure/llm`, `application/datasets`, `application/views`, then the page). Look for whole things, not lines:
- a class, protocol, registry or wrapper with one implementation or one caller; a type that repeats another's fields; a value carried through three calls to the one that reads it;
- a setting no shipped file, dataset, test or optimizer sets to anything but its default, and that L4 does not edit;
- a served field no page, terminal or export reads; a verb, flag or route nothing calls;
- two mechanisms for one question; a file whose only work is to pass on; a test that guards what a type already does;
- a mechanism whose reason has gone: say which commit brought it and what it was for.
Prove each by a search for its readers over package, page, scripts, tests, skills and docs, not by its look. A thing is worth a line from about 40 lines that would really go; below that, gather them as one line per area.

**Not on the list, decided already:** the n8n connector and both n8n example files, harbor, dspy, dbllmbench, the optimizers beside potter and their comparison, L2/L3/L4, the Bayesian rates, Langfuse as an extra, the websearch entity-profiling copy, `optimized.txt`, formulas, the optimizers' behaviour keys, critique and generation as two calls, every entry point, every fact on a run's log, and whatever stands in § Struck.

**Part 2: the account part standing alone.** Sign-in, keys, allowance, users and grants, bulletins, the admin bot, visits, the server's skeleton, the deploy scripts; in the page, the frame, the account and keys pages, the bulletins. An import count found about 22 modules in four layers. Give:
- the list of files, each with what it needs from campaign code, and whether that need is real (a money fold over campaign folders) or an accident of where a type lives;
- the smallest cut: which files move where, which imports turn round, what the campaign side hands in; the one rule the layer check would then hold;
- what would still tie the two together afterwards, honestly, money first;
- its size before and after. If it cannot end smaller, say so. No framework, no plugin system, nothing for an imagined second web;
- whether R07 (who an account is, is a log) belongs in the same move, before it or after it.

**Report** (`out/rt-lean-report`, at most 110 lines). First a table, largest gain first: number, what it is in plain words, where, lines that go, what a user or developer loses, risk, your word (go, ask, keep). Then part 2. Then the five you would do first and in which order, each naming the files it shares with another. The repository is public: no weakness anybody could use stands in it; hold such a thing back and say only that you did.

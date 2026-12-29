# rt-alone: sign-in, users, tokens and bulletins stand on nothing of a campaign

Base: `4af1e7926c` on `origin/base/roots52`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/rt-lean-report.md` § Part 2 (the measured cut this chain builds), `scripts/gatehouse/layering.py` (`_LADDER`), `infrastructure/store/{read_model,doc,layout,io,root}.py`, `infrastructure/identity/`. Work on `arc/rt-alone`.

**Why.** The operator will fork this part for other sites that have nothing to do with prompts: sign-in, users, tokens, grants, bulletins, and later the keys. "Every unnecessary adapter, every unnecessary line, every unnecessary kind of indirection we want to get rid of."

**The root.** Fourteen files that know no campaign reach 122 modules and 32,000 lines, because the few lines that load one JSON file or one log live in the module that also folds a cycle, and an account's workspace path lives beside a campaign's.

**After.**
1. The half of `read_model.py` that knows no cycle (`Log`, `read_rows`, `read_file`, the tails, `line_view`, `derived` and what they stand on) is a module of its own; what folds a cycle stays. Every importer names the module that holds what it uses: no re-export, no alias. If a name in that half knows a record type of a campaign (`_ARM_MODELS`, `ledger_record`, `Log`'s default reader), the caller hands it in or it stays on the cycle's side: say which you chose.
2. An account's workspace path, and the walk over an account's inner trees, stand where an account can name them without `layout.py`'s campaign half.
3. `domain/spend.py` reads no comparison (`level_text`, `ArmKey` leave `paired_reading.py`).
4. **One folder:** `user_store`, `visit_records`, `private_root`, `outbound` and `app_visits` move into `infrastructure/identity/`, so that a fork takes a folder and not a list. The three API middlewares stay where they are. If the folder's name then no longer says what it holds, propose one word in the report and keep the old one.
5. **The rule that keeps it so** is one new rank in `_LADDER`, before "store": that folder and the store's plain files. The check that exists counts what breaks it. No new check, no new test.

**What it is not.** No interface, registry, plugin or base class. No second landing (`Account` held by `Stores`, the split of `application/account.py`), and nothing of R07. The charge book, the free tier, the command list and deletion stay tied to campaigns; do not loosen them here.

**Look out for:** an import inside a function that was there to break a cycle this cut dissolves goes to the top of its file; a module path that is part of a key, a pickled fold or a data-root row; `docs/` and each layer's `CLAUDE.md` naming a moved file; the page's generated types.

**Prove it.** The import graph of the fourteen before and after, computed (the report before this one says 122 modules / 32,000 lines, and expects 40 / 8,600). The landing key, every optimizer's behaviour key and the offline legs do not move. A data root written at the base loads at the tip, byte for byte the same files. `python -X importtime` of one sign-in route's module before and after.

**Size.** Package lines no larger than the base; `ladder_edges` no larger. Moving a file is no reason to grow it.

**Rules.** Nothing on the page changes. No line in `CHANGELOG.md`. No migration. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (`out/rt-alone-report`, at most 50 lines): the two graphs; what moved where; what still ties each of the fourteen; lines + and −; the second landing's outline in five lines, with what it would remove.

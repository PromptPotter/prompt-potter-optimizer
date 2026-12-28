# rt-patch: every change of a configuration is one patch of one document (R41)

Base: `cd573f681a` on `origin/base/roots9`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/DESIGN-config.md` (§ 1 to 4: this is its slice 3), `briefs/CRITIC-config.md` (§ 3, 5, 6: where the two differ, the critic holds), `docs/specs/backbone-v2.md`, and R41 in `docs/specs/code-debt-cleanup.md`. Slices 1 (the lock), 4 (the finished call) and 5 (one menu) have landed; 2b and 6 are not built.

**The operator:** a fork saves only what was changed. The run data is reset once, with this wave: read one shape.

**The root.** `CampaignConfig` is one document with one fold, and a check-in's edit, a named start, a root, a fork and a rebase each state a change of it in a type and words of their own, with some 150 lines of translators between them. In the end:
- one type, `ConfigPatch` (today's `CampaignLayer` under the name that says what it is), derived from `CampaignConfig`, its node values a patch of a call and never a finished call, so an emptied key stays "emptied" until the fold reads it;
- one word at every door and in every record, `config`: `--set config.…`, `--root A:config.…`, `--config FILE`, the REST body, the page, the embedded run, the filed mint, the filed fork;
- one table of who may set which paths (the critic's, § 3) and one refusal that names the path and where it belongs;
- `ConfigEdit`, `OptimizationOverrides`, `OptimizationLayer`, `ConfigOverrides`, `RootPatch`'s settings, `SplitLayer`, `Environment` and every translator between them go.

**Hold to the critic's repairs:**
- `LaidSpan.over`, `runs` and `start_overlay` stay: a start lies OVER the free tier's values, the campaign under them. Folded into one, a free account's fork silently loses its own pick.
- A definition file, `--config`, the embedded run and the teleprompter may set the budget too.
- `--config FILE` on a named dataset lies over the dataset's own settings, as it does on a check-in.
- A node setting typed for a start whose optimizer no root runs is refused; one typed list shared out among several roots stays as it is.
- A fork that cleared a key its candidate did not send: not mended here, its row stays.

**Checks owed, as one property over any start and not a case each:** a value typed at any door is the value the record holds and the call sends, or the press is refused by its path. Cover a free account's fork that types a value the tier also states, and a fork that names a candidate and types a value.

At most three commits, each ending smaller in hand-written lines, functions and types; the design reckoned about 165 lines fewer. If the type cannot be laid without a second one beside it, stop before that commit and say so.

**A move of a behaviour key is allowed** (an optimizer's key hashes the names its package imports), a move of a decision or a request is not: say which it is.

**Say in the report** every word that changed for somebody who types it (terminal, REST, a dataset file), as before and after: the operator reads that list.

**Files other chains own right now:** what an open page asks (`application/evidence/`, `application/{read_params,cycle_reads}.py`), a run's fold (the ledger's lines and scopes, `StandingRound`, `EarnedRounds`), and the web app's pages. Your web edits are the payload's builder (`node-config.ts` and what calls it) and generated types; elsewhere a renamed import and nothing else. The start of a run (`commands/launching.py`, `jobs/launcher/`) landed in your base: yours to read and to edit where it lays a patch.

**First, no commit:** one table of every place that builds, translates or reads a change of a configuration at your base, with what replaces it. Where the design's symbol is already gone, say so and go on.

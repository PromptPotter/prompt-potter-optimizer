# rl1: an upgrade from v0.9.2 loses nothing unsaid, refuses by name, and has a way back

You are chain **rl1**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`), then `docs/decisions.md` § 0011. This stub wins over all.

- **Model: Opus.** Your files: `application/maintenance/`, `infrastructure/data_root.py`, `deploy-linux/`, the `land-data` verb and its help, § 0011, the lines on the
  upgrade in the CHANGELOG, the deploy README and `docs/operations/persistence-and-state.md`. `domain/records/money.py` is `rm1`'s: no edit there.
- **The owner's rulings stand above every finding:** no migration code, ever: no translator, no reader of two shapes, no old field kept beside a new one. Run data and
  caches may be wiped, on a command. Accounts, logins, keys, terms, grants, money and what a person uploaded survive.
- **What an upgrade really meets:** an archive of banked answers, and uploaded datasets that state `campaign.scoring`. Head-to-head holds, old refund lines, `groups/` and
  `judge_reuse/` are rare. So the archive and the uploads come first; the rest must refuse by name.
- **The shape I want, in five moves. Take a smaller one if you find it, and say so:**
  1. **No paid answer goes without a command that named it.** A landing at an entry (a server's or a verb's own start) that would drop cached or banked answers
     refuses and names `land-data`. `land-data --dry-run` prints how many answers of each kind it would drop and the dollars they state, before anything else;
     `land-data` does it. § 0011's "only a cache that does not load is dropped unasked" is rewritten to that.
  2. **An uploaded dataset that does not load never refuses the landing.** It is kept byte for byte and named in the plan and the summary; the dataset list already
     shows such a definition as blocked with its reason (`application/datasets/startability.py`): prove that it does for `campaign.scoring`, at every door.
  3. **Under `--reset`, a file no row names is moved, not refused:** into one folder beside the data root, named in the plan and the summary. Without `--reset` it still refuses.
  4. **A money line that does not load still refuses, by name and exit 3,** never as a raw read error: the plan names the survivor before it computes a refund.
     The hand edits for an old head-to-head hold and an old refund line stand once in the CHANGELOG's upgrade part, and the refusal points there.
  5. **`update.sh` copies the data root aside before it lands** (same volume, services stopped, the copy's path printed, an old copy of its own replaced only after the new one
     stands), and the way back it prints restores that copy and starts the release before. No text may promise a way back that needs less than that.
- **The texts are part of the work:** every place that says what survives says the same, true thing (the help, the script's header, the README, the CHANGELOG, the ops page).
- **Proof, beside the scratch scripts:** build one home with v0.9.2's own code (`git worktree add` at 906c28cbb in your sandbox) that holds banked answers, cached optimizer
  replies, two uploads, a head-to-head hold, a `groups/` file and a refund line, and drive `update.sh`'s landing steps over a copy of it: the dry run, the landing, the way back.
  Quote what each printed.
- `tests/edges/step_homes/` may be used, not extended.

## 1. Landing from v0.9.2 deletes every account's paid measurement archive and all cached optimizer answers, with or without --reset, while the release says they are kept
`promptpotter/domain/archive_row.py:82` · blocks_release, introduced

**What happens.** State: any data root v0.9.2 wrote that holds measured cells. No answer row loads under both releases: v0.9.2 requires the key `grading` (its archive_row.py:101) and always writes it (:115), and the candidate refuses any row that has it (archive_row.py:82-83). Path: `plan_landing` counts those rows as unloadable CACHE rows (landing.py:376), then `apply_landing` rewrites every cell file without them (landing.py:583 -> data_root.py:466). Every cached optimizer reply goes the same way (landing.py:581), because `sends` is now required (infrastructure/llm/base.py:135); so did all sampled fold rows. It also happens without `--reset`, so clearing run data on v0.9.2 first does not save the caches.

Outcome: the loss is irreversible, and each cell must be bought again when next needed. The configs and the index do load and stay, so the index now claims measurements that no longer exist.

What the release says instead: `land-data --reset` help, "keep every survivor and cache" (presentation/cli/main.py:618); CHANGELOG:52, "Banked answers are graded again, never bought again, except a self-optimization run's inner cells"; CHANGELOG:150, only optimizer answers with an unpriced attempt or no stated cost are cleared. The lists of what is dropped (CHANGELOG:72, deploy-linux/README.md:226-230, the update.sh header) omit both caches. The only true word is a tally line of the dry run (update.sh:207), and the script goes on to stop the services (:211) without asking.

This is not the accepted 'run data is never migrated': these files are CACHE rows, and code-debt-cleanup.md does not mention the loss.

**What the second reader found.** Ran both releases on scratch copies of the desk's v0.9.2 archive. v0.9.2 loads them. The candidate's `land-data` (exit 0, 'landed') removed 48 of 48 rows with all 12 cell files ('a filed answer declares no grading') and 22 of 22 cached optimizer replies. A fresh copy under `land-data --reset` lost 24 of 24 rows and 22 of 22 replies. Every one of the desk's 250,397 archive rows (3,016 files, 493 MB) carries `grading`, so all of them go.

The drop itself is deliberate: it is the CACHE fate, decisions.md 0011 'only a cache that does not load is dropped unasked'. What blocks is that the release promises the reverse, in two lines this diff adds to [Unreleased]. CHANGELOG:52 says 'Banked answers are graded again, never bought again, except a self-optimization run's inner cells'. CHANGELOG:150 clears only replies with an unpriced attempt or no stated cost (0 of the 22 are) and says 'cached judge answers are all kept'. Also wrong: docs/operations/persistence-and-state.md:40 ('`compact-archive` is the only verb that can destroy a measurement') and :65, and the `--reset` help (main.py:618).

The only notice is the dry run's tally, and update.sh:202-214 goes from dry run to landing without asking. Without a backup it cannot be undone. The index sub-claim is weaker than stated: the index lines do stay, but `archive-inventory`, the one reader I ran, shows 0 answers.

**A fix it proposes.** Text only, no reader of the old row: CHANGELOG:52, :72 and :150, persistence-and-state.md:40 and :65, the `--reset` help and the lists in the deploy README and update.sh say that this release drops every banked answer and cached reply once, and that they are bought again when next needed.

**Ruled:** the loss itself is accepted (those answers cannot be read by this release); that it happens unsaid is not.

## 2. One head-to-head ever started on v0.9.2, by any account, makes the whole box's upgrade fail, --reset included, and no way out is named
`promptpotter/domain/records/money.py:79` · important, introduced

**What happens.** State: any account started a head-to-head on v0.9.2 (the webapp check-in's Head-to-head step, the CLI, the API or an embedded run). v0.9.2 then files a hold with `on: "group"` in that account's `money_book.jsonl` (mint.py:502-513 -> campaign_store.py:345), and the line stays after its release.

Path: the candidate's `HeldOn` no longer admits "group". The money book is a survivor, so `--reset` does not pass it either: `land-data --dry-run --reset` exits 1, update.sh prints "not landed" and v0.9.2 keeps serving.

Outcome: nothing is lost, but the box cannot be upgraded. No text names a hand edit, although docs/decisions.md section 0011 says a release that moves a survivor's shape names the edit that keeps it. In a scratch copy, removing the hold's two lines (it binds `{}`) cleared this refusal, and the landing then stopped on `groups/<id>.json` (third finding).

This depends on what the box's accounts did; the desk's own book has no such line. Read-only check on the box: grep -l '"on":"group"' <DATA_DIR>/projects/*/money_book.jsonl

Only the narrowed literal is new. That the planner raises (exit 1) instead of giving the named survivor refusal (exit 3) is the same in v0.9.2.

**What the second reader found.** Filed v0.9.2's own head-to-head hold (`CampaignStore.hold_group`, which every head-to-head start calls through mint.py:502-520) and its release into a scratch book. v0.9.2 lands that root. The candidate's `land-data --dry-run`, `--dry-run --reset` and `--reset` all exit 1: 'on: Input should be account, campaign, cycle or campaign_name ... it blocks _Bills'. Its server entry (`land_at_entry`) refuses the same way, so a desk install does not start either.

Traceback: landing.py:451 -> `_refunds` (:342) -> account_spend.py:116 reads every account's book even when nothing is refunded, and raises before the plan can name the survivor. That eager read is the same in v0.9.2; the narrowed literal (f5aa73625) is new.

Nothing is lost, and update.sh leaves v0.9.2 serving. A way out exists: with the hold and its release deleted, the root lands (exit 0), and neither line carries money. No text names it, though decisions.md 0011 says a release that moves a survivor's shape names the hand edit, and the message points back at the command that just failed. The desk's book has no such line; whether the box has one was not read.

**A fix it proposes.** Name the hand edit in the CHANGELOG and the deploy README's update section: in each `projects/*/money_book.jsonl` delete every hold with `"on":"group"` and the release of the same `hold_id`. In `plan_landing`, do not compute `_refunds` over a book that did not load, so the plan refuses by name with exit 3.

## 3. v0.9.2's groups/ and judge_reuse/ files lost their data-root rows, so even --reset refuses on them, and the first remedy it prints cannot be followed
`promptpotter/infrastructure/data_root.py:341` · important, introduced

**What happens.** State: on v0.9.2 an account started a head-to-head (`projects/<acc>/groups/<id>.json`), or ran a dataset with a `judges:` block (`judge_reuse/<key>.json`). v0.9.2's table filed the first as RUN and the second as CACHE. The candidate names neither: the `group` row is gone and `judge_reuse` became `evaluator_reuse`.

Path: `plan_landing` puts them under `unknown` (landing.py:437), which refuses with or without `--reset` (landing.py:267-273).

Outcome: update.sh says "not landed" until somebody moves the files out of the data root by hand. The first remedy printed, "land each release between in turn", names nothing, since v0.9.2 is the release directly before this one. Moving the files out does work (tested for groups/).

The operator is told otherwise twice: the v0.9.2 update.sh, the copy they run, says `--reset` drops "every file no data-root row names", and CHANGELOG:150 says "cached judge answers are all kept". The ledger's R18 row (code-debt-cleanup.md:268), "a reset lands every root v0.9.2 wrote", is also untrue.

Conditional. Read-only check: ls -d <DATA_DIR>/projects/*/groups <DATA_DIR>/projects/*/judge_reuse

**What the second reader found.** Wrote each file with v0.9.2's own store (`declare_group`; `LLMReuseCache._save` on `stores.judge_reuse`) into its own scratch home. v0.9.2 loads both. The candidate refuses both with and without `--reset`, exit 3, 'a file no row names is in the way'. v0.9.2 had the rows (its data_root.py:315 `group`, run data; :353 `judge_reuse`, cache); f5aa73625 and 2a7ecf5d0 removed them.

The first printed remedy, 'land each release between in turn', is empty, because v0.9.2 is the release directly before. The second, 'move it out of the data root', works (exit 0 in a copy). v0.9.2's own `land-data --reset` clears groups/ but leaves judge_reuse/.

Refusing an unnamed file is deliberate. The defect is that this release drops two rows and announces neither, while the deploy README does name that step for `site_records/`. CHANGELOG:150 'cached judge answers are all kept' is false, and so is the ledger's R18 'a reset lands every root v0.9.2 wrote'.

groups/ has the same trigger as the head-to-head finding, so a box with one has both. judge_reuse/ needs a dataset with a judge, and none shipped with v0.9.2 has one. The box was not read.

**A fix it proposes.** Name the step in the CHANGELOG and beside the deploy README's `site_records/` step: before `update.sh`, move `projects/*/groups/` and `projects/*/judge_reuse/` out of the data root. Correct CHANGELOG:150's 'all kept'.

## 4. Every dataset an account uploaded on v0.9.2 blocks the upgrade until the box operator edits it by hand, and that edit breaks the dataset on the still-serving v0.9.2
`promptpotter/infrastructure/store/dataset_access.py:128` · important, introduced

**What happens.** State: any account uploaded a dataset and pressed Start on v0.9.2. That Start writes the whole campaign block into the account's `dataset.yaml` (v0.9.2 mint.py:588 `upload_documents`), so every such file carries `scoring:`.

Path: the candidate types `campaign` as `CampaignLayer`, which refuses that key. A dataset definition is a survivor, so the landing refuses with `--reset` too.

CHANGELOG:50 does announce the refusal and an edit. What goes beyond it:
(a) The edit covers `per_sample` and `per_cell` only. v0.9.2 writes a bare string by default, `matcher:` for a named matcher and `dials:` for weights; none of these has a stated translation.
(b) The refusal names the file and "your own hand", never the edit.
(c) The edit has to be made while v0.9.2 still serves, and v0.9.2 refuses `evaluator:`. The account's dataset is therefore broken until the switch, and again on any way back.
(d) update.sh's header (line 12), deploy-linux/README.md:229 and CHANGELOG:72 all say own datasets are kept "byte for byte".

Outcome: the operator must rewrite other accounts' authored files, partly by guesswork, before the box can be upgraded.

**What the second reader found.** Wrote three uploads with v0.9.2's own block fold and writer (`ConfigLayers.block`, `write_own_definition`): untouched, a picked matcher, a dial. Each holds `campaign.scoring`, since the defaults' key is always in the block, and so do both real uploads on the desk. The candidate refuses all three with and without `--reset`, exit 3, 'campaign.scoring: Extra inputs are not permitted'.

The refusal is deliberate and announced (CHANGELOG:50). The defect is the edit printed there: it names `per_sample` and `per_cell`, and none of the three files holds either key. They hold a bare text, `matcher:`, and `matcher:` with `dials:`, the shapes v0.9.2's check-in page sends. The refusal itself names the file and 'your own hand', never the edit.

My reading of the edit for the bare text and the matcher lands (exit 0) and compiles; I did not start a run on it. A dial written out as an `objective` text, my own reconstruction, lands and then does not compile ('no derived bottom: write `clamp(...)`'), so launches on that dataset would be refused.

The still-serving v0.9.2 reads the dataset before the edit and refuses it after ('evaluator: Extra inputs are not permitted'). If the deploy then stops on another refusal, the account cannot use that dataset. README:229 and update.sh:12 promise own datasets 'byte for byte', which holds for the reset alone.

**A fix it proposes.** Complete CHANGELOG:50 and repeat it in the deploy README's update section: `scoring: X` becomes `evaluator: {fitness: X}`, `matcher: M` becomes `fitness: M(predicted, ground_truth)`, and a dial or `per_cell` becomes a clamped `objective`. Say to make this edit last, right before `update.sh`, because v0.9.2 refuses the edited file.

**Ruled:** the hand edit is written out for the three shapes v0.9.2 really writes (a bare text, a named matcher, a matcher with dials), each one compiled by you; it is made after the landing, never while v0.9.2 serves.

## 5. The way back that update.sh prints cannot start v0.9.2 after this landing, and the deploy path never asks for a backup
`deploy-linux/update.sh:274` · minor, pre_existing

**What happens.** State: the landing wrote, `current` was switched, and the app or the backend comes up red. The script prints "back to <v0.9.2 release>, safe only if land-data above reset nothing" with the command to run; README.md:236-237 says the same.

Path: on this upgrade `--reset` is required wherever run data exists, so on a used box the condition cannot hold. Where it does hold, the line is still false: the landing stamps the root with the new key even when nothing was reset (landing.py:605), and v0.9.2 lands its root at every start (its main.py:74) and refuses a key it does not know.

Outcome: following the printed line swaps a red new release for a v0.9.2 unit that cannot start. The only way back is a data-root backup taken before the update. Neither update.sh nor the deploy README asks for one (README:335 speaks of the box key only); it stands only in the release skill (SKILL.md:97).

Worse than the base: its condition was "translated nothing", with the same flaw wherever a key moved with nothing to translate.

**What the second reader found.** Ran v0.9.2 on a root the candidate had landed with nothing reset. `land-data` exits 3 and the server's entry refuses: 'the data root was written under landing key a53c76ef9a037be4, which no step leaves: run the release that wrote it'. Every landing stamps its own key (landing.py:605), so 'safe only if land-data above reset nothing' (also README:237) is false exactly where its condition holds.

The base made the same false promise, so this is not new. I landed an empty v0.9.1 root under v0.9.2, its steps printed 'nothing to translate', and v0.9.1 then refused it ('v0.9.2 landed it, and this code is v0.9.1', exit 3). That is the case v0.9.2's update.sh:266 calls safe. The diff only reworded the condition.

The harm is small. The new release's directory stays, so switching forward again recovers. A box that has launched campaigns will normally need `--reset` (the desk's own v0.9.2 box log has lines the candidate refuses), and there the printed line rightly says not safe. No deploy script or README line asks for a data-root backup, in either tree; only the release skill does (.claude/skills/potter-release/SKILL.md:97).

**A fix it proposes.** Tie the printed way back to the stamp: offer it only where the landing key did not move, else say that only a backup taken before the landing brings the old release back. Name that backup in the deploy README's update section.

## 6. A refund line filed before unpriced parts were counted makes the landing refuse, and the candidate has no true value to put there
`promptpotter/domain/records/money.py:225` · important, introduced

**What happens.** State: an account's `money_book.jsonl` holds a refund that an earlier release's landing filed (it deleted a torn mint and gave the spend back) before the field `unpriced_parts` existed. v0.9.2 reads such a line on purpose: its default is None, documented "A refund filed before it counted them reads ``None``, not counted". Its own landing carried those lines over as filed.

Path: the candidate requires an int. The book is a survivor, so the landing refuses, `--reset` too.

Outcome: the box cannot be upgraded. The refusal's remedy ("the release that wrote it, a backup, or your own hand") does not say what to write, and the only values that load are numbers, though none was ever counted.

Conditional on an old refund being on file; the desk's book has none. Read-only check: grep -h '"record_type":"refund"' <DATA_DIR>/projects/*/money_book.jsonl | grep -v unpriced_parts

**What the second reader found.** Ran the three releases in turn on one scratch home. v0.9.1's own `ChargeBook.refund` files a refund with no `unpriced_parts`; its landing files one for each dropped run the host's key had paid for (its landing.py:321-332). v0.9.2's `land-data` carries that line unchanged. The candidate refuses it with and without `--reset`, exit 3, 'a survivor does not load', 'refund.refunded.unpriced_parts: Field required'. c6ee763c7 made the field required. No text names the edit, which decisions.md 0011 asks for.

The second half of the title is too strong. On a book I built, the candidate's own `billed_under` counted the parts under the refunded unit from the bills still in the same book, and with that figure written the root lands. I did not show this for an account whose coupon opened a window.

Reached only where an earlier landing (v0.9.0 or v0.9.1) dropped a run the host's key had paid for. The desk has no such line; the box was not read.

**A fix it proposes.** Name the edit in the CHANGELOG and the deploy README: in each `projects/*/money_book.jsonl` add `"unpriced_parts": n` to every refund without it, where n counts the host bills with an unread price on holds under that refund's unit, dated before the refund. Say never to delete the line, since it is the account's credit.

## 7. The box README offers TRACE_VIEWERS, but a box release never contains the package it needs
`deploy-linux/README.md:471` · minor, introduced

**What happens.** State: the operator sets `TRACE_VIEWERS=langfuse` and its keys in the app's `.env`, as this README line tells them.

Path: release-tree.sh:61 builds each release's venv with `--extra all` plus only the extras that `DATASET_OFFER` names, and pyproject.toml:138 keeps `observability` out of `all`.

Outcome: the client import fails on every run and no trace ever leaves the box. The run says so at its start and nothing crashes. The README names no way to add the extra, and a package installed by hand into a release's venv is gone at the next update, which builds a new one.

**What the second reader found.** release-tree.sh:61 builds every box venv from `--extra all`, and :73-78 adds only the extras that `DATASET_OFFER`'s datasets need. pyproject.toml:136 keeps `observability` out of `all` (:146), and no deploy script or setting adds it. So a viewer named in the box's file is refused for its missing package at first use (trace_viewers.py:285-289), on every release built.

Ran the candidate with `TRACE_VIEWERS=langfuse`, dummy keys and no client installed: `land-data --dry-run` still exits 0, so nothing crashes at import. That a run goes on, says it once, and that `send-traces` can send the rest later I read (trace_sender.py, docs/operations/observability.md), not ran. On that reading no trace is lost for good.

The page the README links says the clients are a separate extra, but nothing says how to get it into a release's venv, and a hand install is gone with the next release. v0.9.2 had neither the setting nor this line. The ledger's TRACE_VIEWERS row (R39) is about dataset licences, not this.

**A fix it proposes.** Have the release build add the `observability` extra when the app's env file names `TRACE_VIEWERS`, through the same step that already adds `DATASET_OFFER`'s extras (release-tree.sh:73-78 and the `offer-extras` verb).

**Ruled:** the release build adds the extra through the step that already adds the datasets' extras.

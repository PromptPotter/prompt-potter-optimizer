# rv2: numbers and sentences a run shows

Base `276af8ceb`. Tip read: `origin/wip/ln27` at `39c8f0cab8f4` (`arc/ln27` did not exist at the start). `origin/main` is Fri Dec 18 12:00:05 2026 +0100.
Five findings: one serious and new in this delta, one serious and older, three minor. All run at the tip in the offline world, no paid call.

## 1. `new --draft … --config FILE --set config.optimization.optimizer=X` drops the file's `nodes` without a word
**Serious** (the paid run uses other settings than the ones typed). **New in this delta** (`a6822f82`); the base keeps them. v0.9.2 was not run.
Met by a person who keeps node settings in a file and names the optimizer beside it. `nodes.yaml` holds `campaign: {optimization: {nodes: {minibatch: {config: {pareto_size: 7}}}, budget: {rounds: 2}}}`; the check-in already runs gepa.
```
$ promptpotter new --draft d_… --config nodes.yaml --set config.optimization.optimizer=gepa --preview
It costs at most $0.0250.                                   (exit 0, no warning, tip and base)
draft.json, tip:   config.optimization {"optimizer": "gepa"}
draft.json, base:  config.optimization {"optimizer": "gepa", "nodes": {"minibatch": {"config": {"pareto_size": 7}}}}
```
The one-shot form `new rows.csv --config nodes.yaml --set …optimizer=gepa` is worse than before too: the base refuses it aloud ("optimization.nodes names ['minibatch'], which optimizer 'potter' does not declare", exit 1), the tip goes on without the nodes.
Tried to refute: with `optimizer: gepa` also in the file, or without the `--set`, the tip keeps the nodes, so only this pair loses them. The printed line to go on with (`new --draft … --max-rounds 2`) does not name the loss. `fx3`'s report lists the draft half under "Limits" and files no row; the ledger has none.
Same silent drop on a named dataset (`new DATASET --config nodes.yaml --set …optimizer=gepa`), at the base as well.
**Root:** `domain/layer_fold.py::fold_layers`, asked for a patch (`as_patch`) by `presentation/cli/commands/launch.py::_checkin`, resets `nodes` when a layer names an optimizer, though nothing under it says another one ran. It should reset only against a known, different optimizer, and a typed value it resets should be refused by name, never dropped.

## 2. `measurement-log --round N` counts only the rows on the first page, and reports them as the round
**Serious** (wrong number). The base prints the same and v0.9.2 has the same order of steps (read, not run). `b19f5828` rewrote this filter as "a round's table holds the rows that round filed", so the fix is half done.
Met by a reader at the terminal, REST or a host tool, on any cycle that measured over 50 samples (the default `--limit`). The page is not hit: it asks `limit=1000`.
```
$ promptpotter measurement-log justlogic/d234 --scope cycle --address A --round 0
0 graded measurement(s), ungraded; samples: 0 measured, 0 unmeasured        (the round measured 14)
$ … --round 0 --limit 500    14 graded measurement(s), mean fitness 29%
$ … --round 2                36 graded measurement(s), mean fitness 42%
$ … --round 2 --limit 500    44 graded measurement(s), mean fitness 52%
$ … (no round)              148 graded, mean 53%     --limit 500: 190 graded, mean 58%
```
Right: the totals and the mean of what was asked for, whatever a page holds.
**Root:** `application/views/measurement_log.py::_leaderboard_page` picks its page of samples before it knows the round. The scope's own cells should be chosen first, its totals counted over them, and the page cut last.

## 3. The comparison's answer offers a `resume` it prices at $0.00, and the command is refused
**Minor.** The base offers the same resume (with no price); v0.9.2 has no such answer. `fx3` 48 added the price and did not act on it.
Met after a paused root's ceiling was lowered to or under what it spent.
```
$ promptpotter set-limits --campaign X --max-usd 0.01      (X is paused, $0.0436 counted)
$ promptpotter evidence --subject W --subject X
second's search has not ended (paused). Run: resume --campaign X --cycle C. It costs at most $0.00.
$ promptpotter resume --campaign X --cycle C
Error: This campaign's ceiling ($0.0100) is used up: $0.0436 billed + priced at our rate. Raise the campaign's ceiling.   (exit 1)
```
The refusal also misnames money: `dashboard` reads the same $0.0436 as "$0.0244 billed + priced at our rate, $0.0193 unreported — price unknown — counted at its hold". v0.9.2 has the refusal's sentence.
**Root:** `application/jobs/launcher/admission.py::admitted` asks no budget, so every reader of it offers a launch its ceiling refuses; it should carry that refusal. The sentence is `domain/money_admit.py`'s "is used up", which should split billed from held as the caps line does.

## 4. A campaign deleted with `--keep-results` is called unreadable, and the remedy named does nothing for it
**Minor.** The base does the same; v0.9.2 has the refusal's text (not run). `fx4` 18/22 (`e9f94ac3`) closed the lists and the dataset-wide `evidence`; a read of the one campaign was left.
```
$ promptpotter delete-campaign X --keep-results
$ promptpotter evidence --subject X           (also GET /evidence?subject=X, /campaigns/X/pipeline, /campaigns/X/config-map,
                                               and new DATASET --root n:from=X --preview)
Error: campaigns/X/cycles/… is unreadable by this build (it holds no bank partition, which its mint appends). Landing
the data root names each file this build cannot read, and translates none.   cli: `land-data`
$ promptpotter held-out --campaign X          "campaign X is deleted" (the right reason)
```
`resume --campaign X` gives a third reason, "cycle not found".
**Root:** `application/pipeline_resolve.py::drawn_partition` takes a missing draw for a torn mint. The address should be refused as deleted where it is resolved, once, for every reader.

## 5. One evidence read calls the same root by two names
**Minor.** Same at the base and, by reading, in v0.9.2.
```
$ promptpotter evidence --subject X --subject Y
answer:      second's search has not ended (paused). …
root_name:   second
[subjects]   justlogic/d234 ·6c95b5            (the page's evidence table too; the sidebar says "second")
```
With several roots of one dataset the subject rows differ by an id's tail alone, while the answer uses names. An edited label does show in both.
**Root:** `application/hierarchy_listing.py::campaign_short_label` reads the campaign's own label and never the name its comparison calls it by. One def should say what a root is called.

## Claims tested and true
- 89 homes (one root, comparisons, forks by hand and by an optimizer, rewinds, every stop the offline run lays, L4 with inner runs): no hierarchy, dashboard or evidence read failed, and status and held-out figure agree between `/hierarchy` and `/evidence` on every root. Cost agrees too, by scope: the list says the whole campaign's, evidence its line's, so a fork beside the line is in the first alone ($2.20 and $1.14).
- r35: the "-unseen" start runs as printed, is then replaced by "both started again. Read them: evidence …", and that command gives a verdict ("Controlled").
- r35: `--into` moves a root and the answer follows it; the "-held" start runs as printed and gives its verdict.
- fx3 34/35/42/45: a graded root stays graded while another is paused; an unended root is named with its resume, and that resume runs while its ceiling has room.
- fx3 39: the served answer prices no start. fx3 48: the price is what the ceiling has left ($4.96 of $5.00, $0.00636 of $0.05).
- fx4 18/22: after a deletion with results kept, lists, dataset-wide `evidence` and the spend still read. A stand-in keeps the verdict when its source is deleted; deleting the stand-in brings the source back.
- fx4 25: in the run's limit fields `0,01` and `abc` are marked at 390×844 and 1440×900, and an empty field sheds the mark.
- fx4 26: a fork's parent counts 9 candidates where the base showed 3, which is every scored row of the ten its tree holds.
- fx4 30: the origin-alone held-out sentence is one text in readout, box and listing.
- fx1: "vs adopted" on the page and in the box; `vs_reference_name` says it too.
- An interval that excludes 0 beside "could not separate" is by design: an exact sign test decides, not the bracket.

## Seen, not proven, or not of this delta
- Not this delta, base the same, run: `resume --rewind 1 --steer llm_only.temperature=0.5` files the steer, yet every candidate of the fork ran at 0.0, with no message. `--steer` without `--rewind` works. Worth its own row: it is lost work.
- Not this delta: a start with `--max-rounds 0` (the answer's own "-held" command) warns that the run will "stop on `spend_budget` inside round 1", which it never opens (`application/preflight.py::check_cap_funds_round`).
- Not this delta: a hand fork's completion box says "Rounds 5" where its cycle ran 2 of 2 (`views/render/phase.py`).
- Not this delta: a root whose backend died, or whose budget ran out, before round 1 counts as an ended search, so the verdict over it does not say it never searched.
- On one page "Candidates 7" counts the origin and "candidates tested 6" does not.
- `cycles` ends "next: start" on a run whose own warning says to resume.
- `cycles` prints "Optimizer potter ()" for an L4 run.

## Not read
The body of the docs diff outside CHANGELOG, `mint.py`, most of `launching.py`, the tail of `phases.py`, the first part of `ForestRows` and `SidebarContent`. On the page: the check-in form, the fork panel and the comparison pane's Start were not pressed. A root was not read while its process was running, only paused. The judge and yes/no-grader homes were read through REST and `cycles`, not on the page.

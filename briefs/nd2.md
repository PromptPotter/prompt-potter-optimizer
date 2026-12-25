# nd2: twenty more ordinary public tasks, and the family of public tasks ready to land

You are chain **nd2**. Read `common.md`, `wave-9.md` and `nd1.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus. BASE: `84f688218` in full (`origin/arc/ck19f`, the release's tip):** `git fetch origin arc/ck19f && git checkout -B arc/nd2 FETCH_HEAD`, check that `git rev-parse HEAD` starts with `84f688218`. It is the base and the `--against` everywhere. You land AFTER the release.
- **Why.** The self-optimization's test panel becomes a pool that keeps growing: every dataset that was ever optimized may seat it. Proof sets come from one place only, new public sets put aside by a coin before anybody reads them. The first fourteen lie on `origin/arc/nd1` (`784d2aa7e`, two commits: the family `research/datasets/public-tasks/`, its docs). Twenty more are chosen and checked: `git show origin/brief/wave-5:briefs/nd2-sources.yaml`.
- **No model call, no paid call, no score.**

## What to build, in two commits
1. **Bring the family over** (`git cherry-pick` of arc/nd1's two commits, then folded into yours; the release moved `docs/research/benchmarks.md` and the docs around it) with these mends, found when the sets were loaded:
   - `git show origin/brief/wave-5:briefs/nd2-mends.patch`: `question-type` takes the hub's own table copy (its repository holds a loading script, which today's `datasets` refuses), `bill-area` is drawn evenly over 23 areas. The patch's `origin_panel_cells: 0` is already the default on this base: leave it out.
   - Four sets are not usable as test seats and leave the family, named in its README with their reason: `clause-type` (a plain prompt already answers 87 of 100), `finance-topic` (its labels are numbers nobody can guess: 2 of 100), `policy-answer` and `study-answer` (the start stands at what the commonest answer alone gives).
2. **Add the twenty** as `nd1.md` says how a member is written (`dataset.yaml`, `origin.yaml`, `task.md`), from their blocks in `nd2-sources.yaml`. The start prompt there is what a person would first type; where `fixed_answers: true` shows the labels to the model, take the list of labels out of the prompt and keep the sentence.
3. **Two words of the family change:** the side is `pool` (tunes) or `proof` (put aside), no longer SEARCH / PROOF / reserve. The README's table states it for every set, and above it the rule: the coin (sha256 of the hub id, divisible by three = pool), thrown before any model answered a row; a set that ever tuned is never proof; sets of one hub share a side. The first fourteen keep the side they had (search and its reserve = pool).
4. **The same rows under two names are one set.** Compare the new sets with each other and with every dataset under `research/datasets/` and `promptpotter/assets/datasets/` as far as hub, config and split tell it (`hurt-body-part` and `kind-of-work-accident` share a hub: same side, and the README says that they count as one source). Name what you find.
5. **Load each new set once** if the hub can be reached from your machine (one at a time, its cache removed after the numbers are taken); else say so in the report's first line and give the commands. At least 630 different rows, no text with two golds, no label spelled two ways.

## How
- Two commits: the family with its members; the docs (`docs/research/benchmarks.md` roster, `docs/operations/datasets.md` where it names the family). No row of any dataset in the tree, in a message or in the report. No change under `promptpotter/`.
- **Proof:** `python scripts/gate.py --changed`, then once `--py --web --against <base sha>`.
- **Push** `wip/nd2` after every commit, then `arc/nd2` and `out/nd2-report` (under 40 lines: a table with set, side, licence, rows, labels, commonest share; what was mended or left out and why). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.

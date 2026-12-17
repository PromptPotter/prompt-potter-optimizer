# r24f-2: a run's spend is one sentence, worded by one def and served once; every surface reads it

## House rules
**Model: Opus** (one link; it moves the served contract). **BASE: `<BASE>`** = the sha `git rev-parse
origin/release/next` prints after a fresh fetch, `2edb72be8` or later (no holdout is frozen for this chain).
Record it and use the sha everywhere. Every `file:line` was read at `2edb72be8`: recount each at `<BASE>`; defs
are the cite, lines a hint. `briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **No new test.** The proof is the probes, `gate.py --changed`, and the tip's `--against`.
2. **One judge hunk is yours, a re-point (lead, 2026-12-17):** `tests/journeys/served_leg.py::round_bills_as_filed`
   reads `metered.bill` twice (`:420-421`). `bill` leaves `MeteredSpend` (decision b below), and its twin
   `billed_usd_text` holds the same string (`MeteredSpend.of` sets both from one `bill`,
   `spend_rollup.py:380,392-393`). The two reads become `metered.billed_usd_text` and nothing else, named in the
   commit body. Any other judge hunk is a stop.
3. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`): their lines ride your report, verbatim.
4. **`--against <BASE>` builds the base's legs itself**: no `/tmp/base` worktree, no `/tmp/hb` run.
5. Every generated file and `complexity_ledger.py::BASELINE` you regenerate by its script, never by hand; the
   lander regenerates each after the cherry-pick. The co-author line names the model you run as.
6. **You take no screenshot and install nothing** (a fresh clone holds no browser). The lander shoots on the
   desk (§ Lander's checks).

**The draft's link 2 (a reader for `SendWaiting.waits_on`) is not in this chain:** chain r16f owns `SendWaiting`
whole with its reader (R16, row "A wait closes on a sibling's answer, never knowingly its own").

**NOT LANDED:** `git grep -c "rate_priced_line" <BASE> -- promptpotter/domain/spend_rollup.py` prints 2. Prints
nothing: stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r24f-2 <BASE>`; if `origin/wip/r24f-2` exists,
continue from it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r24f-2`,
`arc/r24f-2`, `out/r24f-2-report`. Commit as soon as your first edit compiles, push `wip/r24f-2` after every
commit, a `wip:` commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **The link ends:** its
probes read, `python scripts/gate.py --changed` green, one commit `type(scope): title` whose body names
`r24f-2 link 1`, the judge re-point and `SERVED_CONTRACT` old → new, `git push origin HEAD:refs/heads/wip/r24f-2`.

**WAITS-ON (content checks at `<BASE>`; any false: stop, build nothing):**
- r24f landed: `git grep -c "fmtUsd" <BASE> -- webapp` prints nothing.
- r16e2 landed: `git grep -c "EXPORT_ARTIFACT_VERSION = 10" <BASE> -- promptpotter/domain/export.py` prints 1 and
  `git grep -c "spent: SpendRollup" <BASE> -- promptpotter/domain/spend_rollup.py` prints nothing.
- r16f is not running: `git ls-remote origin refs/heads/wip/r16f refs/heads/arc/r16f` prints nothing. r16f
  reworks the sums, the token parts and the served fields of `SpendBucket`, `SpendRollup` and `MeteredSpend`,
  so it runs after this chain lands, never beside it.

**ORDER (lead, 2026-12-17).**
- **Runs beside r16c.** One shared file, `promptpotter/domain/spend_rollup.py`. r16c's are module-level `metered`
  (`:479`) and, it may be, a name in the `from promptpotter.domain.spend import (…)` block (`:21-39`). Its brief
  fences `SpendBucket`, `SpendRollup`, `MeteredSpend`, `KindSpend` and `BilledSpend` off. You open no def of
  `domain/spend.py` (r16c's `StepUsage`). `money_text.py`, `hierarchy_listing.py` and `account_activity.py` are held
  by no chain of the wave.
  - If `origin/wip/r16c` exists, print `git diff --stat <BASE> origin/wip/r16c -- promptpotter/domain/spend_rollup.py`
    and that diff.
  - A hunk of r16c's on `SpendBucket`, `SpendRollup`, `MeteredSpend`, `KindSpend`, `BilledSpend`,
    `_buckets_line` or the `money_text` import block stops the link, named.
  - A hunk on module-level `metered` or the `domain.spend` import block is r16c's and stands. Your one line in that
    block, `calls_rate_priced` leaving it, is merged by the lander.
- **Runs beside r10e.** No shared source file. Both move `SERVED_CONTRACT`; the lander regenerates it.
- `origin/scn/r16d` adds judge lines to `served_leg.py`; none is in `round_bills_as_filed`. If
  `git diff <BASE> origin/scn/r16d -- tests/journeys/served_leg.py` shows a hunk there, stop the re-point, named.

## ROOT IT CLOSES

**R24 · One wire model per subject; a surface words nothing; a served field has a reader**
(`docs/specs/code-debt-cleanup.md` § R24). This chain's part: **what a run spent is one sentence with one wording
def. The bill, our rate's price beside it, what was incurred, and the share of the search a replay served free
are served once on `MeteredSpend` and read as served by the terminal's stop line, the completion box, the
per-bucket breakdown, the `evidence` walker and the head-to-head table. No surface joins money words of its own.**

**Decided (lead, 2026-12-17; build them, never reopen one):**
- **(a)** `SpendRollup.total_incurred_usd` and `HeadToHeadRow.spend`'s raw rollup go to chain r16f, not here.
- **(b)** `MeteredSpend.bill` is deleted here. House rule 2's re-point is the one judge edit.
- **(c)** The sentence reads the same on every surface, under R24's standing rule (operator, 2026-12-11: show the
  acted-on fields; a surface words nothing; the server serves the word). Three things go:
  - the terminal's two bracketed glosses;
  - the rate price where our rate priced nothing (no "$0 priced at our rate");
  - the head-to-head's "against the cap".
- **(d)** `MeteredSpend.meter`, `metered_usd` and `metered_usd_text` stay. Their reader is
  `views/render/evidence.py::evidence_lines`, which `complexity_ledger.py::_walked_fields` counts.

Rows, each in or out:
- **The terminal words a served value by hand** (r24f, 12-16): **IN for its r24f-2 half**, `ansi.py:289,302-303`
  at r24f's read: `render_run_spend` (`:284-292`) and `render_spend_breakdown`'s `row` (`:299-303`) at
  `2edb72be8`. The lander cuts the row to its r24i half (`ansi.py:67`, `render/answers.py:281-294`,
  `launch.py`'s `ended.spend.model_dump()`). Re-test: probes 1, 2 and 4 below.
- **`SpendRollup.total_incurred_usd`, a `p_served` survivor: OUT, r16f's (decision a).**
  - The sentence's reads of it sit in `spend_rollup.py`, the declaring module that `_served_unread` excludes. A
    read placed elsewhere to move the count is a patch.
  - Its root is `HeadToHeadRow.spend` (`evidence/head_to_head.py:263`), which serves the raw rollup beside
    `spend_metered`. Its one browser reader, `HeadToHeadVerdict.tsx::Tokens`, reads the bucket token parts r16f
    reshapes.
  - Taking it off the wire also closes R16's three survivors (`SpendRollup.total_tokens_used`,
    `SpendBucket.incurred_unpriced_tokens`, `SpendBucket.incurred_unpriced_parts`).
  - You read it, never edit it; `p_served` stays 8.
- **`SendWaiting.waits_on`** (`p_unread_fields` 1): OUT, r16f's (above).

## The census (recount at `<BASE>`; a holder outside § The file set is a cut, one line under "Rows to file")
1. The sentence, spelled by hand: `git grep -n "incurred {" -- promptpotter` prints three lines
   (`spend_rollup.py:291` in `SpendRollup.billed_beside_incurred`; `ansi.py:288` in `render_run_spend`;
   `ansi.py:302` in `render_spend_breakdown`'s `row`), plus `HeadToHeadVerdict.tsx:106` in `Spent`.
2. Readers of `MeteredSpend.bill`: `HeadToHeadVerdict.tsx:104`, `ansi.py:286`, the judge's `served_leg.py:420-421`,
   and the `evidence` walker (generic, not edited). `.bill` also names `LifetimeSpend.bill`, read by the account
   panes and `hierarchy_listing.py`: not yours.
3. Readers of `MeteredSpend.rate_priced_line`: `ansi.py:287`, `HeadToHeadVerdict.tsx:106`, and the `evidence`
   walker (generic, not edited). Of `replay_line`: `ansi.py:289`, `HeadToHeadVerdict.tsx:107`,
   `shell/SpendBuckets.tsx:93`; the last stays. Of `buckets_line`: `HeadToHeadVerdict.tsx:107`. Of
   `metered_usd_text` on `MeteredSpend`: `HeadToHeadVerdict.tsx:107` (it goes) and the walker
   (`SpendBuckets.tsx:103,112` read `KindSpend`'s).
4. Callers of `SpendRollup.billed_beside_incurred`: `views/render/phase.py:256` (`render_completion`). Callers of
   `MeteredSpend.of`:
   - `views/readout.py:276`, which builds one only to hand `render_run_spend` its words;
   - `served_dashboard.py:693` and `evidence/head_to_head.py:520`, neither edited.
5. `RATE_PRICED_LABEL` in your files: `spend_rollup.py` (import, `:290`), `ansi.py` (import, `:301`).
6. Callers of `money_text.py::rate_priced_text`, each passing `priced=calls_rate_priced(...)` (`git grep -c
   "calls_rate_priced" -- promptpotter`):
   - `LifetimeSpend.of` (`money_text.py:86-87`);
   - `MeteredSpend.of` (`spend_rollup.py:395-396`, which goes);
   - `BilledSpend.of` (`spend_rollup.py:430`);
   - `hierarchy_listing.py:113` (`_spend_figure`);
   - `account_activity.py:107`.
7. Every `MeteredSpend` field's readers after your edit. Each keeps one terminal reader, the `evidence` walker
   (`evidence_lines` walks `Evidence` whole, `rows[*].spend_metered` included).
   - Leave the model: `bill` (decision b; its twin stays) and `rate_priced_line` (the sentence holds its words).
   - Stay: `replay_line`, `billed_usd_text`, `incurred_usd_text` and `rate_priced_usd_text` (`SpendBuckets.tsx`);
     `buckets_line` (`Spent`); `billed_usd` and `billed_tokens` (the judge); and `meter`, `metered_usd` and
     `metered_usd_text` (decision d: the walker alone, once `Spent`'s read goes).
   - Any other field left with no reader: stop, named.

## The file set (every file this chain may edit; any other is a cut)
- `promptpotter/domain/money_text.py`: one new def, `billed_beside_incurred_text`; `rate_priced_text` (its
  signature); `LifetimeSpend.of`.
- `promptpotter/domain/spend_rollup.py`: `SpendBucket` (one new plain property), `SpendRollup.billed_beside_incurred`,
  `MeteredSpend` (its fields, the comment above `billed_usd_text`, `MeteredSpend.of`), `_buckets_line`,
  `BilledSpend.of` (its one `rate_priced_text` call), the `money_text` import block, and `calls_rate_priced`'s line
  in the `domain.spend` import block.
- `promptpotter/application/hierarchy_listing.py` and `promptpotter/application/account_activity.py`: one
  `rate_priced_text` call each, and the `calls_rate_priced` import where it goes unused.
- `promptpotter/application/views/render/ansi.py`: `render_run_spend`, `render_spend_breakdown`, its imports.
- `promptpotter/application/views/readout.py`: `_handle_run_phase`'s one `render_run_spend` line, and the
  `MeteredSpend` import if it goes unused.
- `promptpotter/application/views/render/phase.py`: `render_completion`'s `Spend` line alone.
- `webapp/components/searchpoint/HeadToHeadVerdict.tsx`: `Spent` alone (`Tokens` is r16f's).
- `tests/journeys/served_leg.py::round_bills_as_filed`: the two-line re-point (house rule 2).
- By their scripts only:
  - `webapp/lib/api/types.generated.ts`;
  - `webapp/lib/served-values.generated.ts`: it holds a `MeteredSpend` value. The gate's `served-values` check
    rewrites it off the leg roots; you commit what it wrote;
  - `docs/specs/*.generated.json`;
  - `promptpotter/presentation/api/served_contract.py`;
  - `scripts/complexity_ledger.py::BASELINE`.
- Read, never edited: `shell/SpendBuckets.tsx`, `served_dashboard.py`, `evidence/head_to_head.py`,
  `views/render/evidence.py`, `docs/operations/gate-readings.md:261` (its re-test reads the `spend by node:` block,
  which stands).

## Symptoms (read at `2edb72be8`)
In your files, each fixed by the link:
1. `MeteredSpend.bill` and `MeteredSpend.billed_usd_text` serve one string twice (`spend_rollup.py:357,369-370,
   392-393`): `bill` goes.
2. `MeteredSpend.rate_priced_line` (`:358-360,395-397`) has two surface readers, both replaced by the sentence: it
   goes.
3. The completion box always says the rate price, label first ("priced at our rate $0", `:290-291`), where the
   other surfaces say it only where our rate priced a call, figure first. Now there is one rule.
4. `rate_priced_text(usd, *, priced)` takes its rule as a flag that every caller computes the same way (census 6):
   a flag passed so a caller steers what the callee should own. `rate_priced_text` now owns `calls_rate_priced`.
5. `render_run_spend` adds two glosses no other surface says (`ansi.py:286,288`): they go.
6. `render_spend_breakdown`'s `row` words a bucket by hand (`ansi.py:299-303`).
7. `Spent` words "incurred" and joins the served parts itself (`HeadToHeadVerdict.tsx:104-107`). It also says
   "against the cap {metered total}" of an arm whatever its caps: the meter's total is worded by the browser
   beside the served `buckets_line`, which names the meter but not its total.
8. `readout.py:276` builds a whole `MeteredSpend` to hand the stop line one string the rollup holds.
Elsewhere (rows for the lander to file, each with its owner):
- R24/R16 · `HeadToHeadRow.spend` serves the raw `SpendRollup` beside `spend_metered`, two wire models for one
  subject. Its one browser reader is `HeadToHeadVerdict.tsx::Tokens` (`by_kind[*].reasoning_tokens`,
  `cache_write_tokens`), and it carries the four rollup survivors of `p_served`. Owner r16f (decision a).
- R24 · `views/render/answers.py::install_spend` (`:202,221`) words an account's "billed + priced at our rate" by
  hand. Owner r24i, with "Machine status and install spend word their jobs shapes by hand".
- R24 · `shell/SpendBuckets.tsx:39,49` and `measurements/OpenedCell.tsx:83` head figures with browser words
  ("Billed", "Incurred") beside a served label (`RATE_PRICED_LABEL`, `SpendBuckets.tsx:42`, `OpenedCell.tsx:87`).
  Owner r24h, with `FACET_LABEL`.

## The link [P]: a run's spend is one served sentence
**The sentence (decision c):**
- `billed {bill}`;
- then `{rate price}` only where our rate priced a call;
- then `incurred {incurred}`;
- then, for a run, `{replay_text(share)}` only where the search incurred anything.

The parts are joined by ` · `. The bill and the incurred figures are `bill_text`'s, `≥` on a floor. No surface adds
a money word. The head-to-head meter clause is the server's too: `buckets_line` opens with the meter's total, so
"against the cap" goes.

**Edits, by def:**
- **`money_text.py::rate_priced_text(usd) -> str | None`** owns `calls_rate_priced`, and `priced=` goes.
  - `LifetimeSpend.of` reads `rate_priced is not None` for its caveat.
  - `BilledSpend.of`, `hierarchy_listing.py::_spend_figure` and `account_activity.py`'s one call each drop `priced=`.
  - A `calls_rate_priced` import left unused goes.
- **`money_text.py::billed_beside_incurred_text(billed, rate_priced, incurred, *, billed_floor, incurred_floor,
  replay_share=None)`** is THE wording def. It sits beside `bill_text`, `rate_priced_text` and `replay_text`, and
  calls them. No other def holds the words "billed" and "incurred" in a sentence.
- **`SpendBucket.billed_beside_incurred`**: a plain `@property`, never `computed_field`. It is that def over the
  bucket's own `used_usd`/`bill_floor`, `rate_priced_usd` and `incurred_usd`/`incurred_floor`.
- **`SpendRollup.billed_beside_incurred`** (`:285`): a method becomes a plain `@property`, never `computed_field`
  (`SpendRollup` dumps into `export.json` and serves on `HeadToHeadRow.spend`).
  - It is that def over the rollup's own totals (`total_used_usd`, `total_rate_priced_usd`,
    `total_incurred_usd`), its `bill_floor` and `incurred_floor`, and `search_replay_share`.
  - These are the figures `MeteredSpend.of` words as `billed_usd_text` and `incurred_usd_text`, so the two never
    disagree.
  - `RATE_PRICED_LABEL` and `calls_rate_priced` leave `spend_rollup.py`'s imports; `replay_text` and
    `rate_priced_text` stay (`MeteredSpend.of`'s `replay_line`, `BilledSpend.of`).
- **`MeteredSpend`:**
  - It gains a plain served field `billed_beside_incurred: str`, described as the one spend sentence and set from
    `spend.billed_beside_incurred` in `of`.
  - `bill`, `rate_priced_line` and the comment above `billed_usd_text` go. `of` builds `billed_usd_text` with
    `bill_text` where it read `bill`.
  - `_buckets_line` takes the meter's total and words `{meter label} {total}: {inside} — beside: {beside}`.
  - `meter`, `metered_usd` and `metered_usd_text` stay (decision d).
- **`ansi.py::render_run_spend(v: StopSpend, spent: SpendRollup)`** prints `spend: {spent.billed_beside_incurred} ·
  {meter lines}`. `render_spend_breakdown`'s `row` prints `{name}: {bucket.billed_beside_incurred}`; node rows keep
  their tokens and prefix badge. The `money_text` and `MeteredSpend` imports go.
- **`readout.py::_handle_run_phase`** hands `render_run_spend` the rollup it already folded (`spent`). It builds no
  `MeteredSpend`.
- **`phase.py::render_completion`** prints `Spend        {result.spend.billed_beside_incurred}`.
- **`HeadToHeadVerdict.tsx::Spent`** prints `{m.billed_beside_incurred}`, then the dim `{m.buckets_line}`, and adds
  no word.
- **The judge re-point** (house rule 2). Then regenerate the types, the served values, the specs and the served
  contract.

**Entry points:** all five read the one field or the one def. `SpendBuckets.tsx` shows the same figures as its
table and is not edited.
- **CLI:** the readout's stop line, the box, and `evidence`, whose walker prints `spend_metered` field by field,
  the new field included.
- **`/potter-run`:** it reads `readout.log`.
- **The embedded run:** the same readout.
- **REST:** `spend_metered` on the dashboard and on a head-to-head row.
- **The webapp:** `Spent`.

**Probes (each at `<BASE>` and after; counts read at `2edb72be8`):**
1. `git grep -c "incurred {" -- promptpotter`: `ansi.py` 2, `spend_rollup.py` 1 → `money_text.py` 1 alone.
2. `git grep -cE "rate_priced_line|RATE_PRICED_LABEL" -- promptpotter/domain/spend_rollup.py
   promptpotter/application/views/render/ansi.py webapp/components/searchpoint/HeadToHeadVerdict.tsx`: 4 / 3 / 1
   → nothing.
3. `git grep -cwE "incurred|against" -- webapp/components/searchpoint/HeadToHeadVerdict.tsx`: 1 → nothing.
4. `git grep -cE "\.bill\b|replay_line" -- webapp/components/searchpoint/HeadToHeadVerdict.tsx
   promptpotter/application/views/render/ansi.py`: 2 / 2 → nothing.
5. `git grep -c "billed_beside_incurred()" -- promptpotter`: `phase.py` 1 → nothing. `git grep -c "MeteredSpend"
   -- promptpotter/application/views`: `readout.py` 2, `ansi.py` 2 → nothing.
6. `git grep -c "calls_rate_priced" -- promptpotter`: `account_activity.py` 2, `hierarchy_listing.py` 2,
   `money_text.py` 2, `spend.py` 1, `spend_rollup.py` 3 → `money_text.py` and `spend.py` alone.
7. `python scripts/complexity_ledger.py`: `p_served` 8 → 8, with the same eight names (the three
   `measured_datasets`, `permitted_stated`, `SpendRollup.total_incurred_usd`, `SpendRollup.total_tokens_used`,
   `SpendBucket.incurred_unpriced_tokens`, `SpendBucket.incurred_unpriced_parts`). `p_unread_fields` 1 → 1.

**Proof at the tip (once):** run `python scripts/gate.py --against <BASE>`, and `python scripts/offline_run.py
--digests` on both sides.
- Every leg's raw home is byte-equal, and its decisions, requests and traces read `UNMOVED`.
- Derived files move on one file only: `readout.log`, on its spend lines (the `spend:` line and the `spend by …`
  rows).
  - A leg's derived `served.json` (audits, chat, ray) holds no `spend_metered` and reads `UNMOVED`.
  - So do `index.json`, `dashboard.json`, `export.json` and the round files.
- `equals-main` reads red on `readout.log` alone, expected and named.
- `served-values.generated.ts`'s `MeteredSpend` value moves, committed with the link: +`billed_beside_incurred`,
  −`bill`, −`rate_priced_line`, and `buckets_line` with its total.
- Quote that value's `billed_beside_incurred` and `buckets_line`, plus one `spend:` line and one `spend by kind:` row
  from a leg's `readout.log`. No leg prints the completion box (`render_completion` runs only in
  `cli/commands/launch.py`), so quote the source of its `Spend` line.

**Stop-if (report, never patch):**
- L moves.
- A digest, a decision or a request moves.
- A raw home file moves.
- A derived entry moves outside `readout.log`'s spend lines.
- `p_served` or `p_unread_fields` rises.
- A `MeteredSpend` field other than `bill` and `rate_priced_line` is left with no reader.
- The judge needs more than the two-line re-point.
- A hunk of r16c's falls on a def of yours (§ ORDER).

## Keys
- **L unmoved:** no recorded shape moves. `MeteredSpend` is served only, a plain property is no schema, and no
  command keeps a `MeteredSpend` in its answer. Print L at base and tip.
- **P moves:** `SERVED_CONTRACT` old → new.
- **T unmoved:** `--digests` line-equal.
- **B unmoved.**
- An unexpected mover stops the link, named.

## Lander's checks (on the desk; never the runner's)
- `rate_priced_line` is gone from `promptpotter/` and `webapp/` (generated files aside), and probes 1-7 read as
  reported.
- The only judge hunk is `round_bills_as_filed`'s two reads, `bill` → `billed_usd_text`.
- `--against <BASE>`: the only derived move is `readout.log`'s spend lines.
- Shots: the head-to-head `Spent` cell at 390×844, then 1280×800.

## Report (`report.md` on `out/r24f-2-report`, at most 400 words, then appendices)
- `common.md`'s report, opening with this brief's checklist, each item `TAKEN` or `NOT RUN: <why>`.
- The commit and its +added/−deleted under `promptpotter/` and in test code, with `test_lines`/`test_facts` before
  → after.
- Keys old → new, probes before → after, and the quoted lines.
- **CHANGELOG** (`### Changed`, plain): "A run's spend reads as one sentence wherever it is shown: what was billed,
  what our rate priced where it priced a call, what was incurred, and the share of the search a replay served
  free. The terminal's stop line drops its bracketed explanations, no line prints a $0 'priced at our rate' where
  our rate priced nothing, and a head-to-head row no longer says 'against the cap': its metered line states its
  own total."
- **Ledger lines for the lander, verbatim:**
  - Cut "The terminal words a served value by hand" to its r24i half.
  - R24's header:
    - `SpendRollup.total_incurred_usd` is re-pointed from r24f-2 to r16f;
    - `p_unread_fields` 1 (`SendWaiting.waits_on`) is re-pointed from "r24f-2 link 2's reader" to "r16f's reader";
    - r24f-2 is dropped from "next".
  - The sequence table's R24 row (`code-debt-cleanup.md:54`): drop r24f-2 from its "next".
  - In R16's row "A wait closes on a sibling's answer…", "(r24f-2's link 2: …)" becomes "(r16f's reader:
    `p_unread_fields` 1, `waits_on`)".
  - R16's row "Three rollup fields are served and read nowhere":
    - its title changes "Three" → "Four", and it gains `SpendRollup.total_incurred_usd`;
    - it gains the move that closes all four: `HeadToHeadRow.spend` leaves the wire, and `Tokens` reads
      `spend_metered`;
    - its re-test changes to `p_served` 8 → 4.
  - File the rows under § Symptoms "Elsewhere", each with its owner.

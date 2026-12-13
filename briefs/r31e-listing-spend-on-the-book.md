# r31e-listing-spend-on-the-book: a cycle row's Spend is what the account's charge book filed under its ledger; no listing row folds a ledger for it

## House rules
**Model: Sonnet.** **BASE: `<BASE>`** (the orchestrator fills it: the branch `scn/r31e` (h31e's frozen invariant, red at base by design) cut on release/next after r31d, Link 0). Every `file:line` and count below was read at `605e0dc68` (r31d's tip): recount each at your base and cite ledger rows by their bold title. `briefs/common.md` binds you; where it differs, this brief wins. **It differs:** (1) you file NO ledger row; what you cannot close stops that link on a pushed green prefix and is said in the report, under R31; (2) `gate.py --against` takes a REVISION, your base; (3) no xdist, no WSL gate.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r31e-listing-spend-on-the-book <BASE>`; if `origin/wip/r31e-listing-spend-on-the-book` exists, continue from it (common.md § successor).
**NOT LANDED:** `git log --oneline --grep "r31e" origin/release/next` prints nothing; `git grep -c "MeteredSpend.of" -- promptpotter/application/hierarchy_listing.py` prints 1.
**WAITS-ON:** h31e frozen (`briefs/h31e-row-spend-is-its-bill.md`, runs after h29 lands): `git ls-remote --heads origin scn/r31e` prints one line. r31d landed: `git grep -c "def read_entry" -- promptpotter/application/maintenance/landing.py` prints 1 and `git grep -c "search_usd=None if standing is None" -- promptpotter/application/bench/line.py` prints 1 (both held at `605e0dc68`).

**ROOT (R31):** **A read loads only what it shows; a code move is paid by a writer, never a read.**
**ROW IT DISSOLVES** (ledger § R31, the last): **A listing opens every inner cycle's own ledger for its row's spend**. R31 leaves the ledger with it: delete § R31 (`docs/specs/code-debt-cleanup.md:704-720`) and its table row (`:55`), name each ledger hunk in a commit body. The section's own probe (`git grep -cE "self\._screened else|money_on\(self\.path\)\.claimers|LINE_SPEND\)\.spend,$" -- promptpotter`) prints 0 at `605e0dc68` already (its "1 · 4 rows" is stale text); the row's re-test below is the closing one.
**The row's root, restated by reading (premise correction, say it in the commit body):** the ledger row says the spend "is filed on its standing". It is not: `RunStanding` files one money figure, `search_usd` (`domain/run_standing.py:298`), the whole LINE's search spend stamped at each close (`bench/line.py:679`, `LINE_SPEND`), not a cycle's bill, stale between closes and absent before round 0 closes. The filed fact a cycle's bill IS filed on is the account's charge book (`Money.filed`, `domain/money_fold.py:134-135`): each send's bill lands there BEFORE its line lands on the ledger, keyed by the ledger it was sent on, its L4 inner runs' filed above on their spawner (`money_fold.py:182-198`, `Money.filings_under`/`spent_under`). The row already reads it for its unreported bound (`hierarchy_listing.py:316`). The root: **a cycle row's Spend is the book's figure for its ledger; the one door is `promptpotter/infrastructure/store/account_spend.py::spent_under`.** Read at the desk's cached homes (`605e0dc68`'s sibling `102601ab8`, the census script below): the L4 outer's fold equals the book to the cent (both `0.016020`, its 22 inner cycles `0.000720` each on both), so the spawner-filed path holds; a billed fork differs by its parent's prefix alone (`0.002160` fold, `0.001440` book, the `rebased` leg).
**FILE SET (every file the chain may edit):** `promptpotter/application/hierarchy_listing.py`, `promptpotter/domain/hierarchy.py`, `promptpotter/application/served_dashboard.py` (the one `spend_metered` description, `:268`, Link 1), `webapp/components/shell/SpendBuckets.tsx` (its "Total" label, `:90`, Link 1), `promptpotter/presentation/api/served_contract.py` and the generated contract files (`docs/specs/openapi.generated.json`, `docs/specs/events-asyncapi.generated.json`, `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`, each by the repo's builder, never by hand), webapp files only where `npm run typecheck` names an error (Link 1), `docs/specs/code-debt-cleanup.md` (R31's section and table row), `CHANGELOG.md`. The judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/gatehouse/`, `scripts/gate.py`) is NOT in it: your base carries its one change (Link 0: `served_leg.py`, `test_served_leg.py` and a `complexity_ledger.py` baseline hunk). Your own commits that add no test leave `complexity_ledger.py` alone.
**Shared with running chains:** filled by the orchestrator. The one soft overlap is `SERVED_CONTRACT` and the generated contract files: if another chain moved the served shape first, regenerate at your tip with the builders and name old -> new from the then-live value (a rebase conflict in a generated file is resolved by regenerating, never by hand).
**No paid call. No new test function** (tests/CLAUDE.md: the default is none; the leg's invariant and `gate.py --against` are the proof).

## Re-test, run first (read before building)
On a copy of the `l4` leg's home (`.gate_cache/legs/nested/potter/<key>/potter/data`; build it with `python scripts/offline_run.py --straight --l4`; copy it to a scratch dir and point `PROMPTPOTTER_HOME` at the copy), in a fresh process, count the `LedgerIndex` entries a cold depth-1 listing opens and who opens each first. Write `.scratch/r31e_count.py` (never committed):
```python
import asyncio, collections, traceback
from pathlib import Path
from promptpotter.application.account import registered_or_default_identity
from promptpotter.application.caller import Caller
from promptpotter.application.maintenance import landing
from promptpotter.application.read_params import HierarchyParams
from promptpotter.infrastructure.store.layout import in_inner_tree
from promptpotter.infrastructure.store.read_model import LedgerIndex
from promptpotter.infrastructure.store.stores import build_stores

first: dict[Path, str] = {}
real = LedgerIndex.of.__func__
def counting(cls, path):
    if path not in LedgerIndex._registry:
        # The first frame outside the store layer is the reader that asked: `hierarchy_listing.py:278`, not `campaign_store.py`.
        up = next(f for f in reversed(traceback.extract_stack()[:-1]) if "/infrastructure/store/" not in f.filename.replace("\\", "/"))
        first[path] = f"{Path(up.filename).name}:{up.lineno}"
    return real(cls, path)
LedgerIndex.of = classmethod(counting)
root = landing.entry_root()
stores = build_stores(registered_or_default_identity(root), root=root)
asyncio.run(HierarchyParams(depth=1).answered(Caller(stores)))
inner = [p for p in first if in_inner_tree(p)]  # layout.py:119, the one test of an inner tree's path
print(len(first), len(inner), collections.Counter(first[p] for p in inner).most_common())
```
Run: `PROMPTPOTTER_HOME=<copy> .venv/bin/python -X utf8 .scratch/r31e_count.py`. Print the output line and the command. The caller's reading at `605e0dc68` (the orchestrator's, NOT measured by this brief's author): 22 inner entries, first opened at `hierarchy_listing.py:278`. Yours is the measure. **Stop-if:** the inner count is 0 at base (the row is closed, say so and stop). A first opener other than `:278` is named, and the chain continues (the measure after Link 1 says what is left).

## Symptoms
1. `hierarchy_listing.py:277-279` `spent = MeteredSpend.of(stores.campaigns.spend(hop, LEDGER_SPEND, moment=moment).spend, ceiling_meter(campaign.declaration.purpose))`: per cycle row, `LEDGER_SPEND` is `enclosing(CHAIN)` (`domain/cycle_state.py:1269`), so the row opens its fork parents' ledgers up to each cut and every L4 inner cycle's ledger (`read_model.py:1485-1499` `enclosed_spans`, `scope_spans`): 22 inner entries on the `l4` home.
2. One figure, two sources: the row's bill folds the ledger (`:277`) while its unreported bound is read off the book on the same line of the same row (`:316` `unreported_usd=spent_under(stores.charges, stores.campaigns.cycle_dir(hop)).total.unreported_usd`).
3. One figure, two functions: `_spend_row` (`:108-111`, over `MeteredSpend`) and `_lifetime_row` (`:114-122`, over `UserSpend`) say the same words (bill, `up to X more unreported`, else the rate-priced line) from two shapes of one money.
4. A served field nobody reads: `CycleEntryFacts.spend: MeteredSpend` (`domain/hierarchy.py:228`, "Its line's bill at the moment: fork prefix, then own"), whose by-kind rollup, replay share and bucket lines are served on every cycle row while its one reader is `_spend_row` (`hierarchy_listing.py:162`, reading `.bill` and `.rate_priced_line`); `git grep -nE "facts\??\.spend" -- webapp promptpotter` prints only that line.
5. The ledger row's premise is stale (see the root): `git grep -n "search_usd" -- promptpotter` shows it filed once per close and read by `_climb` and the bench (`bench/line.py:798`), never per cycle.

## Owns (every holder, counted at `605e0dc68`; recount at your base)
- `_spend_row` (`hierarchy_listing.py:108`): holders `:108` (def), `:162` (the one call). Goes.
- `_lifetime_row` (`:114`): holders `:114`, `:449`, `:451`, `:487`. Becomes the one spend figure (below).
- `_cycle_figures` (`:147`): holders `:147` (def), `:310` (the one call); its `unreported_usd` parameter (`:154`) becomes `spent`.
- `CycleEntryFacts.spend` (`domain/hierarchy.py:228`; `MeteredSpend` import `:22`, its only other use): holders `hierarchy_listing.py:162` (read), `:300` (the one `CycleEntryFacts(` constructor, `:292`); generated: `docs/specs/openapi.generated.json:5194`, `webapp/lib/api/types.generated.ts:723`. Not read by any webapp or CLI file (`git grep -nE "facts\??\.spend" -- webapp promptpotter scripts tests` prints `hierarchy_listing.py:162` only).
- `hierarchy_listing.py` imports that go with it: `LEDGER_SPEND` (`:31`, `:278`), `MeteredSpend` (`:65`, `:108`, `:277`), `ceiling_meter` (`:24`, `:278`); each is unused after the link: grep before deleting.
- Stays, on purpose: `MeteredSpend` and `LEDGER_SPEND` themselves (`served_dashboard.py:683,768`, `evidence/head_to_head.py:541`, `runner/entry.py:121`, `session.py:232`, `views/readout.py:303`, `bench/export.py:72`, `evidence/read.py:714`, `scripts/offline_run.py:927`: each is ONE run's own view or a writer's read, below).

## The keys
- **Landing key `L`: not moved.** Nothing here changes a file's on-disk form (no record, no `index.json`, no `dashboard.json` field moves; the book is read as filed). Check: `python scripts/build_specs.py` leaves `promptpotter/infrastructure/landing_key.json` byte-identical (`2fe054c24283340f` at `605e0dc68`; the last `Step` of `steps.py::STEPS` enters it, `:2244+`). No step, so no copy-walk owed.
- **`SERVED_CONTRACT`** (`presentation/api/served_contract.py:4`, `4999225c89184143` at `605e0dc68`) moves ONCE, in Link 1 (`CycleEntryFacts` loses `spend`); name old -> new from the then-live value.
- Never moved: every behaviour key, built-in fingerprint, `WORLD`, treatment digest, cell address, decision, request.

## Order
Link 0, then Link 1, then Link 2.

## Link 0 [no key]. The holdout is your base; you do not write it
Your BASE is `scn/r31e`, release/next plus h31e's one frozen commit (its own brief, `h31e-row-spend-is-its-bill.md`; the invariant is RED at base on the forking billed leg, so it is frozen, never landed first): one invariant in `tests/journeys/served_leg.py`, saying each served cycle row's `spend` figure reads the reported bill of the sends its own ledger (and its L4 inner cycles' under that ledger) filed on the book, registered on the billed legs, the nested L4 entry and the billed fork leg `rebased`. **Leave it byte-for-byte:** `git diff <BASE> HEAD -- tests/journeys scripts/offline_run.py scripts/gatehouse scripts/gate.py` at your tip shows only "how the judge reaches the code" hunks your commit bodies name, never a changed expectation.
**First check, before any code:** `git grep -c "def row_spend_is_its_own_filed_bill" -- tests/journeys/served_leg.py` prints 1 (else stop: h31e has not landed). Run the journeys as `tests/journeys/conftest.py::otherwise_than_filed` runs them (one session fixture reading every stored leg root once; read `tests/journeys/` for the `-k` form it takes, do not guess one) and print the line the invariant's test says: it must be RED at base, on the `rebased` leg's fork cycle alone (print the cycle address and the two numbers: row `$0.0022` against its own bill `$0.0014`, to the cent the leg prints), and green at your tip. Red at base on any other cycle or leg, or green at base, stops the chain (name the leg, the cycle and the two numbers).
**What the judge does NOT reach (say it in the report):** a live cycle (no stored leg holds one: every leg is a finished run), so "a live row is never behind the ledger" is argued from the book's order (`campaign_store.py:315`, "a send's bill is booked before its line lands"), not measured; and a replayed moment (the row reads "—", Link 1).

## Link 1 [SERVED_CONTRACT]. A cycle row's Spend is the book's figure for its ledger
**Wrong (at base):** Symptoms 1-4.
**The decision:**
- **Census first (a measure, before the edit; print it).** Write `.scratch/r31e_census.py` (never committed) and run it, at base, over a COPY of every leg home the gate stored (`python scripts/gate.py --only offline-run` builds them when `.gate_cache/legs` is empty at your clone; the l4 home is `.gate_cache/legs/nested/potter/<hash>/potter/data`, the straight and full legs' `.../potter/<leg>/data` or `.../potter/data`). It prints, per cycle of the home and of each inner tree it owns, `ledger fold` (`LEDGER_SPEND`: used / rate-priced / floor), `book total` (`spent_under(...).total`: the same three) and `forked`, and `DIFF` where the two sources or the row's two words (`MeteredSpend.bill`, `rate_priced_line` against `LifetimeSpend.of(book).bill`, `rate_priced_text`) differ. It was run at `102601ab8` on the nested home and the `rebased` leg and works as written:
```python
import sys
from promptpotter.application.account import registered_or_default_identity
from promptpotter.application.maintenance import landing
from promptpotter.domain.campaign import ceiling_meter
from promptpotter.domain.cycle_state import LEDGER_SPEND
from promptpotter.domain.money_text import LifetimeSpend, rate_priced_text
from promptpotter.domain.spend import calls_rate_priced
from promptpotter.domain.spend_rollup import MeteredSpend
from promptpotter.infrastructure.store.account_spend import spent_under
from promptpotter.infrastructure.store.stores import build_stores, inner_tree

root = landing.entry_root()
top = build_stores(registered_or_default_identity(root), root=root)
bad = rows = 0

def walk(stores, depth):
    global bad, rows
    for campaign in stores.campaigns.list_campaigns(lifecycle="all"):
        for hop, index in stores.campaigns.campaign_cycles(campaign.campaign_id):
            fold = stores.campaigns.spend(hop, LEDGER_SPEND).spend
            book = spent_under(stores.charges, stores.campaigns.cycle_dir(hop)).total
            forked = index.fork is not None
            same = (abs(fold.total_used_usd - book.used_usd) <= 1e-6 and abs(fold.total_rate_priced_usd - book.rate_priced_usd) <= 1e-6
                    and (fold.unpriced_tokens > 0) == (book.unpriced_tokens > 0))
            old = MeteredSpend.of(fold, ceiling_meter(campaign.declaration.purpose))
            same = same and old.bill == LifetimeSpend.of(book).bill and old.rate_priced_line == rate_priced_text(
                book.rate_priced_usd, priced=calls_rate_priced(book.rate_priced_usd))
            rows += 1
            bad += (not same) and not forked
            print(f"{'  ' * depth}{campaign.campaign_id}/{hop.cycle_id} fold={fold.total_used_usd:.6f}/{fold.total_rate_priced_usd:.6f}/{fold.unpriced_tokens > 0} "
                  f"book={book.used_usd:.6f}/{book.rate_priced_usd:.6f}/{book.unpriced_tokens > 0} forked={forked} {'' if same else 'DIFF'}")
            if stores.campaigns.cycle_dir(hop).is_dir():
                walk(inner_tree(stores, (hop,)), depth + 1)

walk(top, 0)
print(f"cycles={rows} non_forked_differing={bad}")
sys.exit(1 if bad else 0)
```
Run, per home, each copy in a scratch dir (a read must never touch the stored leg): `for d in $(find .gate_cache/legs -type d -name data -path "*/potter/*" -not -path "*/.inner/*"); do [ -d "$d/projects" ] || continue; rm -rf /tmp/h; cp -r "$d" /tmp/h; echo "== $d"; PROMPTPOTTER_HOME=/tmp/h .venv/bin/python -X utf8 .scratch/r31e_census.py | grep -E "forked=True|DIFF|cycles="; done`. Print every output line and the command. **Stop-if:** any `cycles=N non_forked_differing=M` with M > 0, or any `DIFF` on a line with `forked=False`: the book is then not the ledger's bill and the premise of this link is false; nothing is edited, report the home, the cycle and both figures. A `forked=True` line differs by its parent's prefix by design (read at the desk: `0.002160` fold against `0.001440` book): print it, never stop on it. Also stop if no home prints `forked=True DIFF` (the fork path is unproved: report it) or if the nested (`l4`) home prints no inner (indented) line with a nonzero book (the spawner-filed path is unproved). The same census on a COPY of the desk home is the lander's before the merge to main; this chain's runner has no desk home.
- `hierarchy_listing.py`: `cycle_entry` reads `spent = None if moment is not None else spent_under(stores.charges, stores.campaigns.cycle_dir(hop)).total` (a `UserSpend`) once, and hands it to `_cycle_figures` as `spent: UserSpend | None` in place of `unreported_usd` (`:316` goes). One def makes the figure: `_lifetime_row` becomes `_spend_figure(key: FigureKey, label: str, spent: UserSpend) -> Figure` (its body unchanged: `LifetimeSpend.of(spent).bill`, the unreported words else the rate-priced words); the cycle row calls it as `("spend", "Spend", spent)`, the campaign and the check-in rows as `("spend_lifetime", "Spent", ...)`. `_spend_row` is deleted. Under a moment (`spent is None`) the row is `_figure("spend", "Spend", "—", "a replay reads no bill")`. Read at base: the only caller that passes a `moment` is the subtree read (`list_hierarchy` passes `moment=None` at `:562`; `hierarchy_subtree.py:472,507` pass `self.moment`, from `read_params.py:568` `subtree_moment`, a `Moment(ledger, offset)` whose `.instant` cuts OTHER ledgers by their own clock, `read_model.py:1590-1594`). The book has no cut at an instant: `money_on(charges.path)` folds the whole book once (`spent_under` takes no moment), and a cut would be a new bounded fold of `Money` over the book's lines (a new reader, not a read of `spent_under`), so the row says "—" and the unobserved stays unknown, never the book's present figure. Surfaces that show it: every door of `HierarchySubtreeParams` with `at`: the REST route `GET /hierarchy/{address}?at=&at_cycle=`, the host/MCP read (`host_surface.py`), the webapp's replay read (`webapp/lib/api/reads.ts:626`); the masthead's `SpendBuckets` (the dashboard under the same moment) still reads the ledger by round, named in "What changes" (e).
- `domain/hierarchy.py`: `CycleEntryFacts.spend` and the `MeteredSpend` import are deleted. `hierarchy_listing.py`: the `spend=spent` argument (`:300`), `LEDGER_SPEND`, `MeteredSpend` and `ceiling_meter` imports go where grep says they have no other use.
- Regenerate the contract files with the repo's builders (`scripts/build_specs.py`, `scripts/build_ts_types.py`; the gate's generated-file checks name them) and write the new `SERVED_CONTRACT`. Webapp: no file reads `facts.spend`; edit a webapp file ONLY if `npm run typecheck` names an error there, and a web test that reds on served values is fixed by regenerating `served-values.generated.ts`, never by hand. Any other webapp edit: report it.
- **What changes for a reader (say it in the commit body, with the census numbers):** (a) a fork's row says what THAT cycle's own ledger paid (its L4 inner runs' included, filed on the spawner); it no longer carries its parent's spend up to the cut: the campaign row's `spend_lifetime` is the whole life, and `CycleEntryFacts.spend` was its only carrier; (b) a live cycle's row is the book's figure, which a bill reaches before its line reaches the ledger, so it is never behind the ledger; (c) a replayed moment reads no bill on a row; (e) one figure per name, decided by reading how both are served: the masthead (`RunMasthead.tsx:151`) draws the tree row's `Spend` figure and hangs on it the dashboard's `spend_metered` breakdown (`SpendBuckets`, its "Total" row `:90`), so on a fork the two would sit side by side under one name with two values. The dashboard cannot join the book: its by-kind rollup, replay share, bucket lines and `spend_by_round` are the ledger's alone (`Filed` holds a total and a meter's budget, no kind, no round), and it replays at a moment. So the dashboard keeps its figure and the names say what each counts: `served_dashboard.py:268` `spend_metered`'s description becomes "The cycle's line's spend under the campaign's ceiling meter: its fork parents' spend up to each cut, then its own." and `SpendBuckets.tsx:90`'s label `"Total"` becomes `"Line total"`; the tree row's `Spend` is the cycle's own bill (a), `Spent` on the campaign row the whole life. No new field, no new ledger row; a non-forked cycle reads the same figure in both (the census); (d) a deleted cycle's spend stays on the book (`Money.filed`: "no delete reaches it"), as the campaign row already says.
**Holders:** Owns above. **Probes:** `git grep -cE "LEDGER_SPEND|MeteredSpend|ceiling_meter" -- promptpotter/application/hierarchy_listing.py` 6 -> 0; `git grep -c "_spend_row" -- promptpotter` 2 -> 0; `git grep -c "spend: MeteredSpend" -- promptpotter/domain/hierarchy.py` 1 -> 0; `git grep -c "def _lifetime_row" -- promptpotter` 1 -> 0 and `git grep -c "def _spend_figure" -- promptpotter` 0 -> 1 (no `book else ledger` branch anywhere: `git grep -nE "spend\(hop, LEDGER_SPEND" -- promptpotter/application/hierarchy_listing.py promptpotter/application/hierarchy_subtree.py` prints nothing); `git grep -c '"Total"' -- webapp/components/shell/SpendBuckets.tsx` 1 -> 0; the re-test script: inner entries 22 -> 0 (print the new total of entries opened and the first opener of any that remain).
**Parity:** one read function (`list_hierarchy`, and `hierarchy_subtree.py::_Build` through the same `campaign_entry`/`cycle_entry`) behind every door: REST `/hierarchy` and the subtree route, the MCP/host `answer_read`, the CLI's `cycles`, the webapp, `/potter-run` (the CLI). The cycle's own dashboard keeps reading its ledger: Not in this chain.
**Keys:** `SERVED_CONTRACT` moves; `L` does not. **Ledger:** strike **A listing opens every inner cycle's own ledger for its row's spend**.
**Proof:** the re-test above, then `gate.py --changed`; at the tip `--against <BASE>` must name no leg digest moved except the served-contract and generated-file ones (this link touches no ledger, index or dashboard file; a moved trace or derived digest stops the link); the invariant of Link 0 green (it was red at base on the fork cycle; this is the link's proof). `--against <BASE>` with BASE = `scn/r31e` moves no ledger-side digest; the served-contract and generated-file digests move.

## Link 2 [no key]. R31 leaves the ledger
`docs/specs/code-debt-cleanup.md`: delete § R31 (`:704-720`) and its table row (`:55`); touch nothing else (§ Nits lines naming `bench/line.py` stay: `git grep -n "span.own" -- docs/specs/code-debt-cleanup.md` names three files). Verify with `git grep -n "R31" -- docs CLAUDE.md promptpotter` printing nothing. If the re-test after Link 1 still counts inner entries, R31 does NOT leave: Link 2 does only the first sentence of this paragraph's inverse: edit the row's text to name the line the script printed as first opener, and say so in the report.
**Keys:** none. **Ledger:** the section and the row go with their last bullet.

## CHANGELOG (owed, `### Changed`, plain words a user reads)
- Link 1: A cycle's row in the tree now reads its spend from your account's bill, so opening the tree no longer re-reads every inner run of a nested run. A forked cycle's row shows what that cycle paid, not its parent's spend before the fork; the campaign row still shows the whole. A replayed moment shows no spend on a row. A run's spend table reads "Line total", for it counts a fork's parents' spend before the cut.

## Not in this chain
- A run's own view of its spend, on purpose from its ledger by round and kind (a dashboard is one run, not a list): `served_dashboard.py:768`, `views/readout.py:303`, `session.py:232`, `runner/entry.py:121`, `bench/line.py:687` (`_bench_counted`, a pass's before/after).
- A writer's read: `bench/export.py:72` (`ExportProjection`, the cycle's `export.json` at its drainer's close), `bench/line.py:679` (`line_outlay`, which stamps a close).
- A comparison's price by round and kind, read on purpose: `evidence/head_to_head.py:502,541`, `head_to_head_price.py:110`, `evidence/read.py:714` (`_cycle_basis`, called from `_read_subject :531` once per subject the caller NAMED, for its `spend_to_round` series: a read of the named subjects, not a row of a listing; the by-round series is the ledger's alone, the book holds none).
- Another list that serves a row's spend by the ledger: `git grep -nE "spend\(.*LEDGER_SPEND|spend\(.*LINE_SPEND" -- promptpotter` at your base names every holder; any holder beyond the ones listed in this section is reported by file:line, not edited.
- `scripts/offline_run.py:927` (the scenario's own check of a run's spend, the judge).
- Filing a spend on `RunStanding` (the ledger row's own wording): a close files one figure per close, so a row would read the bill to the last close (stale between closes, nothing before round 0 closes, the ledger's pre-close spend of a stopped run missing), and every existing close would need a landing step that prices each close's bill off the account's book at that offset. Its real advantages are named for the operator (planner's note, open question 1): a replayed moment answered as of its last close, and the fork prefix kept. Not done here, and not a fallback.
- A fork's row carrying its parent's prefix again: it would need the parent's bill cut at an offset, which the book does not hold; the operator's call (open question 1 of the planner's note), not a fallback.
- Any other reader of a listing's rows that opens inner ledgers (`reaper.py::_reap`, a sweep's step; `hierarchy_subtree.py:772`, an outline's placing signature): a sweep or a subtree read pays on its own account. If the re-test after Link 1 names one as the first opener, report it by file:line; do not fix it here.
- A wipe or any landing of the desk or the box: the lander's, on the operator's word.

## Report
First line, a checklist, each item `done` / `NOT RUN: why`: [L0 invariant RED at base on the `rebased` fork cycle alone, printed, green at tip] [census: non-forked cycles equal, N of N, forked differences printed] [Link 1 inner entries 22 -> 0] [`--against <BASE>` verdict] [web lane: `tsc` errors Link 1 closed] [`SERVED_CONTRACT` old -> new] [`landing_key.json` unmoved]. Then, each with its command: the re-test line before -> after (entries opened, inner entries, first openers); the census table; `git diff --shortstat <BASE> HEAD -- promptpotter tests webapp docs` as +added/-deleted per link; `complexity_ledger.py` `test_lines`/`test_facts` before -> after (no test added). Then your **Symptoms list**: every smell you met in a file you read (a global standing for a keyed subject, a flag keeping two concepts apart, two doors into one state, a workaround comment, an error swallowed into a log), one line each, file and grep, never fixed outside the file set.

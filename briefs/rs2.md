# rs2: an old account costs a server and a start no more than a young one

You are chain **rs2**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`), then `promptpotter/infrastructure/store/CLAUDE.md`,
`docs/architecture.md` §0 and §0.5, and R37 in `docs/specs/code-debt-cleanup.md`. This stub wins over all.

- **Model: Opus.** Your files: `infrastructure/store/`, `infrastructure/projections/` but the trace sender, `domain/money_fold.py`, `application/intelligence/earned_blocks.py`,
  `application/maintenance/periodic.py`, and in `application/jobs/launcher/admission.py` the one def finding 4 names. `rl1` and `ra1` worked in `maintenance/` and `jobs/` beside you: touch no other def there.
- **START FROM `b4a9d5fb0e6723bb61cf197fef994ac19de9d2f8`** (`origin/release/next`, checkpoint 12), not from the base `wave-8.md` names: `git fetch origin release/next`,
  `git checkout -B arc/rs2 b4a9d5fb0`. Every `--against`, census and count reads it. Nine other chains land beside you; keep each commit to one defect.
- **One root under all five findings:** what a process keeps in memory is weighed by the raw size of the files it was read from, so one old or busy account pushes out everything,
  its own answers first. An answer's right to stay is that its files have not moved, which a look at their size and time tells; it needs none of their content in memory.
  Look for the one shape that closes 1, 2 and 5 before you write three. A bigger limit is no fix and is refused: it moves the point where this starts.
- **What must stay true:** a read never writes a checkpoint of a file another process may be appending to (why `_file` is a writer's alone); a ledger rewritten under its name is never served
  the old one's answer; what a process holds stays bounded, on a small server that also runs campaigns; every answer is the same, byte for byte, before and after.
- **How to measure without a paid run:** lay accounts with the offline world (`docs/developer/offline-run.md`) or by copying one finished offline campaign N times under new ids: 200 small campaigns,
  and one L4 night (an outer run with 35 inner ledgers of 5 MB). Count folds and reads back first, CPU second: the counts do not depend on the machine. Keep each script under about a minute.
- One commit a finding, or fewer where one shape closes two. The reviewer's scripts named below are on another machine: write your own.

## 1. After a code move, a server never files the checkpoints of ledgers its 64 MB weight pushed out, so every listing folds them from line 0 again (about 110 s CPU each)
`promptpotter/infrastructure/store/read_model.py:1594` · blocks_release, introduced

**What happens.** STATE: one account's ledgers outweigh 64 MB. One L4 night is enough: three real nights hold 202, 213 and 479 MB of inner ledgers. Ordinary accounts reach it too: one has 154 ledgers / 142 MB, another 45 / 107 MB. Then the server starts on changed code. `_CODE` hashes the package source, so each release that keeps run data, and each engine edit, voids every checkpoint. This landing itself drops run data, so the state arrives with the first such account and the next code move, not on day 0.

PATH: `maintenance/periodic.py::warm` answers the webapp's listing, then calls `file_checkpoints()`. While the listing walks the campaigns, each cold tail calls `_lighten()` (read_model.py:266), which pops the ledgers read before it. `file_checkpoints()` (read_model.py:1594) files only the tails still in `_KEPT`. The 900 s sweep does the same. Its own docstring says a finished run's ledger has no other writer.

OUTCOME: the checkpoints of finished ledgers are not filed, so the next listing folds the same ledgers from line 0 again. In v0.9.2 the registry kept 256 indexes of any size (base read_model.py:221, :247), so the first sweep filed them and later reads resumed. `periodic_sweep` still says 'so the first listing waits on no refold', which is false here.

Same root as the next finding, but a separate fix: raising the weight only moves the point where this starts, and filing a tail as it leaves would cure this one alone.

**Ruled:** the walk that reads the old ledgers after a code move leaves every finished one with its checkpoint, whatever the limit is.

## 2. Past 64 MB of ledgers a server keeps nothing it read: every listing and every L4 run page reads every ledger back at every ask
`promptpotter/infrastructure/store/read_model.py:266` · important, introduced

**What happens.** STATE: as above (one L4 night passes 64 MB at about its 10th inner run), with every checkpoint filed, a run logging, and a tab open.

PATH: `served_dashboard.py:763` asks `CampaignStore.spend` (campaign_store.py:322), which opens the outer ledger and every inner run's ledger twice (read, then `bank`). Each cold tail calls `_lighten()`, which drops the least recently used file. A walk over more than 64 MB in the same order therefore keeps none of what the next walk asks for. `derived` (read_model.py:1629) then stores the answer and calls `_lighten()`, which deletes it, because the files it stands on outweigh the limit by themselves. `list_hierarchy` walks every campaign the same way.

The webapp re-asks the listing and the open dashboard behind each feed frame (`webapp/lib/read-cache.ts::moved`, floor 2 s at `cycle_reads.py:53`), and the dashboard's validator moves at each inner run's write.

OUTCOME: with one tab on a live L4 run the server computes without pause and its page is 16-30 s behind. `_KEPT` and the weight are one per process, so one account's L4 page also empties every other account's.

ALSO ON THE RUN'S OWN LOOP: `bench/line.py:716` (`line_outlay`) asks the same spend at each round close. Debt row R37 states this as '0.3-0.5 s once at 60 inner runs'. With real ledgers it is 6.3-8.2 s at 35 inner runs, at every outer round, so it is worse than stated. R37 and R30 name neither the served page nor the listing.

FROM THE FIRST DAY: one real money book alone is 133 MB and survives the landing, so it outweighs the limit before any run exists. The listing is then about 2-4x slower.

**Ruled:** a second listing, and a second page of a live L4 run after one line was logged, read again only what moved. Name in the report what one answer now weighs and what bounds them all.

## 3. Each checkpoint of the money book now writes every bill the account ever paid out whole, about doubling a freeze of the run's event loop every 500 book lines
`promptpotter/infrastructure/store/read_model.py:427` · important, worse

**What happens.** STATE: an account with a large money book. One real book is 133 MB with 136,701 bills; it is append-only and survives each landing.

PATH: a send files its hold and its bill synchronously on the run's loop (`spend_book.py:569` and `:998`), through `Log.append` and `tail._file()`. Every 500 book lines, whoever wrote them, that call pickles `MoneyFold`, whose `_host_billed` list holds one `UserSpend` per bill ever filed. `_Frames` names an immutable value by number instead of writing it again, but only if `_interned` accepts it. The diff made `UserSpend.used`, `.unreported` and `.rate_priced` `Fraction`s (`domain/spend.py:578-585`), and `_ATOMS` does not list `Fraction`. So no `UserSpend` is accepted any more, and each one is written out whole at every checkpoint.

OUTCOME: every coroutine of the process, including all inner seats of an L4 run, stops for 7.6-8.5 s per 500 lines on this book, against 4.8-5.7 s in the base. The freeze existed before; the diff makes it worse, and it grows with the book. In its busiest hour this book took 69,656 lines, which is about 139 such writes in each process that appends to it. A cycle's own ledger is not affected (0.02-0.03 s a write).

**Ruled:** first the one word (`Fraction` is an immutable value like the other atoms): it takes back what this release made worse. Then the root, if it stays small: the fold keeps a row for every bill ever paid only to sum a coupon's window when a grant is filed (`money_fold.py::_grant`), which happens rarely. What a send costs must not grow with the book's age. If that takes more than one shape, file it as a row with your measurement.

## 4. A launch does its slow reading inside the machine's admission gate
`promptpotter/application/jobs/launcher/admission.py` (`admit_alone`, `admit_job`) · minor, older than this release

**What happens.** A launch takes the one gate every launch waits for, and only then folds its account's money book and joins the folds its first append keeps. How long the gate is held therefore
grows with the book.

**Ruled:** what is slow is read before the gate is taken; inside it, only what moved since. The decision still stands on money read under the gate.

## 5. A start reads every round the account ever ran, to offer a handful of text blocks

`application/intelligence/earned_blocks.py::mine_earned_blocks`, called once at a start (`bench/node_context.py`) · important, older than this release

**What happens.** To offer the proposer blocks that earned something in earlier campaigns, a start folds the standing rounds of every cycle of every campaign in the account, whatever the
dataset. Each start does it again, in a fresh process, so nothing it read helps the next one.

**Measured** on a real account with 218 campaigns (142 MB of ledgers), at an earlier checkpoint of this release: 9 blocks found, 32 to 44 s of work before the first call, +261 MB of memory
that the process never gives back (90 MB before). A run in that account holds about 600 MB, in a fresh account 120 to 190 MB. About half of the time was reading the checkpoints back
(210 of 218 ledgers had one); the other half was an error band per logged sample, which the tree you stand on no longer computes there: measure again before you claim a number.

**Ruled:** the age of an account costs a start neither time nor memory worth naming. The blocks a round earned are known when it closes, and never change after: say once, where the mining reads them
cheaply, what each closed round earned (a fact on its record, or an answer kept on disk per ledger under its signature), and let the mining read that. No second truth beside the ledger, no setting,
no limit on how far back it looks. The blocks offered stay the same, byte for byte: show it on an offline account with several campaigns, a fork and a rewound round. If a fact on the round's record is
the right shape, older ledgers need nothing: run data is reset at this landing.
